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

## Vérifications à effectuer lors du build et de la recette

1. Le build doit exécuter le lint PHP et `php artisan route:list` déjà présents dans le Dockerfile.
2. Confirmer au build que les deux migrations s'exécutent dans l'ordre attendu sur une base de test vide et sur une base de test préexistante.
3. Tester avec un administrateur international : lecture, création, vérification, approbation sandbox et audit.
4. Tester avec un utilisateur finance sans permission Transfer : accès refusé (HTTP 403).
5. Tester sans affectation globale active : accès refusé (HTTP 403).
6. Ouvrir le tableau de bord avec `?module=transfer-registry`, actualiser la page, puis utiliser le bouton Retour et le bouton du navigateur.
7. Vérifier les liens publics `/transfer` et les liens de navigation sur mobile.

## Limites connues

- Le code source Laravel complet provient du ZIP historique ; le dépôt contient le ZIP et les scripts de superposition. L'ensemble des routes et liens internes de chaque module du tableau de bord ne peut donc pas être certifié par une simple lecture des seuls scripts d'overlay.
- Le dépôt contient des workflows Docker et Laravel, mais aucun run n'est associé au commit de préparation. Le workflow Docker se déclenche sur les push de `gld-consolidation` et les PR vers `main` (pas sur cette PR, dont la base est `gld-consolidation`) ; le workflow Laravel ne surveille pas encore les nouveaux overlays Transfer. Il existe un déclencheur manuel dans GitHub Actions, mais aucun lancement n'a été effectué. Le lint du Dockerfile et la recette authentifiée restent obligatoires.
- La préparation ne doit pas être déployée sur Railway avant revue du diff et tests sur un environnement non productif.
- Ne pas réinitialiser PostgreSQL, ne pas modifier le ZIP original et ne pas activer de transferts réels.
