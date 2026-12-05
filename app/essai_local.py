"""Pour essayer l'application sur son PC. Lancement : python essai_local.py

Crée deux agents avec des jetons neufs à chaque démarrage, puis lance le serveur.
Ne pas utiliser en production.
"""
import os

import uvicorn

from coffre.securite import empreinte, nouveau_jeton

if __name__ == "__main__":
    jetons = {"alice": nouveau_jeton(), "bob": nouveau_jeton()}
    os.environ["AGENTS"] = ",".join(f"{nom}:{empreinte(j)}" for nom, j in jetons.items())
    os.environ["ENABLE_DOCS"] = "1"
    print("\n=== À coller dans le bouton Authorize ===")
    for nom, jeton in jetons.items():
        print(f"\nJeton de {nom.upper()} :\n{jeton}")
    print("\nPage à ouvrir : http://127.0.0.1:8000/docs")
    print("Pour arrêter : Ctrl+C\n", flush=True)
    uvicorn.run("coffre.main:app", host="127.0.0.1", port=8000, access_log=False)
