# GLD Transfer — Registre des prestataires et corridors

**Statut : spécification approuvée pour implémentation technique ; aucun prestataire ni corridor n'est actuellement autorisé par ce document.**

## 1. Objectif et limites

Le registre est un outil interne de diligence et de gouvernance. Il ne traite aucun paiement, ne détient aucun fonds et ne transforme pas GLD en prestataire de paiement ou de transfert. Les contributions GLD et les transferts P2P restent deux parcours distincts.

Aucun corridor ne peut être activé automatiquement. L'absence de preuve, une preuve expirée, un statut réglementaire incertain ou un contrat manquant maintient le corridor bloqué.

## 2. Registre des prestataires

Chaque fiche de prestataire doit contenir :

- Identité : dénomination légale, marque commerciale, forme juridique, pays d'incorporation, adresse professionnelle et numéro d'immatriculation.
- Réglementation : régulateur, juridiction, catégorie de licence, numéro de licence, titulaire légal, date d'émission, date d'expiration, statut officiel et lien vers la source officielle.
- Vérification : date de dernière vérification, personne GLD responsable, preuve archivée/référencée, prochaine date de revue et notes de diligence.
- Relation GLD : rôle exact du prestataire (PSP, banque, MTO, agent, acquéreur ou autre), entité contractante, référence du contrat, date de signature, date de fin et statut contractuel.
- Contrôles : politique AML/CFT/CPF, sanctions, KYC, protection des données, sécurité, plaintes, remboursements, incidents, SLA et continuité.
- Technique : documentation API, environnement sandbox, méthode d'authentification, signature des webhooks, idempotence, procédure de rapprochement et contact d'incident. Aucun secret ni identifiant sensible n'est enregistré dans la fiche.

Statuts autorisés : `draft`, `pending_verification`, `verified`, `suspended`, `expired`, `rejected`. Seul `verified` peut être considéré pour une activation de corridor, sous réserve de toutes les autres validations.

## 3. Registre des corridors

Un corridor identifie un couple pays d'envoi/pays de réception et la chaîne réelle des prestataires/agents. Champs requis :

- pays d'envoi et pays de réception ;
- devise d'envoi et devise de réception ;
- prestataire principal, agents/partenaires impliqués et rôle de chacun dans chaque pays ;
- services autorisés et moyens de paiement réellement couverts ;
- limites minimales/maximales et période de calcul, uniquement si confirmées par une source officielle ou contractuelle ;
- frais, méthode de calcul, taux de change, marge éventuelle, montant reçu estimé, durée de validité du devis et conditions d'annulation/remboursement ;
- source des règles et des limites, date de vérification, personne responsable et prochaine revue ;
- avis juridique local, contrat valide, preuve de licence pour chaque rôle réglementé et approbation GLD.

Statuts : `draft`, `pending_verification`, `blocked`, `approved_for_sandbox`, `sandbox_testing`, `approved_for_pilot`, `active`, `suspended`, `expired`, `closed`.

Le statut initial est toujours `blocked`. Le passage à `active` nécessite une validation humaine documentée, distincte de la personne ayant créé ou modifié la fiche, et une preuve valide pour toutes les juridictions concernées. Une expiration ou suspension d'une licence, d'un contrat ou d'une preuve doit bloquer le corridor jusqu'à nouvelle vérification.

## 4. Séparation des tâches et permissions

Permissions dédiées à créer/vérifier dans le système d'autorisations existant :

- `transfer.providers.view`
- `transfer.providers.manage`
- `transfer.providers.verify`
- `transfer.corridors.view`
- `transfer.corridors.manage`
- `transfer.corridors.approve`
- `transfer.audit.view`

La création/modification d'une fiche ne donne pas le droit de la vérifier ou de l'approuver : le créateur ne peut pas vérifier son propre prestataire ni approuver son propre corridor. Un second administrateur international autorisé est requis pour ces validations. Les opérations doivent respecter les périmètres pays/organisation existants. Aucun contournement du middleware d'authentification ni aucune permission globale implicite.

## 5. Audit et conservation

Chaque création, modification, vérification, approbation, suspension, expiration, rejet et réactivation doit produire un événement d'audit append-only avec acteur, horodatage, objet, action, statut avant/après, motif et références des preuves. Les pièces justificatives sont référencées de façon contrôlée ; ne jamais inscrire des secrets, données de carte, PIN, mots de passe ou dossiers KYC dans les journaux.

Les fiches liées à un contrat, une licence, un corridor ou un transfert historique ne sont pas supprimées physiquement. Utiliser suspension, clôture ou archivage. La durée de conservation est déterminée par la loi applicable et le contrat, pas par une valeur arbitraire unique.

## 6. Garde-fous d'activation

Un corridor reste bloqué tant que tous ces contrôles ne sont pas satisfaits :

1. statut officiel de chaque prestataire et agent vérifié auprès du régulateur compétent ;
2. rôle légal exact de chaque partie confirmé dans les deux pays ;
3. contrat en vigueur et responsabilités, plaintes, remboursements et protection des fonds documentés ;
4. avis juridique local sur le rôle de GLD et les obligations applicables ;
5. frais, taux, limites, délais et conditions confirmés et affichables avant initiation ;
6. sécurité technique, sandbox, webhooks signés, anti-rejeu, idempotence et rapprochement testés ;
7. support opérationnel, gestion des incidents et procédure d'arrêt validés ;
8. approbation formelle, datée et auditée de GLD.

La présence d'un prestataire dans une liste marketing, une ancienne liste réglementaire ou un annuaire tiers ne constitue pas une preuve actuelle de licence.

## 7. Ordre d'implémentation

1. Ajouter les tables dédiées de registre par migrations additives et réversibles ; ne pas modifier ni remplacer les tables comptables existantes.
2. Ajouter modèles, validations serveur, endpoints administratifs et journal d'audit.
3. Ajouter une interface dans le tableau de bord sous permissions dédiées.
4. Ajouter les rappels de revue/expiration et le blocage automatique des corridors non conformes.
5. Effectuer les tests de rôles, de périmètre pays, d'expiration, de séparation des tâches et de non-suppression.
6. Seulement ensuite, étudier une intégration sandbox avec un partenaire vérifié et contractuel.

## 8. Hors périmètre

Cette phase ne crée ni portefeuille, ni solde client, ni compte de paiement, ni séquestre, ni API de transfert réel, ni collecte de fonds. Elle ne crée pas de transaction comptable à partir d'une déclaration utilisateur ou d'une capture d'écran. Le registre n'autorise pas à lui seul l'exploitation d'un service réglementé.
