# GLD — Portefeuille des applications publiques
>
> Base de travail : branche `gld-consolidation`. Cette feuille de route complète le tableau de bord existant ; elle ne le remplace pas.

## Principes communs
- Les applications publiques ont leurs propres interfaces et URLs, distinctes de l'administration.
- Les contenus explicitement publics sont consultables sans compte ; les actions personnelles ou sensibles exigent une authentification.
- L'administration GLD conserve la gestion des contenus, des utilisateurs, des rôles et des publications.
- Les applications partagent uniquement les données nécessaires via des API authentifiées, autorisées et journalisées.
- Ne jamais stocker des identifiants bancaires, codes PIN Mobile Money ou données de carte dans GLD.
- Ne jamais présenter un transfert comme effectué avant confirmation vérifiable du prestataire de paiement.
- Aucun transfert réel, conservation de fonds ou service de paiement ne sera activé sans partenaire agréé, conformité KYC/AML, protection des données et validation juridique dans chaque pays concerné.

## Applications retenues

### 1. GLD INFO — RESTER INFORMÉ
Objectif : actualités et informations de la mission GLD.
- Actualités, annonces, missions par pays, témoignages, événements, photos et vidéos.
- Consultation publique sans compte.
- Abonnements et notifications facultatifs.
- Filtrage par pays, thème et date ; partage des publications.
- Workflow éditorial : brouillon, revue, publication, archivage.
- Administration des contenus depuis le tableau de bord GLD.
- **Gestion des événements publiés dans le dashboard** : modifier un événement ; le dépublier ou l'archiver pour le retirer immédiatement de GLD INFO tout en conservant son historique ; restaurer un événement archivé si nécessaire ; supprimer définitivement uniquement avec une confirmation explicite et une permission dédiée.
- Les actions de dépublication, d'archivage, de restauration et de suppression doivent être journalisées (auteur, date, événement, action) et protégées côté serveur. La suppression définitive ne doit jamais être déclenchée par une simple ouverture ou modification du formulaire.

### 2. GLD Transfer — transferts et contributions
Deux parcours séparés, avec comptabilité et contrôles distincts :
- Contributions : dons vers les comptes officiels GLD, reçus et historique.
- Transferts entre particuliers : uniquement via un prestataire de transfert agréé et disponible sur le corridor concerné.
- Afficher avant confirmation le taux, les frais, le montant reçu, le délai et le prestataire.
- Commencer par une phase informative/sandbox ; aucun mouvement d'argent réel avant validation des partenaires et autorisations.
- Ne pas créer de portefeuille GLD ni conserver des fonds sans cadre réglementaire.

### 3. Portail GLD
Point d'entrée public présentant les applications, leurs descriptions, leurs conditions d'accès et leurs liens officiels. L'accès administratif reste séparé.

### 4. Autres applications du portefeuille
GLD Connect, GLD Formation, GLD Mission, GLD Bible & Ressources, GLD Events, GLD Giving, GLD Media, GLD Reports et GLD Mobile. Leur réalisation sera progressive et réutilisera les modules GLD déjà disponibles.

## Ordre de réalisation proposé
1. Stabiliser le catalogue des applications dans le tableau de bord.
2. Construire GLD INFO comme première application publique, en réutilisant le contenu et le workflow éditorial existants.
3. Construire le Portail GLD et les pages publiques des applications.
4. Étudier GLD Transfer : cartographie pays/corridors, prestataires agréés, coûts, API, conformité et environnement sandbox.
5. Intégrer les paiements uniquement après vérification contractuelle, technique et réglementaire.
6. Développer progressivement les autres applications.

## Critères de validation avant publication
- Interfaces mobile et ordinateur utilisables.
- Contrôle des permissions côté serveur (pas seulement dans l'interface).
- Validation des entrées, protection CSRF, limitation de débit et journalisation.
- Tests des parcours public, membre et administrateur.
- Tests automatisés et vérification des erreurs HTTP.
- Aucun secret ni donnée financière sensible dans le navigateur, les journaux ou le dépôt Git.
- Déploiement contrôlé sur Railway sans réinitialiser la base de données ni le volume persistant.
