# Auto Documentation Project

## Vue d'ensemble du projet

Ce projet est un système automatisé de génération de docstrings Python utilisant l'API Mistral AI. Il analyse les fichiers Python, détecte les fonctions et classes sans documentation, génère automatiquement des docstrings au format Google Style, puis déploie une documentation HTML complète via Sphinx et GitHub Pages.

## Table des matières

1. [Architecture du projet](#architecture-du-projet)
2. [Fonctionnalités principales](#fonctionnalités-principales)
3. [Structure des fichiers](#structure-des-fichiers)
4. [Flow d'exécution](#flow-dexécution)
5. [Technologies utilisées](#technologies-utilisées)
6. [Configuration et prérequis](#configuration-et-prérequis)
7. [Utilisation](#utilisation)
8. [Pipeline CI/CD](#pipeline-cicd)
9. [Exemple pratique](#exemple-pratique)

---

## Architecture du projet

Le projet suit une architecture modulaire avec trois composants principaux :

```
autodocstring/
│
├── src/                           # Code source à documenter
│   ├── __init__.py
│   └── example.py                 # Exemple de fichier Python
│
├── scripts/                       # Scripts d'automatisation
│   └── generate_docstrings.py    # Script principal de génération
│
├── docs/                          # Configuration Sphinx
│   ├── source/                    # Fichiers source de documentation
│   │   ├── conf.py               # Configuration Sphinx
│   │   ├── index.rst             # Page d'accueil
│   │   └── modules.rst           # Index des modules
│   ├── build/                     # Documentation HTML générée
│   ├── Makefile                  # Commandes de build Sphinx
│   └── requirements.txt          # Dépendances Sphinx
│
├── .github/workflows/            # Workflows GitHub Actions
│   └── docs.yml                  # Pipeline CI/CD
│
├── requirements.txt              # Dépendances Python du projet
├── .env                          # Variables d'environnement (clés API)
└── README.md                     # Ce fichier
```

---

## Fonctionnalités principales

### 1. Génération automatique de docstrings
- **Détection intelligente** : Parse les fichiers Python avec le module `ast` pour identifier les fonctions et classes sans docstring
- **Génération via IA** : Utilise Mistral AI (modèle `mistral-small-latest`) pour créer des docstrings contextuelles et précises
- **Format Google Style** : Les docstrings générées suivent les conventions Google avec sections Args, Returns, Raises

### 2. Modification en place
- Insertion automatique des docstrings dans les fichiers source
- Préservation de l'indentation et du formatage du code original
- Traitement des fichiers modifiés ou de l'ensemble du dossier `src/`

### 3. Documentation Sphinx
- Génération automatique d'une documentation HTML navigable
- Support du thème Read the Docs pour une présentation professionnelle
- Extraction automatique des docstrings avec `sphinx-apidoc`

### 4. Déploiement automatisé
- Publication automatique sur GitHub Pages
- Mise à jour de la documentation à chaque push sur la branche `main`

---

## Flow d'exécution

### Flow détaillé du script `generate_docstrings.py`

```
┌─────────────────────────────────────────────────────────────┐
│ 1. INITIALISATION                                           │
│    - Chargement des variables d'environnement               │
│    - Vérification de MISTRAL_API_KEY                        │
│    - Définition du dossier source (src/)                    │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│ 2. SÉLECTION DES FICHIERS À TRAITER                         │
│    - Mode 1 : Fichiers modifiés uniquement (ONLY_CHANGED=1) │
│    - Mode 2 : Tous les fichiers .py sous src/              │
│    - Exclusion des __init__.py                              │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│ 3. ANALYSE PAR FICHIER                                      │
│    Pour chaque fichier Python :                             │
│    a) Lecture du contenu                                    │
│    b) Parse avec ast.parse() → AST (Abstract Syntax Tree)   │
│    c) Parcours de l'arbre avec ast.walk()                   │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│ 4. DÉTECTION DES ÉLÉMENTS SANS DOCSTRING                    │
│    - Identification des FunctionDef, AsyncFunctionDef        │
│    - Identification des ClassDef                            │
│    - Vérification : ast.get_docstring(node) est None        │
│    - Extraction du bloc de code correspondant               │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│ 5. GÉNÉRATION DES DOCSTRINGS VIA MISTRAL API                │
│    Pour chaque élément sans docstring :                     │
│    a) Construction du prompt avec :                          │
│       - Type (function/class)                               │
│       - Nom de l'élément                                    │
│       - Code source complet                                 │
│       - Instructions de formatage Google Style              │
│    b) Appel HTTP POST à api.mistral.ai/v1/chat/completions  │
│       - Headers : Authorization Bearer + API Key            │
│       - Body : {model, messages, temperature: 0.2}          │
│    c) Extraction de la réponse JSON                         │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│ 6. INSERTION DES DOCSTRINGS DANS LE CODE                    │
│    - Calcul de la position d'insertion (après la signature) │
│    - Détection de l'indentation de base                     │
│    - Formatage avec triple quotes """                       │
│    - Insertion dans le tableau de lignes                    │
│    - Traitement en ordre inverse (du bas vers le haut)      │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│ 7. SAUVEGARDE DES MODIFICATIONS                             │
│    - Réécriture du fichier avec les docstrings ajoutées     │
│    - Encodage UTF-8                                         │
│    - Rapport des modifications effectuées                   │
└─────────────────────────────────────────────────────────────┘
```

### Exemple de prompt envoyé à Mistral AI

```
You are generating a concise Google-style Python docstring for the following function `fibonacci`.
Return only the docstring body (no triple quotes). Be precise, include parameter types
if inferable, returns, and raised errors.

Function code:
```python
def fibonacci(n):
    a, b = 0, 1
    sequence = []
    for _ in range(n):
        sequence.append(a)
        a, b = b, a + b
    return sequence
```

Format example:

Short one-line summary.

Args:
    param (type): Description.

Returns:
    type: Description.

Raises:
    ErrorType: When/why (if applicable).
```

### Exemple de réponse Mistral AI

```
Generates the first `n` numbers in the Fibonacci sequence.

Args:
    n (int): Number of Fibonacci numbers to generate.

Returns:
    list[int]: List containing the first `n` Fibonacci numbers.
```

---

## Pipeline CI/CD (GitHub Actions)

### Workflow `.github/workflows/docs.yml`

Le pipeline automatisé s'exécute en deux jobs séquentiels :

#### **Job 1 : `generate-docs`**

```
1. Checkout du code
   ├─→ Récupération du repo avec historique complet
   └─→ Branch : main

2. Configuration Python 3.11
   └─→ Installation via actions/setup-python@v5

3. Installation des dépendances
   ├─→ pip install requests
   ├─→ pip install sphinx sphinx_rtd_theme
   └─→ pip install -r docs/requirements.txt

4. Génération des docstrings
   ├─→ Exécution : python scripts/generate_docstrings.py
   ├─→ Variable d'env : MISTRAL_API_KEY (depuis GitHub Secrets)
   └─→ Modification des fichiers dans src/

5. Commit et push des docstrings
   ├─→ Configuration : git config user (github-actions[bot])
   ├─→ Staging : git add -A
   ├─→ Commit : "docs: auto-generate docstrings [skip ci]"
   └─→ Push vers main (si changements détectés)

6. Génération de la documentation Sphinx
   ├─→ sphinx-apidoc -f -o source ../src
   │   └─→ Génère automatiquement src.rst et modules.rst
   └─→ sphinx-build -b html source build/html
       └─→ Crée la documentation HTML dans build/html/

7. Upload de l'artifact
   └─→ Préparation pour déploiement GitHub Pages
```

#### **Job 2 : `deploy`**

```
1. Dépendance sur generate-docs (needs)

2. Déploiement sur GitHub Pages
   ├─→ Récupération de l'artifact
   ├─→ Configuration de l'environnement github-pages
   └─→ Publication via actions/deploy-pages@v4
```

### Déclencheurs du workflow

```yaml
on:
  push:
    branches: [ main ]
    paths:
      - "src/**/*.py"      # Modifications dans le code source
      - "docs/**"          # Modifications dans la documentation
  workflow_dispatch:        # Déclenchement manuel possible
```

---

## Technologies utilisées

### Backend et génération
- **Python 3.9+** : Langage principal
- **AST (Abstract Syntax Tree)** : Parse et analyse du code Python
- **Requests** : Communication HTTP avec l'API Mistral
- **Mistral AI API** : Modèle LLM `mistral-small-latest` pour la génération de texte

### Documentation
- **Sphinx** : Générateur de documentation
- **sphinx_rtd_theme** : Thème Read the Docs
- **sphinx.ext.autodoc** : Extraction automatique des docstrings
- **sphinx.ext.napoleon** : Support du style Google/NumPy
- **sphinx.ext.viewcode** : Liens vers le code source

### CI/CD et déploiement
- **GitHub Actions** : Automatisation des workflows
- **GitHub Pages** : Hébergement de la documentation statique
- **Git** : Versioning et commits automatiques

### Configuration
- **python-dotenv** : Gestion des variables d'environnement
- **YAML** : Configuration des workflows
- **reStructuredText (RST)** : Format de documentation Sphinx

---

## Configuration et prérequis

### 1. Variables d'environnement

Créer un fichier `.env` à la racine :

```bash
MISTRAL_API_KEY="votre_clé_api_mistral"
```

### 2. GitHub Secrets

Configurer dans les paramètres du repo GitHub (Settings > Secrets and variables > Actions) :

```
MISTRAL_API_KEY = votre_clé_api_mistral
```

### 3. Installation des dépendances

```bash
# Dépendances principales du projet
pip install -r requirements.txt

# Dépendances pour la documentation (optionnel en local)
pip install -r docs/requirements.txt
```

### 4. Activation de GitHub Pages

1. Aller dans Settings > Pages
2. Source : GitHub Actions
3. La documentation sera disponible à : `https://<votre-username>.github.io/<repo-name>/`

---

## Utilisation

### Mode 1 : Génération locale

```bash
# Générer les docstrings pour tous les fichiers sous src/
python scripts/generate_docstrings.py
```

### Mode 2 : Fichiers modifiés uniquement

```bash
# Traiter seulement les fichiers récemment modifiés
export ONLY_CHANGED=1
export CHANGED_FILES="src/example.py
src/autre_fichier.py"
python scripts/generate_docstrings.py
```

### Mode 3 : Build de la documentation en local

```bash
cd docs/

# Générer les fichiers .rst automatiquement
sphinx-apidoc -f -o source ../src

# Construire la documentation HTML
make html

# Ouvrir dans le navigateur
open build/html/index.html  # macOS
# ou
xdg-open build/html/index.html  # Linux
```

### Mode 4 : Déploiement automatique

```bash
# 1. Modifier un fichier dans src/
vim src/example.py

# 2. Commit et push
git add src/example.py
git commit -m "feat: ajout de nouvelle fonction"
git push origin main

# 3. Le workflow GitHub Actions se déclenche automatiquement :
#    - Génère les docstrings
#    - Commit les changements
#    - Build Sphinx
#    - Déploie sur GitHub Pages
```

---

## Exemple pratique

### Code initial sans docstring

```python
# src/example.py
def fibonacci(n):
    a, b = 0, 1
    sequence = []
    for _ in range(n):
        sequence.append(a)
        a, b = b, a + b
    return sequence
```

### Après exécution du script

```python
# src/example.py
def fibonacci(n):
    """Generates the first `n` numbers in the Fibonacci sequence.

    Args:
        n (int): Number of Fibonacci numbers to generate.

    Returns:
        list[int]: List containing the first `n` Fibonacci numbers.

    Raises:
        None."""
    a, b = 0, 1
    sequence = []
    for _ in range(n):
        sequence.append(a)
        a, b = b, a + b
    return sequence
```

### Résultat dans la documentation Sphinx

La documentation générée affichera automatiquement :

```
fibonacci(n)

  Generates the first n numbers in the Fibonacci sequence.

  Parameters:
    n (int) – Number of Fibonacci numbers to generate.

  Returns:
    List containing the first n Fibonacci numbers.

  Return type:
    list[int]
```

---

## Avantages du système

### 1. Automatisation complète
- Zéro intervention manuelle pour la documentation
- Intégration transparente dans le workflow de développement

### 2. Qualité et cohérence
- Docstrings uniformes au format Google Style
- Génération contextuelle via IA (compréhension du code)

### 3. Maintenance simplifiée
- Documentation toujours synchronisée avec le code
- Mise à jour automatique à chaque push

### 4. Accessibilité
- Documentation HTML navigable et consultable en ligne
- Recherche intégrée, index, liens vers le code source

### 5. Scalabilité
- Traite efficacement les gros projets
- Mode incrémental pour ne traiter que les fichiers modifiés

---

## Limitations et améliorations possibles

### Limitations actuelles
- Dépendance à l'API Mistral (nécessite connexion internet et clé API)
- Coût potentiel selon l'utilisation de l'API
- Qualité des docstrings dépendante du modèle LLM

### Améliorations futures possibles
- Support de plusieurs styles de docstrings (NumPy, Sphinx)
- Validation automatique de la qualité des docstrings générées
- Cache local pour éviter de régénérer les mêmes docstrings
- Support de langages supplémentaires (JavaScript, TypeScript, etc.)
- Ajout de tests unitaires pour le script de génération
- Configuration personnalisable via fichier YAML

---

## Commandes utiles

```bash
# Lister tous les fichiers Python dans src/
find src -name "*.py" -type f

# Vérifier la syntaxe d'un fichier Python
python -m py_compile src/example.py

# Nettoyer le build Sphinx
cd docs && make clean

# Afficher les logs GitHub Actions
gh run list  # Nécessite GitHub CLI
gh run view <run-id> --log

# Tester l'API Mistral manuellement
curl https://api.mistral.ai/v1/chat/completions \
  -H "Authorization: Bearer $MISTRAL_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model": "mistral-small-latest", "messages": [{"role": "user", "content": "Test"}]}'
```

---

## Dépannage

### Erreur "MISTRAL_API_KEY manquant"
- Vérifier que le fichier `.env` existe et contient la clé
- Vérifier que la clé est configurée dans GitHub Secrets

### Erreur de parsing AST
- Vérifier la syntaxe du fichier Python avec `python -m py_compile`
- S'assurer que le fichier est en UTF-8

### Documentation Sphinx ne se génère pas
- Vérifier que les dépendances sont installées : `pip install -r docs/requirements.txt`
- Vérifier les logs : `cd docs && sphinx-build -b html source build/html -v`

### GitHub Pages ne se met pas à jour
- Vérifier que le workflow s'est exécuté sans erreur (onglet Actions)
- Vérifier les permissions dans Settings > Actions > Workflow permissions
- Attendre quelques minutes (délai de propagation)

---

## Auteur et licence

- **Auteur** : Votre Nom
- **Version** : 1.0.0
- **Année** : 2025

---

## Ressources supplémentaires

- [Documentation Sphinx](https://www.sphinx-doc.org/)
- [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)
- [Mistral AI Documentation](https://docs.mistral.ai/)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [Python AST Module](https://docs.python.org/3/library/ast.html)
