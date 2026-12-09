# Décisions

Dépôt : https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4 (les « PR #n » renvoient à ses pull requests).

## 1. Ce qui bloque la mise en production (E1, E4)

### Contexte

Personne ne doit mettre du code en production seul (E1), et une faille critique dans une dépendance doit être corrigée en production en moins de 72 heures, week-end compris (E4). Il faut donc décider quels contrôles bloquent, à quel moment, et qui agit quand une faille apparaît après le déploiement.

### Options étudiées

1. Une seule barrière : relecture de la pull request.
2. Relecture de la PR, plus approbation d'un relecteur à chaque déploiement, plus scan de sécurité bloquant.
3. Bloquer sur toute faille HIGH ou CRITICAL.
4. Scanner uniquement au moment du build.

### Choix

Trois barrières, la troisième étant périodique :

- **Ruleset sur `main`** : six contrôles obligatoires (tests, gitleaks, image, terraform, checkov, policy), une approbation d'une personne autre que le dernier à avoir poussé, liste de contournement vide.
- **Environnement `production`** : le déploiement attend l'approbation d'un relecteur (AlexVzq7 ou eth03), l'auto-approbation est interdite, l'administrateur ne peut pas contourner, seule la branche `main` peut déployer.
- **E4** : Trivy bloque en CI les failles critiques qui ont un correctif. Un scan quotidien, week-end compris, vérifie l'image **qui tourne** en production et ouvre une issue avec une échéance à 72 h. Budget : détection au plus 24 h après la publication de la faille ; correctif (PR Dependabot ou mise à jour de l'image de base) relu et fusionné en 24 h ; publication, déploiement et approbation en 12 h ; marge de 12 h.

### Options écartées et pourquoi

- **Relecture de PR seule** : le workflow de déploiement pourrait être lancé par une seule personne. La seconde barrière sur l'environnement ferme ce trou.
- **Bloquer sur toute faille HIGH** : l'image de base Debian en a 54 sans correctif publié. Le blocage permanent finirait par faire désactiver le contrôle. On bloque ce qui est critique et corrigeable.
- **Scan au build seulement** : une faille publiée après le déploiement resterait invisible tant que personne ne pousse de code.

### Risque accepté

- Les failles HIGH et les failles sans correctif ne bloquent pas (elles sont suivies dans `chaine.md`).
- Jusqu'à 24 h entre la publication d'une faille et sa détection.
- Le déploiement du correctif exige l'approbation d'un des deux relecteurs de l'environnement : si les deux sont indisponibles, l'échéance de 72 h peut être dépassée.

### Trace (commit ou run)

- [PR #1](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/pull/1) : fusion bloquée tant qu'une autre personne n'avait pas approuvé.
- [PR #4](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/pull/4) : faille d'accès volontaire, CI rouge, non fusionnée.
- [PR #28](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/pull/28) : scan quotidien de l'image en production ; [run du scan, vert](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/actions/runs/48338088757).
- [Déploiement du 08/12](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/actions/runs/48161894661) en attente d'approbation puis approuvé (captures `preuves/e1-*.png`).

## 2. Accès du pipeline à la plateforme et secrets (E2)

### Contexte

Le pipeline doit agir sur Azure sans qu'aucun secret de production ne soit dans le dépôt (public) ni connu d'un développeur. L'application a aussi besoin de jetons pour ses agents.

### Options étudiées

1. Un secret client Azure stocké dans les secrets GitHub.
2. Une identité fédérée OIDC unique.
3. Deux identités fédérées OIDC, de droits différents.

Pour les jetons des agents : les stocker en clair, ou ne stocker que leurs empreintes.

### Choix

- **Deux identités OIDC, sans aucun secret stocké.** *Plan* : lecture seule, utilisable depuis `main` et les pull requests. *Deploy* : utilisable uniquement par un job de l'environnement `production`. Les identifiants sont des variables GitHub non secrètes.
- **Jetons des agents** : seules leurs empreintes SHA-256 sont dans la variable `AGENTS`. Le jeton lui-même n'est jamais stocké.
- Gitleaks analyse tout l'historique à chaque PR.

### Options écartées et pourquoi

- **Secret client dans GitHub** : un secret longue durée que quiconque peut modifier un workflow pourrait chercher à exfiltrer.
- **Identité unique avec droits d'écriture** : une pull request pourrait déployer. La séparation Plan/Deploy empêche cela.
- **Jetons en clair** dans le dépôt, Terraform ou une variable : exposés à tous les lecteurs.

### Risque accepté

- Les empreintes sont visibles dans la variable `AGENTS` ; elles ne permettent pas de retrouver les jetons.
- L'identité Plan ne peut pas lire les secrets de la Container App (erreur 403 `listSecrets`) : la détection de dérive compare donc l'image et le réglage HTTPS, pas les secrets.
- **Incident** : deux jetons de démonstration ont été collés par erreur dans une conversation avec l'IA. Ils ont été considérés comme compromis, régénérés, et les nouvelles empreintes remplacent les anciennes dans `AGENTS`.

### Trace (commit ou run)

- [PR #12](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/pull/12) (accès Azure par identité fédérée) et [PR #14](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/pull/14) (test de connexion OIDC en lecture seule).
- [PR #5](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/pull/5) : Gitleaks bloquant.
- [Déploiement du 08/12](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/actions/runs/48161894661) : connexion avec l'identité Deploy, sans secret.

## 3. Preuve de ce qui tourne en production (E3)

### Contexte

On doit pouvoir prouver quel code, quelles dépendances et quel pipeline ont produit la version en production.

### Options étudiées

1. Déployer l'image par tag (`latest` ou un numéro de version).
2. Déployer par tag de commit, sans signature.
3. Signer avec une clé que nous gardons.
4. Signer sans clé (Cosign, identité du workflow GitHub) et déployer par digest.

### Choix

- L'image est construite par le workflow `publish`, taguée avec le commit, accompagnée d'un SBOM CycloneDX et d'une signature Cosign sans clé qui atteste l'identité du workflow `publish.yml` sur `main`.
- Le déploiement se fait **par digest** (`image@sha256:…`). Avant de déployer, le workflow `deploy` vérifie que le commit est dans `main`, que la signature est valide et que l'identité signataire est la bonne.
- Après le déploiement, l'appel à `/version` doit renvoyer le commit attendu.
- Une règle Rego refuse tout déploiement dont l'image n'est pas référencée par digest.

### Options écartées et pourquoi

- **Tag mutable** : le contenu derrière `latest` peut changer sans que personne s'en aperçoive.
- **Clé de signature stockée** : un secret de plus à protéger, contraire à E2.
- **Ne pas vérifier** : Azure ne contrôle pas les signatures, c'est au pipeline de refuser.

### Risque accepté

- Confiance dans GitHub, GHCR et Sigstore.
- Les fournisseurs Terraform ne sont pas encore verrouillés par un fichier `.terraform.lock.hcl` : un fournisseur piégé n'est pas détecté par hash. À faire si le temps le permet.

### Trace (commit ou run)

- [PR #15](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/pull/15) : publication signée ; [run publish](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/actions/runs/48097678084).
- [PR #18](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/pull/18) : workflow de déploiement ; [run du 08/12](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/actions/runs/48161894661) (captures `preuves/e3-*.png`).

## 4. Décision libre : bloquer une configuration d'infrastructure dangereuse et détecter les modifications manuelles (E5)

### Contexte

Une configuration dangereuse (par exemple le HTTP en clair) ne doit pas pouvoir être déployée, et une modification faite à la main dans Azure doit être détectée.

### Options étudiées

1. Checkov seul.
2. Règles Rego (conftest) seules.
3. Checkov et Rego ensemble.
4. Détection de dérive : `terraform plan -refresh-only`, ou comparaison de l'état attendu avec Azure.
5. Correction automatique de la dérive.

### Choix

- **Checkov et nos règles Rego R1 à R7**, tous deux bloquants en PR, avec des tests unitaires pour les règles.
- **Détection de dérive quotidienne** : le workflow compare l'image et le réglage HTTPS attendus (sortie Terraform) avec ce qu'Azure sert réellement, ouvre une issue en cas d'écart et devient rouge.

### Options écartées et pourquoi

- **Checkov seul** : il est resté vert sur la PR #21 où le HTTP en clair était autorisé. Sans nos règles, la faille passait.
- **Rego seul** : on perd les contrôles génériques maintenus par d'autres.
- **`terraform plan -refresh-only`** : l'identité Plan n'a pas le droit de lister les secrets (403). Écarté au profit de la comparaison directe.
- **Correction automatique** : appliquer sans approbation contredirait E1.

### Risque accepté

- La détection ne couvre que l'image et le réglage HTTPS, pas toute la configuration.
- Une dérive peut rester jusqu'à 24 h avant d'être détectée.

### Trace (commit ou run)

- [PR #16](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/pull/16) (Terraform), [PR #17](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/pull/17) (Checkov), [PR #20](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/pull/20) (règles Rego).
- [PR #21](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/pull/21) : HTTP en clair volontaire, Rego rouge, Checkov vert, non fusionnée.
- [PR #27](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/pull/27) : détection de dérive.

## 5. Décision libre : hébergement à coût zéro et ses limites

### Contexte

Le budget est de 0 euro. Il faut une image accessible à Azure sans secret supplémentaire, et un service qui ne coûte rien quand personne ne l'utilise.

### Options étudiées

1. Azure Container Registry (payant).
2. GHCR privé : Azure aurait besoin d'un identifiant de lecture, donc d'un secret.
3. GHCR public.
4. Container App avec réplique toujours active, ou réduite à zéro.

### Choix

GHCR public, car l'image contient le code (déjà public) mais aucun secret ni document. Container App réduite à zéro quand elle est inutilisée, avec stockage éphémère.

### Options écartées et pourquoi

- **ACR** : coût.
- **GHCR privé** : il faudrait stocker un identifiant, ce qui va contre E2.
- **Réplique toujours active** : coût sans bénéfice pour une maquette.

### Risque accepté

- Le code de l'image est lisible par tous (le dépôt l'est déjà).
- Les documents sont perdus à chaque redémarrage du conteneur : acceptable avec des documents de test, inacceptable avec de vrais documents.
- Démarrage à froid : le premier appel peut prendre quelques secondes.

### Trace (commit ou run)

- [Run publish](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/actions/runs/48097678084) et capture `preuves/e3-paquet-ghcr-public.png` : paquet public.
- [PR #16](https://github.com/efrei-st2dso/st2dso-2026-projet-groupe-4/pull/16) : Container App (réduction à zéro, stockage éphémère).
