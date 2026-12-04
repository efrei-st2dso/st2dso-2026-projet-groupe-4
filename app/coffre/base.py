"""Stockage local (SQLite et fichiers). Sera remplacé selon la plateforme choisie."""
import sqlite3
from contextlib import contextmanager

from . import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS dossiers (
    id TEXT PRIMARY KEY,
    agent TEXT NOT NULL,
    candidat TEXT NOT NULL,
    lien TEXT NOT NULL UNIQUE,
    expire_le INTEGER NOT NULL,
    retenu INTEGER,
    decide_le INTEGER
);
CREATE TABLE IF NOT EXISTS documents (
    id TEXT PRIMARY KEY,
    dossier_id TEXT NOT NULL REFERENCES dossiers(id),
    type TEXT NOT NULL,
    depose_le INTEGER NOT NULL
);
"""


@contextmanager
def connexion():
    base = sqlite3.connect(config.dossier_donnees() / "coffre.db")
    base.row_factory = sqlite3.Row
    try:
        base.executescript(SCHEMA)
        with base:
            yield base
    finally:
        base.close()


def chemin_document(document_id: str):
    return config.dossier_donnees() / "documents" / document_id
