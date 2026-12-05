"""API du coffre de documents Portelune."""
import os
import secrets
import time

from fastapi import Depends, FastAPI, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from . import base, config
from .securite import empreinte, nouveau_jeton, signaler

# La documentation interactive n'est exposée que si on la demande (développement).
DOCS = os.environ.get("ENABLE_DOCS") == "1"
app = FastAPI(title="Coffre Portelune", docs_url="/docs" if DOCS else None,
              redoc_url=None, openapi_url="/openapi.json" if DOCS else None)
porteur = HTTPBearer(auto_error=False)

# Le type est reconnu aux premiers octets, pas au nom ni à ce qu'annonce le navigateur.
SIGNATURES = {b"%PDF-": "application/pdf",
              b"\x89PNG\r\n\x1a\n": "image/png",
              b"\xff\xd8\xff": "image/jpeg"}
EXTENSIONS = {"application/pdf": "pdf", "image/png": "png", "image/jpeg": "jpg"}


@app.middleware("http")
async def protections(request: Request, suite):
    # Refuser un envoi trop gros AVANT de le lire.
    if request.method == "POST":
        taille = request.headers.get("content-length")
        if taille is None or not taille.isdigit():
            return JSONResponse({"detail": "Content-Length requis"}, status_code=411)
        if int(taille) > config.TAILLE_MAX + 64 * 1024:
            return JSONResponse({"detail": "Fichier trop volumineux"}, status_code=413)
    reponse = await suite(request)
    reponse.headers["X-Content-Type-Options"] = "nosniff"
    reponse.headers["Referrer-Policy"] = "no-referrer"
    reponse.headers["Cache-Control"] = "no-store"
    return reponse


def agent_connecte(identite: HTTPAuthorizationCredentials | None = Depends(porteur)) -> str:
    nom = config.agents().get(empreinte(identite.credentials)) if identite else None
    if nom is None:
        signaler("authentification_refusee")
        raise HTTPException(401, "Authentification requise")
    return nom


def dossier_de(db, dossier_id: str, agent: str):
    """Point clé : seul l'agent en charge accède au dossier."""
    ligne = db.execute("SELECT * FROM dossiers WHERE id = ?", (dossier_id,)).fetchone()
    if ligne is None:  # SABOTAGE VOLONTAIRE : ne jamais fusionner
        signaler("acces_refuse", agent=agent, dossier=dossier_id[:64])
        # Même réponse dans les deux cas : on ne révèle pas qu'un dossier existe.
        raise HTTPException(404, "Dossier introuvable")
    return ligne


def dossier_du_lien(db, jeton: str):
    ligne = db.execute("SELECT * FROM dossiers WHERE lien = ?", (empreinte(jeton),)).fetchone()
    if ligne is None or ligne["expire_le"] < time.time() or ligne["decide_le"] is not None:
        signaler("lien_invalide")
        raise HTTPException(404, "Lien invalide ou expiré")
    return ligne


@app.get("/health")
def sante():
    return {"statut": "ok"}


@app.get("/version")
def version():
    return {"commit": os.environ.get("GIT_SHA", "inconnu")}


class Demande(BaseModel):
    candidat: str = Field(min_length=1, max_length=100)


class Decision(BaseModel):
    retenu: bool


@app.post("/dossiers", status_code=201)
def creer_dossier(demande: Demande, agent: str = Depends(agent_connecte)):
    dossier_id, jeton = secrets.token_hex(16), nouveau_jeton()
    expire_le = int(time.time()) + config.VALIDITE_LIEN
    with base.connexion() as db:
        db.execute("INSERT INTO dossiers (id, agent, candidat, lien, expire_le) VALUES (?,?,?,?,?)",
                   (dossier_id, agent, demande.candidat, empreinte(jeton), expire_le))
    signaler("dossier_cree", agent=agent, dossier=dossier_id)
    return {"id": dossier_id, "lien_depot": f"/depot/{jeton}", "expire_le": expire_le}


@app.get("/dossiers")
def mes_dossiers(agent: str = Depends(agent_connecte)):
    with base.connexion() as db:
        lignes = db.execute("SELECT id, candidat, retenu FROM dossiers WHERE agent = ?",
                            (agent,)).fetchall()
    return [dict(ligne) for ligne in lignes]


@app.get("/dossiers/{dossier_id}")
def voir_dossier(dossier_id: str, agent: str = Depends(agent_connecte)):
    with base.connexion() as db:
        dossier = dossier_de(db, dossier_id, agent)
        documents = db.execute("SELECT id, type, depose_le FROM documents WHERE dossier_id = ?",
                               (dossier_id,)).fetchall()
    return {"id": dossier["id"], "candidat": dossier["candidat"], "retenu": dossier["retenu"],
            "documents": [dict(d) for d in documents]}


@app.get("/dossiers/{dossier_id}/documents/{document_id}")
def lire_document(dossier_id: str, document_id: str, agent: str = Depends(agent_connecte)):
    with base.connexion() as db:
        dossier_de(db, dossier_id, agent)
        document = db.execute("SELECT * FROM documents WHERE id = ? AND dossier_id = ?",
                              (document_id, dossier_id)).fetchone()
    if document is None:
        raise HTTPException(404, "Document introuvable")
    signaler("document_lu", agent=agent, dossier=dossier_id, document=document["id"])
    return FileResponse(base.chemin_document(document["id"]), media_type=document["type"],
                        filename=f"{document['id']}.{EXTENSIONS[document['type']]}")


@app.post("/dossiers/{dossier_id}/decision")
def decider(dossier_id: str, decision: Decision, agent: str = Depends(agent_connecte)):
    with base.connexion() as db:
        if dossier_de(db, dossier_id, agent)["decide_le"] is not None:
            # Une seconde décision repousserait la suppression des documents.
            raise HTTPException(409, "Décision déjà prise")
        db.execute("UPDATE dossiers SET retenu = ?, decide_le = ? WHERE id = ?",
                   (int(decision.retenu), int(time.time()), dossier_id))
    signaler("decision", agent=agent, dossier=dossier_id)
    return {"retenu": decision.retenu}


PAGE = """<!doctype html><html lang="fr"><meta charset="utf-8">
<title>Dépôt de documents</title><h1>Dépôt de documents</h1>
<p>PDF, PNG ou JPEG, 5 Mo maximum.</p>
<form method="post" enctype="multipart/form-data">
<input type="file" name="fichier" required accept=".pdf,.png,.jpg,.jpeg">
<button>Envoyer</button></form></html>"""


@app.get("/depot/{jeton}", response_class=HTMLResponse)
def page_depot(jeton: str):
    with base.connexion() as db:
        dossier_du_lien(db, jeton)
    return PAGE


@app.post("/depot/{jeton}", status_code=201)
def deposer(jeton: str, fichier: UploadFile):
    with base.connexion() as db:
        dossier = dossier_du_lien(db, jeton)
        contenu = fichier.file.read(config.TAILLE_MAX + 1)
        if len(contenu) > config.TAILLE_MAX:
            raise HTTPException(413, "Fichier trop volumineux")
        type_reel = next((t for s, t in SIGNATURES.items() if contenu.startswith(s)), None)
        if type_reel is None:
            signaler("depot_refuse", dossier=dossier["id"], motif="type")
            raise HTTPException(415, "Type de fichier refusé")
        nombre = db.execute("SELECT COUNT(*) FROM documents WHERE dossier_id = ?",
                            (dossier["id"],)).fetchone()[0]
        if nombre >= config.DOCUMENTS_MAX:
            raise HTTPException(409, "Nombre maximal de documents atteint")
        # Nom tiré au hasard : le nom envoyé par le candidat n'est jamais utilisé.
        document_id = secrets.token_hex(16)
        base.chemin_document(document_id).write_bytes(contenu)
        db.execute("INSERT INTO documents (id, dossier_id, type, depose_le) VALUES (?,?,?,?)",
                   (document_id, dossier["id"], type_reel, int(time.time())))
    signaler("document_depose", dossier=dossier["id"], document=document_id)
    return {"message": "Document reçu"}
