# Chaîne DevSecOps

## Architecture de l'infrastructure en production

Le client appelle le service en HTTPS ; Azure tire l'image signée depuis GHCR par son digest ; le pipeline GitHub agit sur Azure par deux identités OIDC, sans aucun secret stocké.

![Architecture de l'infrastructure en production](architecture.svg)

## Chaîne, du commit à l'exploitation

![Chaîne DevSecOps, du commit à l'exploitation](chaine.svg)

### Contrôles

| Contrôle | Étape | Ce qu'il détecte | Bloque, alerte ou périodique | Pourquoi |
|---|---|---|---|---|
| Tests, dont le contrôle d'accès | Pull request et push sur `main` | Régression, dont un agent qui lit le dossier d'un autre | Bloque | Les scanners ne connaissent pas nos règles d'accès ; c'est l'exigence centrale du service |
| Gitleaks | Pull request et push sur `main` | Secrets dans tout l'historique Git | Bloque | Dépôt public : un secret poussé doit être considéré comme compromis (E2) |
| Trivy (image) | Pull request et push sur `main` | Failles connues des paquets de l'image et des bibliothèques Python | Bloque sur les critiques avec correctif ; rapport pour les autres | Bloquer tout finirait par faire désactiver le contrôle (E4) |
| Terraform : format et validité | Pull request et push sur `main` | Code d'infrastructure mal formé ou invalide | Bloque | Une erreur est vue avant d'atteindre Azure (E5) |
| Checkov | Pull request et push sur `main` | Configurations dangereuses connues dans le Terraform | Bloque | Contrôle générique maintenu par d'autres ; couvre ce que nous n'avons pas pensé à écrire (E5) |
| Règles Rego (conftest) | Pull request et push sur `main` | HTTP en clair, image sans digest, secret en clair, ressource hors liste, stockage public, dépassement de taille | Bloque | Nos propres exigences : Checkov n'a pas vu le HTTP autorisé (voir résultats). Les règles ont leurs tests (E5) |
| Publication signée : SBOM, signature Cosign, attestation | Push sur `main` | Image non produite par le pipeline, composants inconnus | Bloque la publication (critique corrigeable) | On doit prouver quel code, quelles dépendances et quel pipeline ont fabriqué la version (E3) |
| Vérification avant déploiement : commit dans `main`, signature, attestation | Déploiement | Image non signée par `publish.yml` sur `main`, commit hors `main` | Bloque | Azure ne vérifie pas les signatures : c'est le pipeline qui refuse (E3) |
| Approbation de l'environnement `production` | Déploiement | Mise en production par une seule personne | Bloque (relecteur autre que l'auteur) | Personne ne met du code en production seul (E1) |

### Résultats

| Résultat | Contrôle | Corrigé ou accepté | Justification | Lien |
|---|---|---|---|---|
| Faille d'accès introduite volontairement : `assert 200 == 404` | Tests | Non fusionnée (PR fermée) | Preuve que le contrôle bloque | [PR #4](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/pull/4), [run](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/actions/runs/47542395341/job/145743384407?pr=4) |
| 54 failles HIGH, 0 CRITICAL, dans l'image de base Debian 13.8 ; 0 faille dans les bibliothèques Python | Trivy | Voir lignes suivantes | Aucun blocage : pas de critique | [run Trivy du 06/12](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/actions/runs/47646282153) |
| util-linux (montage, `nsenter`) et systemd-homed : pas de correctif publié | Trivy | Accepté, revue à la prochaine mise à jour de l'image | Outils système que l'application n'appelle pas ; l'attaquant devrait déjà exécuter du code dans un conteneur non root, en lecture seule, sans capacités | idem |
| OpenSSL : déni de service via QUIC, correctif 3.5.10 disponible | Trivy | Reporté (mise à jour de l'image de base par Dependabot) | Le service parle HTTP sur TCP, pas QUIC ; correctif attendu avec la prochaine image de base | idem |
| SQLite : déni de service par dépassement de tampon, pas de correctif | Trivy | Accepté, revue à la prochaine mise à jour | Requêtes paramétrées, aucune requête SQL écrite par un utilisateur | idem |
| HTTP en clair autorisé introduit volontairement (`allow_insecure_connections = true`) | Règles Rego (R2) | Non fusionnée (PR fermée) | Preuve que le contrôle bloque ; Checkov est resté vert sur cette même PR : sans nos règles, la faille passait | [PR #21](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/pull/21) |
| Déploiement du 08/12 : image vérifiée (signature, attestation), approuvé par un autre membre, `/version` renvoie le commit déployé `f7a46c3` | Vérification avant déploiement, approbation `production` | Conforme | Prouve la chaîne de bout en bout (E1, E3) | [run](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/actions/runs/48161894661) |
| Ruleset de `main` : six contrôles obligatoires, branche à jour, approbation d'un propriétaire (`CODEOWNERS`) sur `/.github/`, `/infra/` et `/policy/` | Ruleset, `CODEOWNERS` | Conforme | Aucune fusion sans contrôles verts ni relecture d'une autre personne (E1) ; le développeur ESN n'est pas propriétaire de ces dossiers | `preuves/e1-checks-obligatoires.png`, `preuves/e1-codeowners.png` |
| Scan quotidien de l'image qui tourne en production : aucune faille critique avec correctif (image lue dans Azure par son digest, puis scannée) | Scan planifié (Trivy) | Conforme, aucune alerte nécessaire | L'étape d'alerte et d'échec est ignorée quand il n'y a rien à corriger ; en cas de faille, une issue s'ouvre avec une échéance à 72 h (E4) | [run](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/actions/runs/48338088757), `preuves/e4-scan-production.png` |
| Détection de dérive : l'image et le réglage HTTPS servis par Azure sont ceux que Terraform attend | Détection de dérive | Conforme, aucune dérive | Une modification manuelle ferait ouvrir une issue et rougir le run (E5) | `preuves/e5-drift-aucune-derive.png` |
| Déploiement du 09/12 : le contrôle final s'est arrêté à la première réponse du service, celle de l'ancienne version, et le run `deploy #3` a échoué à cette étape | Contrôle de `/version` après déploiement | Corrigé : le script attend maintenant que le service annonce le commit choisi (branche `fix-version-check`) | Le contrôle a refusé de valider ce qu'il ne pouvait pas prouver, mais il pouvait échouer à tort lors d'une mise à jour (E3) | Correctif : branche `fix-version-check`, commit `b10b87e` (PR vers `main`, relue par un propriétaire du code car elle touche `.github/`). Seconde tentative du run `deploy #3` verte |
