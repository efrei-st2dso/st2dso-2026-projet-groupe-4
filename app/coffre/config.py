"""Configuration lue dans l'environnement : rien de secret dans le code."""
import os
from pathlib import Path

TAILLE_MAX = 5 * 1024 * 1024          # 5 Mo par document
DOCUMENTS_MAX = 10                    # par dossier
VALIDITE_LIEN = 7 * 24 * 3600         # secondes
CONSERVATION = 30 * 24 * 3600         # après la décision


def dossier_donnees() -> Path:
    chemin = Path(os.environ.get("DATA_DIR", "data"))
    (chemin / "documents").mkdir(parents=True, exist_ok=True)
    return chemin


def agents() -> dict[str, str]:
    """AGENTS="nom:empreinte_sha256,nom2:empreinte" -> {empreinte: nom}."""
    resultat = {}
    for entree in os.environ.get("AGENTS", "").split(","):
        nom, _, empreinte = entree.strip().partition(":")
        if nom and empreinte:
            resultat[empreinte] = nom
    return resultat
