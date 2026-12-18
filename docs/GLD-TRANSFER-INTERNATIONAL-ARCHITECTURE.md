# GLD Transfer — Architecture internationale multi-pays

Date : 18 décembre 2026  
Branche de préparation : `gld-transfer-international-preparation`  
Branche de production préservée : `gld-consolidation`  
Référence de départ : `9bcfd6ce3274e557725bcdc56681ced558ffea11`

## 1. Décision produit

GLD Transfer est conçu comme une plateforme internationale multi-pays, multi-devises et multi-prestataires. Elle ne sera pas limitée à un seul corridor. Un corridor est une combinaison explicite de pays d'envoi, pays de réception, devises, moyens de paiement et prestataires réellement autorisés.

L'architecture doit permettre d'ajouter un pays ou un prestataire sans réécrire l'application. Aucun pays, prestataire, frais, taux de change, délai ou plafond n'est présumé disponible : chaque donnée doit être confirmée pour le corridor concerné.

**Règle juridique fondamentale :** GLD ne doit pas recevoir, conserver, transférer ou contrôler les fonds des utilisateurs en son propre nom tant que son statut juridique, ses autorisations et ses contrats ne le permettent pas. Le modèle initial privilégie l'orientation et l'orchestration technique avec un prestataire autorisé, lequel exécute le transfert et réalise les contrôles réglementaires requis. Une validation juridique indépendante est obligatoire dans chaque juridiction.

## 2. Deux parcours clairement séparés

### 2.1 GLD Giving — contributions à l'organisation

- Le bénéficiaire est une entité GLD légalement enregistrée et titulaire du compte marchand approuvé.
- Le contributeur choisit une destination GLD publiée, le pays de paiement, la devise et un moyen réellement disponible.
- Le prestataire autorisé encaisse le paiement.
- GLD ne comptabilise une contribution qu'après preuve de règlement vérifiable et rapprochement selon les règles financières existantes.
- Aucun reçu fiscal ou promesse de déductibilité ne doit être affiché sans confirmation juridique locale.

### 2.2 GLD Transfer — transferts entre personnes

- L'expéditeur choisit pays d'envoi, pays de réception, montant, devises et moyen de paiement.
- Le système recherche uniquement les corridors actifs et vérifiés.
- Le prestataire fournit un devis réel et horodaté : frais, taux, taxes éventuelles, montant total débité, montant estimé à recevoir, durée de validité et délai indicatif.
- Avant de quitter GLD, l'utilisateur voit l'identité du prestataire contractant et ses conditions.
- Le prestataire exécute le transfert, collecte les informations KYC nécessaires et gère les obligations AML/CFT, sanctions, plaintes et remboursements conformément à son rôle et au droit applicable.
- GLD affiche le statut uniquement à partir d'une réponse API/webhook authentifiée ou d'une donnée vérifiée auprès du prestataire.
- GLD n'émet pas de preuve de paiement en se fondant sur un clic, une capture d'écran ou une déclaration utilisateur.

Les deux parcours ont des menus, permissions, données et écritures comptables distincts. Aucun transfert P2P ne doit être comptabilisé comme don GLD.

## 3. Modèle multi-pays et registre des corridors

Chaque corridor doit avoir un identifiant stable et les champs suivants :

- Pays d'envoi et pays de réception, identifiés par code ISO 3166-1 alpha-2.
- Devises d'envoi et de réception, identifiées par code ISO 4217.
- Direction autorisée : envoi, réception ou bidirectionnelle.
- Prestataire contractant, entité juridique responsable et éventuels agents dans chaque pays.
- Moyens de paiement et de réception confirmés par le prestataire.
- Montants minimum/maximum, limites journalières/mensuelles et règles applicables, avec source officielle/contractuelle et date de vérification.
- Frais, taux de change, taxes, montant net reçu et durée de validité du devis.
- Délais indicatifs et conditions de traitement, annulation, rejet et remboursement.
- Références des licences/autorisations et vérifications réglementaires dans chaque juridiction.
- Référence du contrat, avis juridique, date d'entrée en vigueur et date d'expiration.
- Statut, responsable GLD, deuxième approbateur, date de dernière revue et prochaine revue.

Statuts contrôlés :
`draft`, `pending_review`, `blocked`, `approved_for_sandbox`, `sandbox_testing`, `approved_for_pilot`, `active`, `suspended`, `expired`, `closed`.

Le statut par défaut est `blocked`. Le statut `active` exige une approbation humaine documentée à deux personnes, toutes les pièces valides et les tests requis réussis. L'expiration d'une licence, d'un contrat ou d'une vérification suspend automatiquement le corridor. Un corridor actif ne peut pas être activé simplement parce qu'un pays ou un fournisseur figure dans un catalogue.

## 4. Architecture fonctionnelle cible

1. **Country & Currency Directory** — pays, devises, langues, fuseaux horaires et exigences locales, sans présumer de disponibilité.
2. **Provider Registry** — prestataires, entités contractantes, licences, agents, contrats, contacts d'incident et dates de revue.
3. **Corridor Registry** — pays, direction, devises, méthodes, limites, statut et validations.
4. **Quote Service** — devis obtenus en temps réel auprès du prestataire ; aucune conversion ou tarification inventée par GLD.
5. **Provider Adapter Layer** — adaptateurs indépendants par prestataire, avec contrats d'interface versionnés.
6. **Transfer Orchestration** — création d'une demande chez le prestataire, référence externe, état et suivi ; pas de détention de fonds par GLD.
7. **Webhook Gateway** — signatures vérifiées, horodatage, anti-rejeu, idempotence, liste d'événements autorisés et journalisation sans données sensibles.
8. **Reconciliation & Reporting** — rapprochement des statuts et frais selon le contrat ; rapports ventilés par devise et corridor.
9. **Risk & Compliance Controls** — contrôles confiés au prestataire responsable, obligations GLD confirmées par avis juridique, suspension d'urgence et traçabilité.
10. **Support & Disputes** — accès au support compétent, référence de réclamation, escalade et délais contractuels.
11. **Audit Trail** — événements non destructifs, acteur, horodatage, motif, état précédent/suivant et référence externe minimale.

Aucun secret API, clé privée, token, donnée complète de carte, PIN, OTP ou mot de passe ne doit se trouver dans Git, le navigateur, les logs ou les fiches de registre. Les secrets techniques seront stockés dans le gestionnaire de variables sécurisé uniquement après sélection et contrat du prestataire.

## 5. Expérience utilisateur

### Étape 1 — Sélection du trajet
L'utilisateur choisit le pays d'envoi et le pays de réception. Le pays de résidence, la nationalité et le pays d'envoi ne doivent jamais être confondus.

### Étape 2 — Montant et devises
L'utilisateur saisit le montant et choisit la devise d'envoi. La devise de réception est affichée selon les options réellement supportées.

### Étape 3 — Disponibilité
GLD affiche uniquement les méthodes actives pour cette combinaison pays/devise et pour le prestataire associé. Si aucun corridor actif n'existe, expliquer que le service n'est pas encore disponible sur ce trajet et proposer de signaler son intérêt sans collecter de données financières sensibles.

### Étape 4 — Devis transparent
Afficher le montant envoyé, frais, taxes, taux, marge éventuelle si applicable, montant total débité, montant estimé reçu, prestataire, validité du devis, délai indicatif et conditions.

### Étape 5 — Confirmation et redirection
Après acceptation, créer une référence GLD non financière et rediriger vers l'expérience sécurisée du prestataire. Ne jamais collecter le PIN, OTP, mot de passe bancaire ou numéro complet de carte sur une page GLD.

### Étape 6 — Suivi
Afficher les états distincts : `quote_created`, `awaiting_provider`, `processing`, `paid_out`, `failed`, `cancelled`, `refunded`, `under_review`. Les états sont mappés depuis le prestataire et ne sont pas modifiables par le navigateur. Les états `paid_out` et `refunded` exigent une preuve serveur fiable du prestataire.

### Étape 7 — Assistance
Afficher la référence, le prestataire responsable, la procédure de réclamation et les coordonnées du support contractuellement désigné.

## 6. Sécurité, conformité et gouvernance

- Vérifier la licence actuelle auprès du registre officiel du régulateur dans chaque pays et pour le rôle exact du prestataire/agent.
- Obtenir un avis juridique local sur le rôle de GLD, l'intermédiation, la publicité, les données personnelles, les paiements, les transferts transfrontaliers, les sanctions et les obligations de déclaration.
- Signer des contrats définissant fonds, responsabilités, règlement, erreurs, annulation, remboursements, plaintes, SLA, incidents et protection des données.
- Exiger l'authentification forte et les contrôles d'identité par le prestataire légalement responsable.
- Ne pas dupliquer les dossiers KYC/AML chez GLD sans nécessité et base juridique documentées.
- Appliquer le moindre privilège, le périmètre pays/organisation, l'approbation à deux personnes et la séparation des tâches.
- Prévoir arrêt d'urgence par corridor et par prestataire.
- Journaliser les actions administratives sans conserver de données de paiement ou d'identité excessives.
- Réaliser revue de sécurité, tests de pénétration adaptés, tests de reprise et procédure d'incident avant le pilote.

Les obligations exactes dépendent du pays, du rôle contractuel de GLD et du prestataire. Cette spécification n'est pas une autorisation d'exploiter un service réglementé ni un avis juridique.

## 7. Tableau de bord d'administration

Rubriques à préparer :
- Vue d'ensemble internationale : corridors actifs, bloqués, en revue et suspendus.
- Pays et devises : référentiel et état de couverture.
- Prestataires : dossier légal, licences, contrats, statut et dates d'expiration.
- Corridors : configuration, devises, méthodes, limites, tarifs confirmés et validations.
- Tests : sandbox, cas de test, incidents et résultats.
- Opérations : références externes, statuts vérifiés et recherche.
- Réclamations : demandes, délais, escalades et clôtures.
- Rapports : volumes et frais par devise, pays, corridor et prestataire ; ne jamais additionner des montants de devises différentes.
- Audit et sécurité : journal append-only, changements de permissions et suspensions.

Permissions proposées à valider contre le système GLD existant :
- `transfer.providers.view`
- `transfer.providers.manage`
- `transfer.providers.verify`
- `transfer.corridors.view`
- `transfer.corridors.manage`
- `transfer.corridors.approve`
- `transfer.operations.view`
- `transfer.disputes.manage`
- `transfer.audit.view`

Ne pas créer de permissions redondantes si le dépôt contient déjà des équivalents. Ne pas attribuer ces droits automatiquement à tous les administrateurs. Le créateur d'un prestataire/corridor ne peut pas approuver sa propre fiche.

## 8. Stratégie d'ouverture internationale

Ne pas ouvrir tous les pays simultanément. Construire un catalogue global, puis sélectionner les premiers corridors pilotes sur critères objectifs :
- partenaire autorisé et vérifié dans les deux juridictions ;
- contrat et avis juridique disponibles ;
- capacité à recevoir et payer dans les devises/méthodes souhaitées ;
- tarification et délais transparents ;
- qualité du support, traitement des plaintes et remboursements ;
- sandbox, webhooks fiables, rapprochement et disponibilité opérationnelle ;
- risques, coûts et capacité de supervision acceptables.

Les premiers pays seront décidés après diligence et confirmation des partenaires, pas par hypothèse géographique. Un pays sans partenaire vérifié reste visible comme « à l'étude » mais non sélectionnable pour une transaction.

## 9. Phases et critères de sortie

### Phase 0 — Préparation (maintenant)
- Confirmer la séparation Giving / Transfer.
- Valider le registre pays, prestataires et corridors.
- Inspecter le schéma réel, les routes et permissions de l'application consolidée.
- Faire un inventaire des prestataires candidats sans annoncer de disponibilité.
- Préparer les critères de sélection et le dossier de diligence.

**Sortie :** architecture approuvée, aucun paiement réel activé.

### Phase 1 — Interface et registre sans argent réel
- Écrans d'administration et pages publiques d'information.
- Données de démonstration clairement marquées.
- Routes directes, permissions et audit.
- Aucun endpoint d'envoi de fonds réel.

**Sortie :** tests d'accès, navigation, validation, audit et suspension réussis.

### Phase 2 — Sandbox d'un premier prestataire vérifié
- Contrat/accord de test et documentation API.
- Adaptateur sandbox, devis, redirection, webhooks, idempotence et rapprochement simulé.
- Tests de réussite, échec, retard, doublon, rejeu, annulation, remboursement et interruption.

**Sortie :** résultats reproductibles et validation sécurité/juridique/opérationnelle.

### Phase 3 — Pilote limité
- Un ou quelques corridors explicitement approuvés.
- Limites et supervision renforcées, support prêt et mécanisme d'arrêt testé.
- Activation seulement après toutes les autorisations et contrats.

**Sortie :** revue indépendante et approbation formelle du lancement.

### Phase 4 — Extension
- Ajout de pays et prestataires via le registre, les adaptateurs et les validations.
- Aucun changement global qui active automatiquement de nouveaux corridors.

## 10. Garde-fous techniques pour le dépôt GLD

- Travailler sur une branche de préparation distincte de `gld-consolidation` tant que le périmètre n'est pas validé.
- Ne pas modifier ni supprimer le ZIP consolidé original.
- Ne pas réinitialiser, supprimer ou remplacer PostgreSQL.
- Ne pas modifier l'authentification ou les permissions existantes sans audit préalable.
- Toute migration éventuelle doit être additive, réversible et testée sur une copie/non-production avant validation.
- Réutiliser les modèles financiers GLD existants uniquement pour les contributions effectivement reçues et rapprochées ; les transferts P2P ne doivent pas devenir des dons GLD.
- Ne pas déclencher de déploiement de production depuis cette branche de préparation.
- Les tests et la revue de code ne remplacent pas les essais utilisateurs ni l'approbation juridique.

## 11. Décisions encore nécessaires avant intégration réelle

1. Entité juridique GLD qui contractera avec les prestataires et juridictions où elle est enregistrée.
2. Modèle exact : simple redirection vers un prestataire ou orchestration intégrée, selon les autorisations et contrats.
3. Prestataires candidats et preuves de licence vérifiables.
4. Pays et devises du premier pilote, choisis après diligence.
5. Responsable GLD des opérations, conformité, support et approbations.
6. Politique de confidentialité, conservation, plaintes, remboursements et gestion des incidents.
7. Confirmation des méthodes entrantes/sortantes et des limites contractuelles par corridor.

**Décision de sécurité :** tant que ces décisions ne sont pas documentées, GLD Transfer reste en mode préparation/sandbox ; aucune transaction réelle ne peut être initiée ou déclarée réussie.
