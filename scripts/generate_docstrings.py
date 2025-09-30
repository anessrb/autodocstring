#!/usr/bin/env python3
"""
Generate missing Google-style docstrings using an LLM (OpenRouter or Mistral),
then write them back into the source files under src/.

Env vars expected (set by GitHub Actions or locally):
- DOCS_PROVIDER = "openrouter" | "mistral"
- DOCS_MODEL    = e.g. "mistralai/mistral-small-latest" (OpenRouter) or "mistral-small-latest" (Mistral)
- OPENROUTER_API_KEY (if provider=openrouter)
- MISTRAL_API_KEY    (if provider=mistral)

Optional:
- ONLY_CHANGED=1  -> process only files listed in CHANGED_FILES (newline-separated)
- CHANGED_FILES     -> newline-separated .py paths (relative to repo root)
"""

import ast
import os
import sys
import json
from pathlib import Path
from typing import List, Optional, Tuple
import requests
from textwrap import dedent

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"

PROVIDER = os.getenv("DOCS_PROVIDER", "openrouter").strip().lower()
MODEL = os.getenv("DOCS_MODEL", "").strip()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "").strip()
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY", "").strip()

# Fallbacks raisonnables
if not MODEL:
    MODEL = "mistralai/mistral-small-latest" if PROVIDER == "openrouter" else "mistral-small-latest"

# API endpoints
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MISTRAL_URL = "https://api.mistral.ai/v1/chat/completions"

# Network defaults
HTTP_TIMEOUT = 45  # seconds
TEMPERATURE = 0.2  # docstrings = concis


def die(msg: str, code: int = 1):
    print(f"❌ {msg}")
    sys.exit(code)


def ensure_api_ready():
    if PROVIDER == "openrouter":
        if not OPENROUTER_API_KEY:
            die("OPENROUTER_API_KEY manquant et DOCS_PROVIDER=openrouter.")
    elif PROVIDER == "mistral":
        if not MISTRAL_API_KEY:
            die("MISTRAL_API_KEY manquant et DOCS_PROVIDER=mistral.")
    else:
        die(f"DOCS_PROVIDER invalide: {PROVIDER} (attendu: openrouter|mistral)")


def list_target_files() -> List[Path]:
    """
    Returns the list of .py files to process.
    If ONLY_CHANGED=1 and CHANGED_FILES provided, filter to that list.
    """
    only_changed = os.getenv("ONLY_CHANGED", "0") == "1"
    changed = os.getenv("CHANGED_FILES", "").strip()

    if only_changed and changed:
        out: List[Path] = []
        for line in changed.splitlines():
            p = (REPO_ROOT / line.strip()).resolve()
            if p.suffix == ".py" and p.is_file() and SRC_DIR in p.parents:
                out.append(p)
        # fallback if parsing produced nothing
        if out:
            return out

    # default: scan all src
    return [p for p in SRC_DIR.rglob("*.py") if p.name != "__init__.py"]


def has_docstring(node: ast.AST) -> bool:
    return ast.get_docstring(node) is not None


def extract_code_block(source_lines: List[str], node: ast.AST) -> str:
    start = node.lineno - 1
    end = getattr(node, "end_lineno", node.lineno)  # end inclusive
    return "".join(source_lines[start:end])


def build_prompt(function_code: str, obj_kind: str, name: str) -> str:
    """Prompt court et normé pour des docstrings style Google."""
    return dedent(f"""
    You are generating a concise **Google-style** Python docstring for the following {obj_kind} named `{name}`.
    Return **only the docstring body** (no triple quotes).
    Be precise, describe parameters with types if inferable, errors raised if any, and the return type/meaning.

    {obj_kind.capitalize()} code:
    ```python
    {function_code}
    ```

    Format example:

    Short one-line summary.

    Args:
        param (type): Description.

    Returns:
        type: Description.

    Raises:
        ErrorType: When/why (if applicable).
    """).strip()


def call_llm(prompt: str) -> Optional[str]:
    """Call the selected provider and return the raw docstring text (no quotes)."""
    try:
        if PROVIDER == "openrouter":
            headers = {
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
            }
            payload = {
                "model": MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": TEMPERATURE,
            }
            resp = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=HTTP_TIMEOUT)
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"].strip()

        elif PROVIDER == "mistral":
            headers = {
                "Authorization": f"Bearer {MISTRAL_API_KEY}",
                "Content-Type": "application/json",
            }
            payload = {
                "model": MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": TEMPERATURE,
            }
            resp = requests.post(MISTRAL_URL, headers=headers, json=payload, timeout=HTTP_TIMEOUT)
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"].strip()

        else:
            die(f"Unsupported provider: {PROVIDER}")
    except Exception as e:
        print(f"   ❌ LLM error: {e}")
        return None


def insert_docstring(source_lines: List[str], node: ast.AST, docstring_text: str) -> List[str]:
    """
    Insert a triple-quoted docstring as the first statement in the node body,
    handling indentation correctly. Works for FunctionDef, AsyncFunctionDef, ClassDef.
    """
    # position to insert: first line inside the block
    # if node.body is empty, fall back to after signature line
    insert_line = node.body[0].lineno if getattr(node, "body", None) else (node.lineno + 1)

    # compute indent of "def ..." or "class ..." line
    sig_line = source_lines[node.lineno - 1]
    base_indent = len(sig_line) - len(sig_line.lstrip(" "))
    # docstring should be indented one extra level (4 spaces)
    indent = " " * (base_indent + 4)

    # Normalize: remove surrounding triple quotes if the model returned them
    txt = docstring_text.strip()
    for q in ('"""', "'''"):
        if txt.startswith(q) and txt.endswith(q):
            txt = txt[len(q):-len(q)].strip()

    doc = f'{indent}"""' + txt + '"""\n'

    # insert into source_lines
    new_lines = list(source_lines)
    new_lines.insert(insert_line - 1, doc)
    return new_lines


def process_one_file(path: Path) -> bool:
    """Return True if file was modified."""
    print(f"\n📄 {path.relative_to(REPO_ROOT)}")
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)

    try:
        tree = ast.parse(text)
    except SyntaxError as e:
        print(f"   ❌ Syntax error: {e}")
        return False

    # gather targets: functions, async functions, classes without docstring
    targets: List[Tuple[ast.AST, str, str]] = []  # (node, code_block, kind)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if not has_docstring(node):
                code_block = extract_code_block(lines, node)
                kind = "function" if not isinstance(node, ast.ClassDef) else "class"
                targets.append((node, code_block, kind))

    if not targets:
        print("   ✅ Nothing to do (all documented).")
        return False

    print(f"   🔍 Missing docstrings: {len(targets)}")

    # Insert from bottom to top to keep line numbers stable
    modified = False
    for node, code_block, kind in sorted(targets, key=lambda t: t[0].lineno, reverse=True):
        name = getattr(node, "name", "<unknown>")
        print(f"   ⏳ {kind} {name} ... ", end="", flush=True)
        prompt = build_prompt(code_block, kind, name)
        doc = call_llm(prompt)
        if not doc:
            print("skip (LLM error)")
            continue
        new_lines = insert_docstring(lines, node, doc)
        lines = new_lines
        modified = True
        print("✅")

    if modified:
        path.write_text("".join(lines), encoding="utf-8")
        print(f"   💾 Updated: {path.name}")

    return modified


def main():
    ensure_api_ready()

    if not SRC_DIR.exists():
        die("Le dossier 'src/' est introuvable.")

    files = list_target_files()
    if not files:
        die("Aucun fichier cible .py trouvé sous 'src/'.")

    print(f"🚀 Provider={PROVIDER} | Model={MODEL}")
    print(f"📦 Processing {len(files)} file(s) under src/")

    changed_any = False
    for f in files:
        if f.name == "__init__.py":
            continue
        try:
            if process_one_file(f):
                changed_any = True
        except Exception as e:
            print(f"   ❌ Unexpected error on {f}: {e}")

    if not changed_any:
        print("\n✅ No changes were necessary.")
    else:
        print("\n✅ Docstrings generated and files updated.")


if __name__ == "__main__":
    main()
