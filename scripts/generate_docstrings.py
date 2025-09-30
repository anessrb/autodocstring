import ast
import os
import sys
from pathlib import Path
import requests
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

# Configuration de l'API (on utilise OpenRouter par défaut)
API_KEY = os.getenv('OPENROUTER_API_KEY')
API_URL = 'https://openrouter.ai/api/v1/chat/completions'


# Si tu préfères Mistral, décommente ces lignes :
# API_KEY = os.getenv('MISTRAL_API_KEY')
# API_URL = 'https://api.mistral.ai/v1/chat/completions'


def has_docstring(node):
    """Vérifie si une fonction/classe a déjà une docstring."""
    return (ast.get_docstring(node) is not None)


def get_function_signature(node):
    """Extrait la signature d'une fonction."""
    args = []
    for arg in node.args.args:
        args.append(arg.arg)
    return f"{node.name}({', '.join(args)})"


def generate_docstring_with_llm(function_code, function_name):
    """Génère une docstring en utilisant l'API LLM."""

    prompt = f"""Generate a concise Google-style docstring for this Python function.
Only return the docstring content (without the triple quotes).

Function:
{function_code}

Format:
Brief description.

Args:
    param_name (type): Description.

Returns:
    type: Description.
"""

    headers = {
        'Authorization': f'Bearer {API_KEY}',
        'Content-Type': 'application/json'
    }

    data = {
        'model': 'meta-llama/llama-3.3-8b-instruct:free',  # ou 'mistral/mistral-large-latest' pour Mistral
        'messages': [
            {'role': 'user', 'content': prompt}
        ],
        'temperature': 0.3
    }

    try:
        response = requests.post(API_URL, headers=headers, json=data, timeout=30)
        response.raise_for_status()
        result = response.json()
        docstring = result['choices'][0]['message']['content'].strip()
        return docstring
    except Exception as e:
        print(f"❌ Erreur lors de la génération pour {function_name}: {e}")
        return None


def insert_docstring(file_path, node, docstring, source_lines):
    """Insère une docstring dans le code source."""
    # Trouver la ligne après la définition (def ou class)
    insert_line = node.body[0].lineno if node.body else node.lineno + 1

    # Calculer l'indentation
    func_line = source_lines[node.lineno - 1]
    indent = len(func_line) - len(func_line.lstrip())
    docstring_indent = ' ' * (indent + 4)

    # Formater la docstring
    formatted_docstring = f'{docstring_indent}"""{docstring}"""\n'

    # Insérer dans les lignes source
    source_lines.insert(insert_line - 1, formatted_docstring)

    return source_lines


def process_file(file_path):
    """Traite un fichier Python pour ajouter des docstrings."""
    print(f"\n📄 Traitement de {file_path}")

    with open(file_path, 'r', encoding='utf-8') as f:
        source_code = f.read()
        source_lines = source_code.splitlines(keepends=True)

    try:
        tree = ast.parse(source_code)
    except SyntaxError as e:
        print(f"❌ Erreur de syntaxe dans {file_path}: {e}")
        return

    # Collecter toutes les fonctions et classes sans docstring
    nodes_to_document = []

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            if not has_docstring(node):
                # Extraire le code de la fonction/classe
                start_line = node.lineno - 1
                end_line = node.end_lineno if hasattr(node, 'end_lineno') else start_line + 10
                func_code = ''.join(source_lines[start_line:end_line])

                nodes_to_document.append({
                    'node': node,
                    'code': func_code,
                    'name': node.name
                })

    if not nodes_to_document:
        print(f"✅ Toutes les fonctions/classes ont déjà des docstrings")
        return

    print(f"🔍 Trouvé {len(nodes_to_document)} éléments sans docstring")

    # Générer les docstrings (en ordre inverse pour ne pas décaler les numéros de ligne)
    modified = False
    for item in reversed(nodes_to_document):
        print(f"  ⏳ Génération pour {item['name']}...", end=' ')
        docstring = generate_docstring_with_llm(item['code'], item['name'])

        if docstring:
            source_lines = insert_docstring(file_path, item['node'], docstring, source_lines)
            modified = True
            print("✅")
        else:
            print("❌")

    # Sauvegarder le fichier modifié
    if modified:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.writelines(source_lines)
        print(f"💾 Fichier mis à jour: {file_path}")


def main():
    """Point d'entrée principal."""

    if not API_KEY:
        print("❌ Clé API manquante! Vérifie ton fichier .env")
        sys.exit(1)

    # Trouver tous les fichiers Python dans src/
    src_dir = Path('src')

    if not src_dir.exists():
        print("❌ Le dossier 'src/' n'existe pas")
        sys.exit(1)

    python_files = list(src_dir.rglob('*.py'))

    if not python_files:
        print("❌ Aucun fichier Python trouvé dans 'src/'")
        sys.exit(1)

    print(f"🚀 Début de la génération des docstrings pour {len(python_files)} fichier(s)")

    for file_path in python_files:
        if file_path.name != '__init__.py':  # On skip les __init__.py
            process_file(file_path)

    print("\n✅ Génération terminée!")


if __name__ == '__main__':
    main()