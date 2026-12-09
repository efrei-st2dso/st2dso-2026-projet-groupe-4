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
| 06/12 | Claude | Job Trivy sur l'image (version et empreinte épinglées) | Job `image` vert dans la CI des PR fusionnées ensuite (c'est un contrôle obligatoire du ruleset) | Je n'ai pas pu exécuter Trivy moi-même (base de failles inaccessible) : workflow non testé avant la PR |
| 07/12 | Claude | Workflow `publish` : image taguée par commit, SBOM CycloneDX, signature Cosign sans clé | Run `publish` vert (run 48097678084), paquet GHCR visible et public, signature vérifiée à la main puis par le workflow `deploy` | Aucune erreur |
| 08/12 | Claude | Terraform (Container App), workflow `infra` (fmt, validate, Checkov) | Plan relu en PR, run vert, déploiement réel réussi le 08/12 (run 48161894661) | Terraform non exécutable de mon côté (registre bloqué) : le code a été validé seulement par la CI du groupe |
| 08/12 | Claude | Workflow `deploy` : vérification de la signature, déploiement par digest, contrôle de `/version` | Run 48161894661 : approbation requise, déploiement réussi, `/version` renvoie le commit attendu | Aucune erreur (le délai du premier appel est dû au démarrage à froid, pas à un échec) |
| 08/12 | Claude | Règles Rego R1 à R7 et leurs tests (politique sur le plan Terraform) | Tests unitaires conftest ; sabotage volontaire (HTTP autorisé) : PR #21 rouge, règle R2 citée dans le log | Aucune erreur |
| 08/12 | Claude | Mise en route de la démo : jetons des agents et variable `AGENTS` | Dépôt de document réussi en production avec un jeton de démo | Incident de notre côté : deux jetons de démo collés dans le chat. Considérés comme compromis, régénérés, nouvelles empreintes dans `AGENTS` |
| 09/12 | Claude | Détection de dérive (`drift.yml`) | Run vert le 09/12 après correction | Première version fausse : l'identité Plan n'a pas le droit `listSecrets` (403 sur `terraform plan`). Version réécrite avec `terraform output` et `az resource show` |
| 09/12 | Claude | Scan quotidien de l'image en production (`scan.yml`, E4) | Testé avec de faux résultats Trivy (3 cas) puis run `scan-production` #1 vert le 09/12 (étapes d'alerte ignorées) | Une fois, j'ai lancé des commandes git dans votre dossier : verrou `index.lock` et fichiers en double à nettoyer. Depuis, je ne fais que de la lecture |
| 09/12 | Claude | `menaces.md`, `CODEOWNERS` | À compléter après relecture par le groupe | À compléter |
| 09/12 | Claude | Contrôle final du workflow `deploy` (`/version` doit renvoyer le commit déployé) | Premier essai du run `deploy #3` rouge à la dernière étape ; seconde tentative verte (le service répondait déjà le bon commit) ; correctif préparé sur la branche `fix-version-check` | Erreur de l'IA : la boucle s'arrêtait à la première réponse du service, sans vérifier que c'était le bon commit (l'ancienne version répondait encore pendant le remplacement). Vu au premier déploiement d'une mise à jour, pas au tout premier déploiement |
| 09/12 | Claude | Montage de la vidéo de secours (découpe, zoom du terminal, accélération des attentes, bandeaux) | Images contrôlées par échantillonnage ; le son n'a pas pu être écouté par l'IA : à vérifier en regardant la vidéo en entier. Version finale ramenée à 2 min 55 s (limite de 3 min) : voix accélérée, attentes accélérées, un passage de 3 s retiré à la demande du groupe | Aucune erreur repérée |
