# GLD — Suivi administratif des contributions reçues

Date : 15 décembre 2026
Branche de référence : `gld-consolidation`
Statut : spécification d'implémentation, sans activation de paiements réels.

## Objectif

Donner aux responsables financiers autorisés une vue fiable des contributions reçues, en attente de vérification et rapprochées. Cette fonction ne doit jamais transformer une intention en recette comptable.

## Périmètre immédiat

- Consultation des contributions et dons existants via les modèles et API financiers GLD déjà présents.
- Filtres par période, destination, pays, devise et état de rapprochement, uniquement lorsque les champs existent dans le schéma.
- Affichage de la référence externe minimale et du statut de vérification, sans données sensibles de paiement.
- Vue des reçus existants et de leur statut.
- Historique d'audit des changements.
- Export de consultation seulement, après validation des permissions et des champs autorisés.

## Règles impératives

1. Réutiliser le grand livre, les modèles `FinancialDonation`, `FinancialReceipt` et les transactions financières GLD existantes. Ne créer ni deuxième grand livre, ni portefeuille, ni solde contributeur.
2. Une intention, une promesse, une capture d'écran ou un clic ne constitue jamais une réception.
3. Aucun reçu officiel avant vérification indépendante du règlement et rapprochement comptable.
4. Les opérations de rapprochement doivent appliquer les permissions financières GLD existantes, notamment `can:manage-finance` et, lorsqu'une approbation est requise, `can:approve-finance`.
5. Séparation des tâches : l'auteur d'une opération ne peut pas approuver sa propre opération lorsque les règles financières existantes l'interdisent.
6. Aucune suppression destructive. Les corrections doivent être traçables et utiliser les mécanismes de reversal/correction déjà existants.
7. Ne jamais collecter ou stocker PIN, OTP, mot de passe bancaire, numéro complet de carte ou documents KYC dans GLD.
8. Les méthodes de paiement restent désactivées tant que GLD ne dispose pas d'une entité bénéficiaire enregistrée et d'un compte marchand approuvé.
9. Les paiements sortants, transferts P2P, retraits, remboursements et paiements de bénéficiaires sont hors périmètre.

## États à afficher sans les confondre

- Intention créée : demande non financière, aucune recette.
- En attente de confirmation : aucune recette comptabilisée.
- Réception à rapprocher : preuve prestataire/bancaire vérifiée, mais rapprochement comptable non terminé.
- Rapprochée : fonds confirmés et écriture financière liée au grand livre existant.
- Échec / expirée : aucune recette.
- Reçu émis : seulement après rapprochement et autorisation.

Ces états sont une projection fonctionnelle. Ils ne doivent pas être ajoutés comme valeurs de colonnes ou statuts en base avant inspection du schéma réel.

## Écrans administratifs prévus

### 1. Tableau de suivi
- Totaux rapprochés par devise, jamais d'addition de devises différentes.
- Compteurs distincts : intentions, à confirmer, à rapprocher, rapprochées.
- Filtres par période, destination, pays et devise.
- Les totaux proviennent exclusivement des écritures confirmées du grand livre existant.

### 2. Fiche d'une contribution
- Identifiant GLD existant.
- Destination, montant et devise.
- Pays depuis lequel le paiement a été initié, si ce champ existe.
- Référence externe minimale.
- État et dates de vérification/rapprochement.
- Reçu lié, le cas échéant.
- Journal d'audit.

### 3. Rapprochement
- Action disponible uniquement si une preuve vérifiable existe.
- Confirmation serveur authentifiée du prestataire ou rapprochement sur relevé bancaire officiel.
- Contrôle des doublons et de l'idempotence.
- Application des règles d'approbation à deux personnes existantes.
- Écriture dans le grand livre GLD existant, jamais dans un nouveau registre parallèle.

## Préconditions techniques avant codage

Le dépôt publie le code applicatif principal dans l'archive consolidée `GLD-STEP54-LOT1-FUSION-RAILWAY-CORRIGE-FINAL.zip`, puis applique les overlays Python au moment du build. Les fichiers applicatifs Laravel ne sont donc pas tous présents comme fichiers indépendants à la racine du dépôt.

Avant de créer l'écran ou une route, l'archive doit être inspectée pour confirmer :
- les colonnes réelles de `financial_donations`, `financial_receipts` et `financial_transactions`;
- les relations Eloquent et les statuts existants;
- les routes et contrôleurs financiers existants;
- la manière dont le tableau de bord appelle ses API et protège les actions;
- les capacités de permission déjà disponibles.

Ne pas inférer un schéma à partir du seul nom des modèles. Ne pas lancer de migration ni modifier l'authentification pour construire cet écran.

## Critères d'acceptation

- Les données présentées correspondent aux enregistrements et écritures GLD existants.
- Les intentions ne gonflent jamais les totaux de recettes.
- Les totaux sont ventilés par devise.
- Les reçus ne sont disponibles qu'après rapprochement autorisé.
- Les actions respectent les permissions financières existantes et la séparation des tâches.
- Aucune donnée sensible de paiement n'est stockée.
- Aucun paiement réel n'est possible dans l'état juridique et marchand actuel.
- Le tableau de bord, les accès, le schéma PostgreSQL et les autres modules restent inchangés.
