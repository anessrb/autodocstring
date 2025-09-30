#!/usr/bin/env python3
"""
Generate missing Google-style docstrings using Mistral API (mistral-small-latest),
then write them back into source files under src/.

Env:
- MISTRAL_API_KEY  (required)
- ONLY_CHANGED=1   (optional) -> process only CHANGED_FILES
- CHANGED_FILES    (optional) -> newline-separated paths relative to repo root
"""

import ast
import os
import sys
from pathlib import Path
from typing import List, Optional, Tuple
import requests
from textwrap import dedent

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"

MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY", "").strip()
MODEL = "mistral-small-latest"
API_URL = "https://api.mistral.ai/v1/chat/completions"
HTTP_TIMEOUT = 45
TEMPERATURE = 0.2

def die(msg: str, code: int = 1):
    print(f"❌ {msg}")
    sys.exit(code)

def list_target_files() -> List[Path]:
    only_changed = os.getenv("ONLY_CHANGED", "0") == "1"
    changed = os.getenv("CHANGED_FILES", "").strip()
    if only_changed and changed:
        out: List[Path] = []
        for line in changed.splitlines():
            p = (REPO_ROOT / line.strip()).resolve()
            if p.suffix == ".py" and p.is_file() and SRC_DIR in p.parents:
                out.append(p)
        if out:
            return out
    return [p for p in SRC_DIR.rglob("*.py") if p.name != "__init__.py"]

def has_docstring(node: ast.AST) -> bool:
    return ast.get_docstring(node) is not None

def extract_code_block(lines: List[str], node: ast.AST) -> str:
    start = node.lineno - 1
    end = getattr(node, "end_lineno", node.lineno)
    return "".join(lines[start:end])

def build_prompt(code: str, kind: str, name: str) -> str:
    return dedent(f"""
    You are generating a concise Google-style Python docstring for the following {kind} `{name}`.
    Return only the docstring body (no triple quotes). Be precise, include parameter types
    if inferable, returns, and raised errors.

    {kind.capitalize()} code:
    ```python
    {code}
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

def call_mistral(prompt: str) -> Optional[str]:
    try:
        headers = {
            "Authorization": f"Bearer {MISTRAL_API_KEY}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": TEMPERATURE,
        }
        resp = requests.post(API_URL, headers=headers, json=payload, timeout=HTTP_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"].strip()
    except Exception as e:
        print(f"   ❌ LLM error: {e}")
        return None

def insert_docstring(lines: List[str], node: ast.AST, text: str) -> List[str]:
    insert_line = node.body[0].lineno if getattr(node, "body", None) else (node.lineno + 1)
    sig_line = lines[node.lineno - 1]
    base_indent = len(sig_line) - len(sig_line.lstrip(" "))
    indent = " " * (base_indent + 4)
    txt = text.strip()
    for q in ('"""', "'''"):
        if txt.startswith(q) and txt.endswith(q):
            txt = txt[len(q):-len(q)].strip()
    doc = f'{indent}"""' + txt + '"""\n'
    new_lines = list(lines)
    new_lines.insert(insert_line - 1, doc)
    return new_lines

def process_one_file(path: Path) -> bool:
    print(f"\n📄 {path.relative_to(REPO_ROOT)}")
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)
    try:
        tree = ast.parse(text)
    except SyntaxError as e:
        print(f"   ❌ Syntax error: {e}")
        return False

    targets: List[Tuple[ast.AST, str, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if not has_docstring(node):
                code_block = extract_code_block(lines, node)
                kind = "class" if isinstance(node, ast.ClassDef) else "function"
                targets.append((node, code_block, kind))

    if not targets:
        print("   ✅ Nothing to do (all documented).")
        return False

    print(f"   🔍 Missing docstrings: {len(targets)}")
    modified = False
    for node, code_block, kind in sorted(targets, key=lambda t: t[0].lineno, reverse=True):
        name = getattr(node, "name", "<unknown>")
        print(f"   ⏳ {kind} {name} ... ", end="", flush=True)
        prompt = build_prompt(code_block, kind, name)
        doc = call_mistral(prompt)
        if not doc:
            print("skip")
            continue
        lines = insert_docstring(lines, node, doc)
        modified = True
        print("✅")

    if modified:
        path.write_text("".join(lines), encoding="utf-8")
        print(f"   💾 Updated: {path.name}")
    return modified

def main():
    if not MISTRAL_API_KEY:
        die("MISTRAL_API_KEY manquant (env).")
    if not SRC_DIR.exists():
        die("Le dossier 'src/' est introuvable.")
    files = list_target_files()
    if not files:
        die("Aucun fichier cible .py trouvé sous 'src/'.")
    print(f"🚀 Provider=mistral | Model={MODEL}")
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
