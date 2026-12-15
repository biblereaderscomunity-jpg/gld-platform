# GLD Contributions — architecture de l'application de dons et contributions

Date : 15 décembre 2026  
Branche cible : `gld-consolidation`  
Décision produit : priorité aux contributions destinées à GLD, pas aux transferts P2P.

## 1. Objectif produit

Permettre à toute personne, depuis le portail GLD, de soutenir simplement la mission, un fonds ou un projet officiellement publié. Le parcours doit être court : choisir la destination, saisir un montant, sélectionner un moyen de paiement disponible dans le pays choisi, payer sur un canal sécurisé, puis recevoir une confirmation vérifiable.

La nationalité du responsable de GLD et ses pays de déplacement ne déterminent pas les moyens de paiement proposés au donateur. L'application doit demander le **pays depuis lequel le donateur effectue le paiement** ou le déduire de façon non contraignante, puis afficher uniquement les méthodes effectivement activées pour ce pays, cette devise et le compte marchand GLD.

## 2. Parcours donateur souhaité

1. Ouvrir « Contribuer à GLD » depuis le portail et les pages de mission.
2. Choisir une destination autorisée : fonds général, projet, mission ou campagne active.
3. Saisir le montant et choisir la devise parmi celles réellement acceptées.
4. Choisir le pays de paiement (pays de l'émetteur du moyen de paiement, pas une résidence supposée).
5. Voir les moyens réellement disponibles : Mobile Money (opérateur local tel qu'Airtel, MTN, Orange, M-Pesa, etc.), carte bancaire, virement bancaire ou paiement bancaire local, selon le marché.
6. Voir clairement le nom légal du bénéficiaire, le montant, les frais éventuels, la devise de règlement et les conditions avant de confirmer.
7. Être redirigé vers la page sécurisée du prestataire ou recevoir une demande de paiement opérateur (push/USSD) contrôlée par le prestataire. GLD ne collecte jamais de PIN.
8. Revenir sur GLD avec un état « en attente de confirmation » jusqu'à réception d'une confirmation serveur authentifiée.
9. Après confirmation et rapprochement, voir le reçu officiel et l'historique de la contribution.

Le donateur peut, lorsque les obligations légales le permettent, choisir un don anonyme vis-à-vis du public. Les informations minimales exigées par le prestataire, la loi, la prévention de fraude et l'émission d'un reçu restent collectées par le canal approprié.

## 3. Moyens de paiement à prévoir

### A. Mobile Money
- Afficher les opérateurs par pays seulement après validation du prestataire et du compte marchand.
- Airtel Money est un opérateur à évaluer dans les marchés où il est pris en charge par l'API/agrégateur retenu.
- Le parcours doit utiliser une page hébergée ou une demande de paiement du prestataire.
- GLD ne doit jamais recevoir ni enregistrer PIN, OTP, code USSD secret ou identifiants de portefeuille.

### B. Carte bancaire
- Visa/Mastercard et autres réseaux uniquement si le prestataire et l'acquéreur ont approuvé le compte marchand GLD.
- Saisie des données de carte exclusivement dans l'interface sécurisée PCI du prestataire, jamais dans les formulaires ou bases GLD.

### C. Virement bancaire
- Coordonnées bancaires officielles GLD affichées uniquement après validation de la banque, du titulaire exact du compte, du pays et de la devise.
- Une référence de paiement unique est générée pour faciliter le rapprochement.
- Un virement n'est pas considéré comme reçu à partir d'une capture d'écran ou d'une déclaration du donateur : confirmation par relevé/flux bancaire ou rapprochement par un agent autorisé.
- Évaluer à terme les virements instantanés/open banking là où un prestataire réglementé les propose.

### D. Autres méthodes locales
- Ajouter les moyens locaux pertinents (USSD, QR, wallet local, prélèvement) uniquement après vérification de la disponibilité, du coût, du remboursement et du règlement sur le compte GLD.

## 4. Architecture recommandée

- Interface GLD unique de contribution, utilisable sur mobile et ordinateur.
- Service interne `ContributionCheckout` pour créer une intention de paiement non comptabilisée.
- Catalogue de méthodes de paiement configurées par pays, devise, destination GLD et prestataire.
- Adaptateurs de prestataires indépendants : un prestataire peut être remplacé sans réécrire le parcours donateur.
- Checkout hébergé/tokenisé du prestataire pour toutes les données de paiement sensibles.
- Endpoint webhook serveur avec vérification de signature, horodatage, anti-rejeu et idempotence.
- États de paiement séparés : `created`, `pending_provider`, `succeeded_unreconciled`, `reconciled`, `failed`, `expired`, `refund_pending`, `refunded`, `disputed`.
- Rapprochement et création/confirmation d'écriture dans les tables financières GLD existantes uniquement après preuve du règlement au compte officiel GLD.
- Reçu généré après rapprochement et non sur simple retour du navigateur.
- Tableau de bord admin : paiements en attente, échecs, écarts de rapprochement, remboursements, commissions, devises et rapports par fonds/projet.
- Journal d'audit pour chaque changement d'état et action manuelle, avec séparation des tâches pour les remboursements et rapprochements sensibles.

## 5. Réutilisation de la comptabilité GLD existante

Le projet dispose déjà des structures `financial_funds`, `financial_donations`, `financial_receipts`, `financial_approvals`, `financial_transactions` et `project_contributions`.

Avant de développer des tables supplémentaires, auditer précisément leurs colonnes, clés, relations et contrôleurs. Ne pas créer un second grand livre, une table de soldes clients, un wallet, un escrow ou une conservation GLD des fonds.

Une intention de contribution n'est pas une donation comptabilisée. Le statut « payé » doit provenir d'une confirmation serveur authentifiée du prestataire ou d'un rapprochement bancaire documenté. La comptabilisation suit les règles GLD existantes, avec validation indépendante lorsque requise.

## 6. Première diligence prestataire — Flutterwave

Documentation publique consultée le 15 décembre 2026 :
- Méthodes de paiement par pays/devise : https://developer.flutterwave.com/docs/collections-inflow/payment-methods
- Couverture par pays et service : https://developer.flutterwave.com/docs/coverage
- Paiement Mobile Money et réseaux par pays : https://flutterwave.com/mw/support/payment-methods/pay-with-mobile-money
- Virements bancaires (fonction payout, à ne pas confondre avec encaissement) : https://developer.flutterwave.com/docs/payout-outflow/bank-account-transfer

La documentation consultée décrit notamment cartes, transferts bancaires et méthodes Mobile Money par pays. Elle mentionne MWK et une option Mobile Money Malawi dans la matrice de méthodes, mais la liste des opérateurs doit être confirmée directement pour les encaissements marchands et le compte GLD. La documentation d'un produit de payout ne prouve pas la capacité à encaisser un don. Les capacités RDC et les moyens Airtel souhaités doivent être confirmés explicitement avec le prestataire.

**Statut : candidat à diligence, non partenaire GLD validé.** Aucun compte marchand, contrat, tarif, délai de règlement, couverture d'entité ou autorisation de collecte au nom de GLD n'est confirmé dans ce document.

## 7. Diligence obligatoire avant tout paiement réel

1. Déterminer l'entité juridique GLD bénéficiaire et le pays où elle est légalement enregistrée, ainsi que les documents institutionnels et bancaires disponibles. Ne pas déduire cette information de la nationalité ou du pays de déplacement d'un dirigeant.
2. Demander au prestataire une confirmation écrite qu'il accepte cette entité comme organisation/association/ONG et qu'il peut lui régler les contributions.
3. Obtenir la liste exacte des pays de donateurs, devises, méthodes de collecte (pas seulement payout), réseaux Mobile Money et cartes pris en charge.
4. Vérifier les licences/autorisation du prestataire et de ses partenaires dans chaque juridiction pertinente, ainsi que les règles applicables aux dons, associations, collecte transfrontalière, change, AML/CFT, sanctions et données personnelles.
5. Confirmer frais, taxes, réserves, délais de règlement, devise de règlement, minimums, chargebacks, remboursements et traitement des dons contestés.
6. Vérifier le compte bancaire bénéficiaire au nom exact de l'entité GLD, les contrôles de double approbation et le rapprochement.
7. Signer le contrat, obtenir accès sandbox, tester webhooks, idempotence, erreurs, doublons, annulations et remboursements.
8. Réaliser un audit sécurité/confidentialité et obtenir une approbation écrite de lancement limitée à des pays/méthodes précis.

## 8. Phases de livraison

- **Phase 1 — UX sans encaissement :** concevoir et intégrer le parcours de contribution, le choix du fonds/projet, le pays, la devise et l'affichage conditionnel des méthodes. État clairement « paiements bientôt disponibles » tant que les canaux ne sont pas validés.
- **Phase 2 — mode test :** connecter un prestataire en sandbox avec comptes et données de test uniquement.
- **Phase 3 — pilote restreint :** un compte bénéficiaire vérifié, un pays et une méthode validés, montant plafonné et rapprochement manuel/automatisé contrôlé.
- **Phase 4 — extension :** ouvrir progressivement les autres pays et méthodes après validation propre à chaque marché.

## 9. Décisions non négociables

- Le donateur ne doit pas avoir à comprendre les transferts P2P pour faire un don à GLD.
- Le parcours de contribution doit être le chemin principal et le plus court.
- Aucun paiement réel tant que l'entité bénéficiaire, le compte de règlement, le contrat, les licences et le rapprochement ne sont pas confirmés.
- Aucun PIN/OTP, mot de passe bancaire, numéro complet de carte ou document KYC stocké par GLD.
- Aucun faux reçu et aucun statut « payé » fondé sur une capture d'écran.
- Ne pas modifier l'authentification, les tables existantes du grand livre ou les secrets Railway pendant la phase de conception.
- Les transferts P2P restent un module secondaire distinct, qui peut être différé sans bloquer les contributions GLD.
