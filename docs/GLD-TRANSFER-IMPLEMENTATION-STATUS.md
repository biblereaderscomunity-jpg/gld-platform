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

- Le build Docker complet a réussi sur la branche de préparation, sans publication d'image ni déploiement.
- Les migrations ont réussi sur deux bases PostgreSQL temporaires indépendantes : installation complète à vide et mise à niveau additive d'un schéma GLD préexistant. Les trois tables Transfer et les sept permissions dédiées ont été vérifiées dans les deux bases.
- Les 11 routes API protégées du registre sont présentes.
- Les contrôles de code confirment la vérification de l'affectation globale active, des dates `starts_at` / `ends_at` et du refus 403 en cas de permission insuffisante.
- Runs d'acceptation verts : PR https://github.com/biblereaderscomunity-jpg/gld-platform/actions/runs/50374677312 et push https://github.com/biblereaderscomunity-jpg/gld-platform/actions/runs/50374668931.

### Non exécutées — ne pas présenter comme validées

- Recette API HTTP réelle avec sessions/tokens : administrateur international autorisé, utilisateur sans droit Transfer (HTTP 403), affectation globale absente ou expirée (HTTP 403). Les contrôles actuels sont des vérifications statiques du garde d'accès, pas des appels API authentifiés.
- Recette navigateur réelle : ouverture directe, rechargement, précédent/suivant et affichage mobile.
- Revue fonctionnelle et juridique de chaque corridor avant activation.

## Limites et décision de déploiement

- Le code Laravel complet provient du ZIP historique ; le dépôt contient le ZIP et les scripts d'overlay.
- Le workflow Laravel existant vérifie la branche de production et ne constitue pas une preuve de test de cette préparation Transfer.
- La PR reste en brouillon et ne doit pas être fusionnée ni déployée sur Railway tant que les contrôles non exécutés ci-dessus ne sont pas réalisés sur un environnement non productif.
- Aucune migration n'a été exécutée sur PostgreSQL de production. Ne pas réinitialiser PostgreSQL, ne pas modifier le ZIP original et ne pas activer de transferts réels.
- GLD Giving et GLD Transfer restent strictement séparés : le registre des corridors Transfer n'accepte que `p2p_remittance`; les contributions GLD ne peuvent pas être enregistrées comme corridors P2P.


## Organisation publique demandée

- La rubrique « À propos » est distincte de GLD INFO et présente brièvement GLD, sa vision, sa mission et ses objectifs.
- La rubrique « Participer » propose trois parcours visibles : proposer une idée / s'engager, participer financièrement, et accéder aux applications de transfert.
- Les applications de transfert sont un sous-menu de « Participer » ; aucun prestataire ou lien de transaction n'est affiché comme disponible avant validation.
- La participation financière est distincte des transferts P2P. La page publique informe sur les contributions GLD, sans activer de paiement.
