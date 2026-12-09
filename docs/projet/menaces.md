# Menaces

## Périmètre

Coffre de documents Portelune : une API (conteneur Python) qui reçoit et sert des documents d'agents, publiée sur Azure Container Apps. Le périmètre couvre la chaîne complète : dépôt GitHub, pipeline GitHub Actions, registre d'images (GHCR), infrastructure Terraform et service en production. Hors périmètre : le poste des développeurs et l'infrastructure interne de la plateforme Azure du cours. Aucun vrai document personnel : uniquement des documents de test.

## Menaces retenues

| Menace | Cible (service ou chaîne) | Exigence concernée | Priorité | Contrôle qui la couvre |
|---|---|---|---|---|
| Une seule personne pousse du code en production (malveillant ou par erreur) | Chaîne : dépôt et déploiement | E1 | Haute | Ruleset sur `main` (1 approbation d'une autre personne que le dernier pousseur, bypass vide), environnement `production` avec relecteurs et auto-approbation interdite |
| Un prestataire (ESN) modifie la chaîne ou accède à la production | Chaîne : `.github/`, `infra/`, `policy/` | E1 | Moyenne | `CODEOWNERS` (l'ESN ne possède pas ces dossiers), aucun rôle ni accès à la production |
| Un secret de production finit dans le dépôt ou chez un développeur | Dépôt et pipeline | E2 | Haute | Gitleaks bloquant en CI, connexion Azure par OIDC (aucun secret stocké), dépôt avec empreintes (SHA-256) des jetons uniquement |
| Une identité cloud du pipeline est détournée | Pipeline vers Azure | E2 | Haute | Deux identités séparées : Plan en lecture seule, Deploy utilisable uniquement par un job `environment: production` |
| L'image en production n'est pas celle qu'on a construite | Registre vers Container App | E3 | Haute | Signature Cosign sans clé (identité du workflow `publish`), SBOM, déploiement par digest, vérification avant déploiement, contrôle de `/version` après |
| Une dépendance ou l'image de base contient une faille critique | Application et image | E4 | Haute | Trivy bloquant en CI, Dependabot, scan quotidien de l'image en production avec issue et échéance à 72 h |
| Une configuration d'infrastructure dangereuse est déployée (HTTP, accès ouvert) | Infrastructure Terraform | E5 | Haute | `terraform validate`, Checkov et règles Rego R1 à R7 bloquants en PR, plan produit en PR, puis refait et appliqué tel quel au déploiement |
| Une modification manuelle est faite dans Azure | Infrastructure en production | E5 | Moyenne | Détection de dérive quotidienne (état Terraform comparé à Azure), issue ouverte |
| Un agent accède aux documents d'un autre (contrôle d'accès cassé) | Application | Confidentialité des documents | Haute | Tests de contrôle d'accès bloquants en CI (preuve : PR #4) |

## Risques acceptés

- **Détection d'une attaque en cours (ancienne E6)** : cette exigence a été retirée du projet. Nous n'avons ni supervision ni alerte sur les attaques en production. Une intrusion pourrait donc durer sans être vue. Risque accepté, à traiter dans une version ultérieure.
- **Stockage éphémère** : les documents sont perdus si le conteneur redémarre. Acceptable pour une maquette de test, inacceptable avec de vrais documents.
- **Image publique sur GHCR** : elle contient le code mais aucun secret ni document. Choix fait pour que Azure puisse la tirer sans identifiant.
