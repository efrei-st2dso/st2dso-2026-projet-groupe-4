# Application : le coffre de documents

| Fichier | Rôle |
|---|---|
| `coffre/main.py` | Les adresses (routes) de l'application et les contrôles d'accès |
| `coffre/securite.py` | Jetons et journal de sécurité |
| `coffre/base.py` | Stockage local, provisoire |
| `coffre/config.py` | Limites et configuration |
| `coffre/purge.py` | Suppression 30 jours après la décision |
| `coffre/jeton.py` | Création du jeton d'un agent |
| `tests/` | Tests automatiques |

## Lancer sur son PC (PowerShell, depuis `app/`)

    py -3.12 -m venv .venv
    .\.venv\Scripts\python -m pip install --require-hashes -r requirements-dev.txt
    .\.venv\Scripts\python -m pytest -q
    .\.venv\Scripts\python -m coffre.jeton alice

La dernière commande affiche un jeton et une valeur `alice:...`. Puis :

    $env:AGENTS = "alice:...la valeur affichée..."
    $env:ENABLE_DOCS = "1"
    .\.venv\Scripts\python -m uvicorn coffre.main:app --no-access-log

Ouvrir http://127.0.0.1:8000/docs, bouton **Authorize**, coller le jeton.

`--no-access-log` est volontaire : le lien de dépôt contient un jeton, qui ne doit pas finir dans les journaux.

## Limites connues
- Stockage local, sans chiffrement par l'application.
- Pas encore de limitation du nombre de requêtes.
- La purge doit être planifiée au déploiement.
- Les documents ne passent pas à l'antivirus.

## Dépendances
Modifier `requirements.in`, puis régénérer le fichier verrouillé avec `uv pip compile --universal --python-version 3.12 --generate-hashes`.
