# État d'implémentation — GLD Transfer

## Décision fonctionnelle confirmée

GLD Transfer est exclusivement destiné aux contributions financières à God's Life Demonstration (GLD). Les transferts entre particuliers (P2P) ne font pas partie du service et ne doivent apparaître ni dans l'interface publique, ni dans l'administration, ni dans les validations métier.

## Architecture préparée

- Modèle international multi-pays et multi-devises pour les contributions destinées à GLD.
- Registre administratif des prestataires de paiement, licences, contrats et parcours de contribution.
- Parcours bloqués par défaut ; aucune activation de paiement réel dans cette phase.
- Permissions dédiées aux administrateurs internationaux et vérification distincte du créateur.
- Journal d'audit des actions administratives.
- Séparation des contributions GLD et des autres opérations financières.

## Vérifications automatisées

Dernier commit de code contrôlé : `2424dced0a1b54ad3644e96e1bfdd0a2ce53d16f`.

- Construction de l'image Docker pour validation, sans publication ni déploiement : réussie (runs #171 push et #172 pull request).
- Installation neuve et migrations sur PostgreSQL temporaire : réussies.
- Mise à niveau additive sur une base temporaire : réussie.
- Présence des trois tables du registre et des sept permissions dédiées : vérifiée.
- Présence des routes protégées du registre : vérifiée.
- Contrôles d'accès HTTP réels : non authentifié = 401 ; utilisateur authentifié sans affectation GLD = 403.
- Les quatre jobs GitHub Actions du commit contrôlé sont terminés avec succès : build Docker et tests d'acceptation, chacun sur push et pull request.

Les contrôles de sécurité ajoutés dans le dernier commit revérifient l'état actif et les dates d'expiration de la licence et du contrat avant l'approbation et le test sandbox. Ces essais utilisent uniquement des bases et identités temporaires. Ils ne touchent pas à PostgreSQL de production.

## Limites avant toute mise en production

- Les pages publiques et le tableau de bord doivent encore être vérifiés dans un navigateur réel.
- Les règles juridiques, licences, contrats, frais et conditions doivent être confirmés pays par pays avant toute activation.
- Aucun prestataire, pays, tarif ou moyen de paiement n'est déclaré actif.
- Aucun paiement réel, encaissement ou transfert de fonds n'est disponible.
- Ne pas exécuter de migration sur PostgreSQL de production, ne pas modifier le ZIP original et ne pas déployer cette branche sans validation explicite.

## Navigation publique préparée

- « À propos » présente la vision, la mission et les objectifs de GLD.
- « Participer » distingue proposition d'engagement, contribution financière et informations sur les moyens de contribution.
- GLD Transfer présente uniquement les contributions destinées à GLD ; aucun lien de paiement n'est actif.

## Permissions dédiées

- `transfer.providers.view`
- `transfer.providers.manage`
- `transfer.providers.verify`
- `transfer.corridors.view`
- `transfer.corridors.manage`
- `transfer.corridors.approve`
- `transfer.audit.view`

Les noms techniques historiques contenant « corridors » désignent les parcours de contribution GLD, jamais des transferts entre particuliers.

## Production

La demande de fusion reste une demande de préparation distincte de `gld-consolidation`. Aucun changement Railway ni PostgreSQL de production n'a été effectué. La fusion et le déploiement restent suspendus jusqu'à la vérification visuelle et fonctionnelle des pages, afin de préserver le tableau de bord GLD actuellement fonctionnel.
