# Journal IA

Une ligne par tâche confiée à une IA (pas par message).

| Date | Outil | Tâche confiée | Vérifié comment | Erreur de l'IA repérée |
|---|---|---|---|---|
| 03/12 | Claude | Lecture de l'énoncé et plan du projet | À compléter | Aucune erreur |
| 04/12 | Claude | Squelette du dépôt (dossiers, `.gitignore`, `.dockerignore`, `CODEOWNERS`, ce journal) | À compléter après relecture en pull request | Aucune erreur |
| 04/12 | Claude | Première version de l'application, tests et dépendances verrouillées | 8 tests exécutés avec succès sur notre PC le 04/12 ; test manuel le 05/12 : dépôt et consultation réussis, l'agent Bob reçoit 404 sur le dossier d'Alice ; relecture du code à faire en PR | Aucune erreur |
| 04/12 | Claude | Dockerfile durci et `.dockerignore` | Sur notre PC le 04/12 : `docker build` réussi, `/health` répond, `id` donne uid=10001 (non root), conteneur `healthy` avec système de fichiers en lecture seule et capacités retirées | Aucune erreur |
| 05/12 | Claude | Script `essai_local.py` pour tester à la main | Lancé sur notre PC, connexion avec les jetons affichés réussie | Aucune erreur |
| 05/12 | Claude | Pipeline CI, premier contrôle : tests | Run GitHub Actions réussi le 05/12 sur la PR #3 (job `tests`, 13 s) | Aucune erreur |
| 05/12 | Claude | Ajout de Gitleaks au pipeline (version et empreinte épinglées) | Run réussi le 05/12 sur la PR #5, `tests` et `gitleaks` verts | Aucune erreur |
| 05/12 | Claude | Configuration Dependabot (pip, docker, github-actions) | À compléter : onglet Dependabot et première PR ouverte | Aucune erreur |
| 06/12 | Claude | Job Trivy sur l'image (version et empreinte épinglées) | À compléter : run GitHub Actions | Je n'ai pas pu exécuter Trivy moi-même (base de failles inaccessible) : workflow non testé avant la PR |
