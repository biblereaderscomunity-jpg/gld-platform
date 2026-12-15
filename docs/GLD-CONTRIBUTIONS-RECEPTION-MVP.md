# GLD — Réception des dons et contributions (MVP)

Date : 15 décembre 2026  
Branche : `gld-consolidation`  
Statut : spécification fonctionnelle de référence pour la première livraison.

## 1. Périmètre confirmé

GLD veut **recevoir des dons et contributions** destinés à sa mission, à ses fonds et à ses projets.

Cette première version ne permet pas à GLD d'envoyer de l'argent à des personnes, d'effectuer des transferts P2P, de gérer des retraits, des paiements de bénéficiaires, des virements sortants ou des remboursements. Ces fonctions sont hors périmètre et ne doivent pas être ajoutées au parcours contributeur.

GLD n'étant pas encore enregistrée comme entité juridique dans un pays, aucun encaissement réel ni aucune promesse de disponibilité d'un moyen de paiement ne doit être activé. Le travail immédiat porte sur l'expérience utilisateur, la préparation technique et les essais fictifs.

## 2. Parcours public du contributeur

1. Depuis le portail GLD, ouvrir **Contribuer à GLD**.
2. Choisir la destination : fonds général, projet, mission ou campagne officiellement publiée et autorisée à recevoir des contributions.
3. Saisir le montant et sélectionner une devise parmi celles configurées.
4. Sélectionner le pays depuis lequel le paiement sera réellement effectué. Ce choix ne représente pas le pays de résidence ou la nationalité du contributeur.
5. Consulter uniquement les méthodes qui seront effectivement activées pour ce pays, cette devise et le compte marchand GLD : Mobile Money (Airtel Money, MTN, Orange Money, M-Pesa, etc.), carte bancaire ou virement bancaire.
6. Voir avant validation le bénéficiaire légal, la destination, le montant, la devise, les frais éventuels et les conditions.
7. Une fois les conditions juridiques et le compte marchand validés, poursuivre sur la page sécurisée du prestataire ou suivre ses instructions de paiement.
8. Afficher « En attente de confirmation » tant que GLD n'a pas reçu une preuve serveur ou bancaire vérifiable.
9. Après rapprochement comptable autorisé, afficher la confirmation et le reçu officiel.

Aucun formulaire GLD ne doit demander de PIN, OTP, mot de passe bancaire, numéro complet de carte ou document KYC. Ces données, lorsqu'elles sont nécessaires, restent dans le canal sécurisé du prestataire.

## 3. État de disponibilité actuel

- Interface et parcours : peuvent être préparés et testés.
- Prestataire : aucun partenaire marchand GLD confirmé.
- Entité bénéficiaire enregistrée : aucune à ce jour.
- Compte bancaire/compte marchand au nom de GLD : non confirmé.
- Paiements réels : **désactivés**.
- Mode de démonstration : données fictives uniquement, clairement marquées comme test.

Ne jamais afficher Airtel Money, une banque, une carte ou un autre opérateur comme moyen actuellement disponible avant confirmation écrite de son acceptation pour l'entité GLD et le pays concernés.

## 4. Règles de comptabilisation et de reçus

- Une intention, une promesse, un clic, une redirection ou une capture d'écran ne constitue pas une réception de fonds.
- Un paiement par prestataire n'est considéré comme reçu qu'après validation d'un événement serveur authentifié et vérification du règlement selon le contrat.
- Un virement bancaire est considéré comme reçu après rapprochement avec le relevé ou le flux bancaire officiel, pas sur déclaration du contributeur.
- L'écriture doit réutiliser le grand livre et les tables financières GLD existantes. Ne pas créer un second grand livre, un portefeuille, un solde utilisateur ou un mécanisme de conservation.
- Un reçu officiel ne peut être émis qu'après rapprochement et validation selon les permissions GLD.
- Toute correction comptable future doit être traçable et suivre les contrôles financiers existants ; aucune suppression destructive d'une contribution rapprochée.

## 5. Fonctions d'administration nécessaires

- Gérer les fonds, projets, missions et campagnes autorisés à recevoir des contributions.
- Voir les intentions et contributions en attente de confirmation.
- Enregistrer une référence de transaction externe minimale, sans secret de paiement.
- Rapprocher une réception bancaire ou une confirmation prestataire avec séparation des tâches.
- Consulter les contributions reçues par période, pays, devise et destination.
- Consulter l'historique d'audit et les reçus émis.
- Désactiver immédiatement une méthode ou un canal en cas d'incident.

L'accès reste soumis aux permissions financières GLD existantes. Ne pas modifier l'authentification ni élargir les permissions implicitement.

## 6. Architecture technique cible

- Un parcours public unique de contribution, adapté au mobile.
- Une intention de contribution distincte d'une écriture comptable.
- Un catalogue de méthodes configurables par pays, devise et statut d'approbation.
- Des adaptateurs de prestataires interchangeables ; aucun fournisseur n'est codé comme acquis.
- Un webhook serveur signé, horodaté, protégé contre le rejeu et idempotent, seulement lorsqu'un contrat et un environnement de test sont disponibles.
- Un rapprochement bancaire contrôlé pour les contributions par virement.
- Des journaux d'audit pour chaque changement de statut et opération d'administration.
- Aucun secret de prestataire dans GitHub, le navigateur ou les journaux ; secrets uniquement dans les variables sécurisées après approbation.

États minimaux de l'intention : `created`, `pending_confirmation`, `received_unreconciled`, `reconciled`, `failed`, `expired`. Les états et opérations sortants (payout, transfert P2P, retrait, remboursement) ne font pas partie de ce MVP.

## 7. Phases de livraison

### Phase A — expérience sans argent réel
- Ajouter/achever l'entrée « Contribuer à GLD » dans le portail.
- Construire les écrans destination, montant, pays de paiement, devise, méthodes et récapitulatif.
- Afficher clairement que les paiements réels ne sont pas encore ouverts.
- Permettre une démonstration avec données fictives, sans créer d'écriture comptable.

### Phase B — conformité et préparation du bénéficiaire
- Enregistrer légalement l'organisation dans un pays.
- Ouvrir un compte bancaire au nom exact de l'entité.
- Obtenir une acceptation écrite du prestataire marchand pour les encaissements.
- Confirmer pays, devises, méthodes, frais, délais de règlement, licences et obligations applicables.

### Phase C — bac à sable
- Intégrer un prestataire uniquement après sélection et contrat/accord de test.
- Tester confirmations, échecs, doublons, événements retardés, webhooks, rapprochement et reçus avec données fictives.
- Vérifier que les événements du navigateur ne peuvent jamais déclarer un paiement reçu.

### Phase D — lancement limité
- Activer uniquement les pays et méthodes expressément approuvés, après validation juridique, bancaire, sécurité et opérationnelle.
- Surveiller les écarts et conserver une procédure de suspension immédiate.

## 8. Critères d'acceptation du MVP

- Un visiteur peut parcourir le formulaire de contribution sur mobile et ordinateur.
- Les destinations affichées sont publiées et autorisées.
- Le pays de paiement est choisi explicitement ; aucune résidence n'est supposée.
- Les méthodes non approuvées ne sont ni affichées comme actives ni sélectionnables.
- Aucun paiement réel n'est possible tant que le bénéficiaire et le compte marchand ne sont pas validés.
- Les données de démonstration sont clairement fictives et ne touchent pas au grand livre.
- Aucun parcours sortant, P2P, retrait ou remboursement n'est exposé.
- L'authentification, les permissions et le grand livre existants restent intacts.

## 9. Décision de priorité

Le nom visible recommandé est **Contribuer à GLD**. Le terme « GLD Transfer » ne doit pas détourner le visiteur vers un parcours de transfert entre personnes. Pour cette première étape, l'objectif est exclusivement la réception des dons et contributions par GLD.
