# Chaîne DevSecOps

## Architecture de l'infrastructure en production

Image de l'architecture au format PNG ou SVG, déposée dans `docs/projet/`.

![Architecture de l'infrastructure en production](architecture.png)

## Chaîne, du commit à l'exploitation

### Contrôles

| Contrôle | Étape | Ce qu'il détecte | Bloque, alerte ou périodique | Pourquoi |
|---|---|---|---|---|
| Tests, dont le contrôle d'accès | Pull request et push sur `main` | Régression, dont un agent qui lit le dossier d'un autre | Bloque | Les scanners ne connaissent pas nos règles d'accès ; c'est l'exigence centrale du service |
| Gitleaks | Pull request et push sur `main` | Secrets dans tout l'historique Git | Bloque | Dépôt public : un secret poussé doit être considéré comme compromis (E2) |
| Trivy (image) | Pull request et push sur `main` | Failles connues des paquets de l'image et des bibliothèques Python | Bloque sur les critiques avec correctif ; rapport pour les autres | Bloquer tout finirait par faire désactiver le contrôle (E4) |

### Résultats

| Résultat | Contrôle | Corrigé ou accepté | Justification | Lien |
|---|---|---|---|---|
| Faille d'accès introduite volontairement : `assert 200 == 404` | Tests | Non fusionnée (PR fermée) | Preuve que le contrôle bloque | [PR #4](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/pull/4), [run](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/actions/runs/47542395341/job/145743384407?pr=4) |
| 54 failles HIGH, 0 CRITICAL, dans l'image de base Debian 13.8 ; 0 faille dans les bibliothèques Python | Trivy | Voir lignes suivantes | Aucun blocage : pas de critique | [run Trivy du 06/12](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/actions/runs/47646282153) |
| util-linux (montage, `nsenter`) et systemd-homed : pas de correctif publié | Trivy | Accepté, revue à la prochaine mise à jour de l'image | Outils système que l'application n'appelle pas ; l'attaquant devrait déjà exécuter du code dans un conteneur non root, en lecture seule, sans capacités | idem |
| OpenSSL : déni de service via QUIC, correctif 3.5.10 disponible | Trivy | Reporté (mise à jour de l'image de base par Dependabot) | Le service parle HTTP sur TCP, pas QUIC ; correctif attendu avec la prochaine image de base | idem |
| SQLite : déni de service par dépassement de tampon, pas de correctif | Trivy | Accepté, revue à la prochaine mise à jour | Requêtes paramétrées, aucune requête SQL écrite par un utilisateur | idem |
