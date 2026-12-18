# État d'implémentation — GLD Transfer

## Décision fonctionnelle confirmée

GLD Transfer est exclusivement destiné aux contributions financières à God's Life Demonstration (GLD). Les transferts entre particuliers (P2P) ne font pas partie du service et ne doivent apparaître ni dans l'interface publique, ni dans l'administration, ni dans les validations métier.

## Architecture préparée

- Modèle international multi-pays et multi-devises pour les contributions destinées à GLD.
- Registre administratif des prestataires de paiement, licences, contrats, moyens de contribution et vérifications.
- Parcours de contribution bloqués par défaut.
- Permissions dédiées aux administrateurs internationaux.
- Vérification et approbation par des administrateurs distincts.
- Journal d'audit des actions administratives.
- Séparation stricte entre contributions GLD et autres opérations financières.

## Sécurité et limites actuelles

- Aucun paiement réel n'est activé.
- Aucun prestataire ou moyen de paiement n'est présenté comme disponible avant vérification de licence, contrat et essais requis.
- Aucun argent de contributeur n'est conservé ou transféré par GLD dans cette phase.
- Aucune migration n'a été exécutée sur PostgreSQL de production.
- Ne pas réinitialiser PostgreSQL, ne pas modifier le ZIP original et ne pas déployer cette branche sans validation explicite.
- Les essais automatisés utilisent uniquement des bases PostgreSQL temporaires.

## Navigation publique préparée

- « À propos » présente brièvement GLD, sa vision, sa mission et ses objectifs.
- « Participer » permet de proposer une idée ou un engagement, de participer financièrement, et d'accéder aux informations sur GLD Transfer.
- GLD Transfer est présenté comme un moyen de contribuer financièrement à GLD depuis différents pays.
- Les liens vers des applications ou prestataires de paiement restent informatifs et inactifs jusqu'à validation.

## Permissions dédiées

- `transfer.providers.view`
- `transfer.providers.manage`
- `transfer.providers.verify`
- `transfer.corridors.view` (nom technique historique du registre des parcours)
- `transfer.corridors.manage`
- `transfer.corridors.approve`
- `transfer.audit.view`

Les permissions historiques contenant le mot « corridors » sont conservées pour compatibilité interne dans cette branche ; elles désignent uniquement les parcours de contribution GLD, jamais des transferts entre particuliers.

## Vérifications encore nécessaires

- Compilation Docker et tests d'acceptation sur PostgreSQL temporaire : réussis sur le commit `b670cda` (18 décembre 2026).
- Les tests HTTP réels d'autorisation (notamment les réponses 401/403) restent à ajouter et à exécuter sur une base temporaire ; les contrôles actuels de permission sont statiques.
- Vérifier les vues publiques et le tableau de bord en navigateur avant toute intégration.
- Obtenir les validations juridiques, licences et contrats avant toute activation.

## Production

La branche de préparation et sa PR restent séparées de la branche de production `gld-consolidation`. Aucune modification Railway ou PostgreSQL de production n'est demandée par cette étape.
