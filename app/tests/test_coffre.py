import time

import pytest
from fastapi.testclient import TestClient

from coffre.main import app
from coffre.purge import purger
from coffre.securite import empreinte

PDF = b"%PDF-1.4 document de test"


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    monkeypatch.setenv("AGENTS", f"alice:{empreinte('jeton-alice')},bob:{empreinte('jeton-bob')}")
    return TestClient(app)


def agent(nom):
    return {"Authorization": f"Bearer jeton-{nom}"}


def creer(client):
    return client.post("/dossiers", json={"candidat": "Candidat Test"}, headers=agent("alice")).json()


def deposer(client, dossier, contenu=PDF):
    return client.post(dossier["lien_depot"], files={"fichier": ("a.pdf", contenu)})


def test_health(client):
    assert client.get("/health").json() == {"statut": "ok"}


def test_sans_jeton_refuse(client):
    assert client.get("/dossiers").status_code == 401


def test_parcours_complet(client):
    dossier = creer(client)
    assert client.get(dossier["lien_depot"]).status_code == 200
    assert deposer(client, dossier).status_code == 201
    vue = client.get(f"/dossiers/{dossier['id']}", headers=agent("alice")).json()
    document = vue["documents"][0]["id"]
    lu = client.get(f"/dossiers/{dossier['id']}/documents/{document}", headers=agent("alice"))
    assert lu.content == PDF


def test_un_autre_agent_ne_voit_rien(client):
    dossier = creer(client)
    deposer(client, dossier)
    document = client.get(f"/dossiers/{dossier['id']}", headers=agent("alice")).json()["documents"][0]["id"]
    chemin = f"/dossiers/{dossier['id']}"
    assert client.get(chemin, headers=agent("bob")).status_code == 404
    assert client.get(f"{chemin}/documents/{document}", headers=agent("bob")).status_code == 404
    assert client.post(f"{chemin}/decision", json={"retenu": True}, headers=agent("bob")).status_code == 404
    assert client.get("/dossiers", headers=agent("bob")).json() == []


def test_type_et_taille_refuses(client):
    dossier = creer(client)
    assert deposer(client, dossier, b"<script>alert(1)</script>").status_code == 415
    assert deposer(client, dossier, PDF + b"0" * (6 * 1024 * 1024)).status_code == 413


def test_lien_invente_ou_expire(client, monkeypatch):
    assert client.get("/depot/inconnu").status_code == 404
    dossier = creer(client)
    dans_huit_jours = time.time() + 8 * 24 * 3600
    monkeypatch.setattr(time, "time", lambda: dans_huit_jours)
    assert deposer(client, dossier).status_code == 404


def test_decision_ferme_le_lien_puis_purge_a_30_jours(client):
    dossier = creer(client)
    deposer(client, dossier)
    chemin = f"/dossiers/{dossier['id']}/decision"
    assert client.post(chemin, json={"retenu": False}, headers=agent("alice")).status_code == 200
    assert client.post(chemin, json={"retenu": True}, headers=agent("alice")).status_code == 409
    assert deposer(client, dossier).status_code == 404
    maintenant = int(time.time())
    assert purger(maintenant + 29 * 24 * 3600) == 0
    assert purger(maintenant + 31 * 24 * 3600) == 1


def test_le_jeton_du_lien_n_est_pas_journalise(client, caplog):
    dossier = creer(client)
    with caplog.at_level("INFO", logger="coffre.securite"):
        deposer(client, dossier)
    assert dossier["lien_depot"].split("/")[-1] not in caplog.text
