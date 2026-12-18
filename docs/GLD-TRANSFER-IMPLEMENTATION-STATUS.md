# GLD Transfer — état de préparation technique

Date : 18 décembre 2026  
Branche : `gld-transfer-international-preparation`  
Production cible : `gld-consolidation`

## Changements préparés

- La navigation publique commune inclut un lien direct vers `/transfer`.
- Le tableau de bord expose le registre Transfer après authentification et vérification du droit de consultation. L'ouverture directe par URL, le rechargement, ainsi que les événements navigateur précédent/suivant sont pris en charge par le script de navigation.
- Le registre est accessible depuis le tableau de bord par le paramètre `?module=transfer-registry` ; le bouton du tableau de bord met également à jour l'URL pour permettre le partage et le rechargement de cette page.
- Les endpoints du registre utilisent des permissions dédiées :
  - `transfer.providers.view`
  - `transfer.providers.manage`
  - `transfer.providers.verify`
  - `transfer.corridors.view`
  - `transfer.corridors.manage`
  - `transfer.corridors.approve`
  - `transfer.audit.view`
- Une migration additive crée ces permissions et les rattache uniquement aux rôles d'administration internationale déjà connus (`global-administrator` et `international-administrator`). Elle ne crée aucun utilisateur, ne modifie aucun périmètre d'affectation et ne touche pas aux tables comptables. La relation Eloquent `Role::permissions()` et les modèles `Role` / `Permission` sont confirmés par le seeder d'administration internationale présent dans le dépôt.
- Les endpoints conservent l'authentification Sanctum et vérifient l'affectation globale active, ses dates de validité (`starts_at` / `ends_at`) ainsi que la permission précise pour chaque action. Les permissions financières génériques ne servent plus de substitut aux droits Transfer.

## Vérifications et résultats

### Réussies sur la branche de préparation

- Le build Docker complet a réussi sur le commit `fcb587ebda536d81a1ba1b7624b55f08f57af546`, via les événements push et pull request.
- Le Dockerfile exécute les overlays Transfer, les contrôles PHP intégrés et `php artisan route:list`; l'image est construite en validation seulement (`push: false`), sans déploiement.
- Les deux runs GitHub Actions sont verts :
  - PR : https://github.com/biblereaderscomunity-jpg/gld-platform/actions/runs/50372343773
  - Push : https://github.com/biblereaderscomunity-jpg/gld-platform/actions/runs/50372336550

### Non exécutées — ne pas présenter comme validées

- Migration des tables Transfer sur une base PostgreSQL temporaire.
- Recette API authentifiée : administrateur international autorisé, utilisateur finance sans droit Transfer (HTTP 403), affectation globale absente ou expirée (HTTP 403).
- Recette navigateur réelle : ouverture directe, rechargement, précédent/suivant et affichage mobile.
- Revue fonctionnelle et juridique de chaque corridor avant activation.

## Limites et décision de déploiement

- Le code Laravel complet provient du ZIP historique ; le dépôt contient le ZIP et les scripts d'overlay.
- Le workflow Laravel existant vérifie la branche de production et ne constitue pas une preuve de test de cette préparation Transfer.
- La PR reste en brouillon et ne doit pas être fusionnée ni déployée sur Railway tant que les contrôles non exécutés ci-dessus ne sont pas réalisés sur un environnement non productif.
- Aucune migration n'a été exécutée sur PostgreSQL de production. Ne pas réinitialiser PostgreSQL, ne pas modifier le ZIP original et ne pas activer de transferts réels.
