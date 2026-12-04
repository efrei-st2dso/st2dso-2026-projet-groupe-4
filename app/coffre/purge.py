"""Supprime les documents 30 jours après la décision. Lancement : python -m coffre.purge"""
import time

from . import base, config
from .securite import signaler


def purger(maintenant: int | None = None) -> int:
    limite = (maintenant or int(time.time())) - config.CONSERVATION
    with base.connexion() as db:
        lignes = db.execute(
            "SELECT documents.id FROM documents JOIN dossiers ON dossiers.id = dossier_id "
            "WHERE decide_le IS NOT NULL AND decide_le <= ?",
            (limite,),
        ).fetchall()
        for ligne in lignes:
            base.chemin_document(ligne["id"]).unlink(missing_ok=True)
            db.execute("DELETE FROM documents WHERE id = ?", (ligne["id"],))
    signaler("purge", documents_supprimes=len(lignes))
    return len(lignes)


if __name__ == "__main__":
    purger()
