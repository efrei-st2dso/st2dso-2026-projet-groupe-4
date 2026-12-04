"""Crée le jeton d'un agent. Lancement : python -m coffre.jeton alice"""
import sys

from .securite import empreinte, nouveau_jeton

if __name__ == "__main__":
    nom = sys.argv[1]
    jeton = nouveau_jeton()
    print(f"Jeton à remettre à l'agent (affiché une seule fois) : {jeton}")
    print(f"Valeur à mettre dans AGENTS : {nom}:{empreinte(jeton)}")
