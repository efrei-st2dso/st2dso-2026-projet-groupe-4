"""Jetons et journal de sécurité."""
import hashlib
import json
import logging
import secrets
import sys
import time

journal = logging.getLogger("coffre.securite")
if not journal.handlers:
    sortie = logging.StreamHandler(sys.stdout)
    sortie.setFormatter(logging.Formatter("%(message)s"))
    journal.addHandler(sortie)
    journal.setLevel(logging.INFO)


def nouveau_jeton() -> str:
    return secrets.token_urlsafe(32)


def empreinte(jeton: str) -> str:
    """On ne stocke que l'empreinte : une fuite de la base ne donne pas les jetons."""
    return hashlib.sha256(jeton.encode()).hexdigest()


def signaler(evenement: str, **details) -> None:
    """Une ligne JSON par événement. Ne jamais y mettre de jeton ni de contenu."""
    journal.info(json.dumps({"ts": int(time.time()), "evenement": evenement, **details}))
