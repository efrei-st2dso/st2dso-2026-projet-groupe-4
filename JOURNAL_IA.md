# Journal IA

Une ligne par tâche confiée à une IA (pas par message).

| Date | Outil | Tâche confiée | Vérifié comment | Erreur de l'IA repérée |
|---|---|---|---|---|
| 03/12 | Claude | Lecture de l'énoncé et plan du projet | À compléter | À compléter |
| 03/12 | Claude | Explication et réglage du ruleset sur `main` | Modification directe de `README.md` sur `main` refusée par GitHub | Menu annoncé « Rules » alors que l'interface affiche « Rulesets » |
| 04/12 | Claude | Squelette du dépôt (dossiers, `.gitignore`, `.dockerignore`, `CODEOWNERS`, ce journal) | À compléter après relecture en pull request | À compléter |
| 04/12 | Claude | Première version de l'application, tests et dépendances verrouillées | 8 tests exécutés avec succès sur notre PC le 04/12 ; test manuel le 05/12 : dépôt et consultation réussis, l'agent Bob reçoit 404 sur le dossier d'Alice ; relecture du code à faire en PR | À compléter |
| 04/12 | Claude | Dockerfile durci et `.dockerignore` | Sur notre PC le 04/12 : `docker build` réussi, `/health` répond, `id` donne uid=10001 (non root), conteneur `healthy` avec système de fichiers en lecture seule et capacités retirées | À compléter |
| 05/12 | Claude | Script `essai_local.py` pour tester à la main | Lancé sur notre PC, connexion avec les jetons affichés réussie | À compléter |
| 05/12 | Claude | Pipeline CI, premier contrôle : tests | Run GitHub Actions réussi le 05/12 sur la PR #3 (job `tests`, 13 s) | À compléter |
| 05/12 | Claude | Ajout de Gitleaks au pipeline (version et empreinte épinglées) | Run réussi le 05/12 sur la PR #5, `tests` et `gitleaks` verts | À compléter |
| 05/12 | Claude | Configuration Dependabot (pip, docker, github-actions) | À compléter : onglet Dependabot et première PR ouverte | À compléter |
