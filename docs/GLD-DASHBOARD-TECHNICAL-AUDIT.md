# Audit technique initial — tableau de bord GLD

Date : 24 décembre 2026  
Branche de référence auditée : `gld-render-neon`  
Portée : overlays suivis dans le dépôt et modifications apportées par le Dockerfile. Les contrôleurs applicatifs embarqués dans l'archive source n'ont pas été audités intégralement dans cette passe; les conclusions qui exigent leur lecture sont explicitement marquées à vérifier.

## Résumé exécutif

Le désordre constaté est architectural, pas seulement esthétique. L'interface d'administration est assemblée par de nombreux scripts d'overlay successifs qui modifient le même fichier `resources/views/dashboard.blade.php`. Plusieurs générations de navigation, listes, formulaires et workflows coexistent. Le résultat est difficile à maintenir et ne garantit pas un parcours identique entre rubriques.

**Décision :** ne pas fusionner ni déployer la PR #38 comme solution finale. Elle ajoute des onglets de listes, mais ne crée ni registre central de validation, ni fiche commune, ni séparation systématique entre consultation et création. La PR #39 documente le modèle cible; cette note établit les écarts à corriger.

## Constats vérifiables dans les overlays

### 1. Trop de modifications successives du même écran
Les scripts `lazy_module_tabs.py`, `gld_section_harmonization.py`, `gld_lifecycle_management.py`, `gld_youth_dashboard_directory.py`, les correctifs médias et plusieurs modules spécialisés modifient le dashboard Blade. Le Dockerfile exécute une longue chaîne de ces transformations. Cela crée des dépendances d'ordre et des ancres fragiles : une modification d'un script peut casser l'ancre attendue par un autre.

**Correction :** remplacer progressivement les injections d'interface par un shell dashboard versionné et des composants partagés; conserver les overlays métier uniquement pour les fonctionnalités réellement spécialisées.

### 2. La création et la consultation ne sont pas séparées
La fonction de navigation paresseuse appelle `renderCreateForm(path,host)` avant `loadModuleList(...)`. La liste et le formulaire sont donc montés dans le même espace de module. Ce comportement favorise les écrans dominés par les formulaires et ne fournit pas un parcours clair Liste → Fiche → Édition.

**Correction :** ouvrir chaque rubrique sur sa liste; déclencher explicitement « Nouvelle fiche »; ouvrir une fiche dans une vue dédiée; entrer en édition depuis la fiche; revenir à la liste sans perdre les filtres.

### 3. Les archives ne sont pas uniformes
Des vues d'archives sont ajoutées pour Projets et Missions, tandis que News, Galerie et Ressources disposent de transitions propres. Les mécanismes ne sont pas homogènes et les endpoints ne suivent pas tous le même modèle. L'interface ne doit pas afficher une action de restauration avant d'avoir vérifié l'existence, la permission et le contrat de l'endpoint concerné.

**Correction :** construire un registre de capacités par module (lecture, détail, création, modification, soumission, approbation, rejet, publication, dépublication, archivage, restauration). N'afficher que les actions confirmées côté serveur.

### 4. Approbation et publication restent mélangées selon les modules
Les overlays exposent des actions différentes : actualités avec revue approuvée/rejetée et publication, ressources avec statut `pending_review`, événements avec publication directe depuis `draft`, galerie avec une action libellée « Publier (résultats à vérifier) ». Ces workflows ne sont pas interchangeables. La présence d'un bouton ne prouve pas qu'un workflow d'approbation complet est implémenté.

**Correction :** documenter le cycle réel de chaque modèle avant d'unifier l'expérience. Séparer systématiquement l'autorisation d'approbation de l'autorisation de publication lorsque le modèle métier le permet. Pour les événements ou autres modules à publication directe, respecter leur règle propre et afficher clairement cette différence.

### 5. Audit de sécurité incomplet sur les transitions
Le trait d'audit commun enregistre l'acteur, le type et l'identifiant du dossier, ainsi que des métadonnées. Cependant, les nouvelles routes de cycle de vie sont décrites dans l'overlay comme héritant des permissions du groupe de routes. Le code visible de l'overlay ne démontre pas à lui seul que chaque action vérifie une permission spécifique de publication/approbation ni que tous les contrôles de périmètre sont appliqués.

**Correction obligatoire avant activation :** inspecter les groupes middleware, policies, contrôles `assertRecord`, permissions métier et périmètres géographiques de chaque route. Les vérifications doivent être côté serveur, spécifiques à l'action et testées avec un compte autorisé et un compte non autorisé. Ne pas considérer un bouton masqué comme une mesure de sécurité.

### 6. Médias : contrôles annoncés, mais tests réels non établis
L'overlay médias indique des formats JPG/PNG/WebP, MP4/WebM et PDF, une limite de 15 Mo, des aperçus authentifiés et un stockage privé jusqu'à revue. Le code de l'overlay seul ne prouve pas qu'un vrai téléversement authentifié fonctionne sur l'environnement déployé.

**Correction :** test réel d'image, vidéo et PDF, refus des formats non autorisés, taille dépassée, accès anonyme au fichier privé, aperçu authentifié, suppression/remplacement contrôlé et consentement. Aucun dossier de jeunesse ne doit être publiable sans contrôles de sauvegarde complets.

## Matrice initiale des capacités

| Rubrique | Liste/lecture | Édition | Revue/approbation | Publication | Archives |
|---|---|---|---|---|---|
| Projets | Endpoint de liste exposé dans le dashboard; détail à vérifier | Formulaire partagé présent; contrat d'édition à vérifier | Non démontrée dans l'overlay de cycle de vie | Non démontrée | Endpoint archive/restauration ajouté par overlay; contrat à tester |
| Missions | Liste et route d'archives exposées | Formulaire partagé; contrat à vérifier | Non démontrée dans cet overlay | Non démontrée | Archive/restauration ajoutées; vérifier soft delete, périmètre et états |
| Galerie / réalisations | Liste dédiée exposée | Formulaire/médias spécialisés | Statut soumis présent; action visible peut publier directement | Endpoint de publication présent; garde-fous de résultats à vérifier | Archive/restauration prévues |
| Activités de jeunesse | Répertoire admin exposé | Formulaire et médias spécialisés | Garde-fous de consentement/sécurité présents dans le parcours; tests requis | Ne pas publier tant que les exigences de sauvegarde ne sont pas satisfaites | À inventorier |
| Ressources | Liste admin exposée | Édition et médias présents | `pending_review` / revue présents | Publication et dépublication ajoutées | Restauration ajoutée; archive source à confirmer |
| Actualités | Liste admin exposée | Contrat à vérifier | Approbation/rejet présents dans l'overlay | Publication/dépublication présentes | Archive/restauration présentes |
| Événements | Liste admin exposée | Contrat à vérifier | Pas de file d'approbation distincte démontrée | Publication depuis brouillon; dépublication ajoutée | Annulation distincte; archivage à vérifier |
| Témoignages | Liste/répertoire à confirmer dans l'API admin | Formulaire/médias spécialisés | Consentement et revue à tester | Publication à confirmer | À inventorier |
| Formations | Module public spécialisé et gestion admin à inventorier | À inventorier | À inventorier | À inventorier | À inventorier |

Cette matrice est un audit de présence dans les overlays, pas une certification des contrôleurs de l'application.

## Problèmes à résoudre avant le nouveau shell

1. Extraire l'inventaire complet des routes Laravel, contrôleurs, policies, permissions et modèles à partir du code source réellement utilisé pour le build.
2. Vérifier chaque endpoint de liste : pagination, tri, recherche, filtres, format JSON, états vides et périmètre de données.
3. Vérifier chaque endpoint d'édition et de transition : méthode HTTP, validation, autorisation, audit et réponse.
4. Définir un contrat d'interface commun sans inventer des routes qui n'existent pas.
5. Construire les composants partagés et migrer une rubrique pilote (Projets) avant généralisation.
6. Tester la rubrique pilote sur un environnement de prévisualisation avec données non destructives et comptes de rôles distincts.
7. Étendre ensuite aux autres rubriques en préservant leurs règles métier.

## Séquence d'implémentation

- **Lot 1 — Audit API complet** : routes, contrôleurs, permissions, schémas de réponse et workflow par module. Aucun changement de données.
- **Lot 2 — Shell commun** : navigation, listes, filtres, états de chargement/erreur/vide, fiche, éditeur et historique.
- **Lot 3 — Pilote Projets** : liste par défaut, détail, édition, brouillon et archivage/restauration uniquement si l'API confirme ces capacités.
- **Lot 4 — File de validation** : actualités, ressources, galerie, témoignages, jeunesse et autres modules selon leurs transitions réelles.
- **Lot 5 — Généralisation et tests** : missions, formations, événements et modules restants.
- **Lot 6 — Déploiement** : après revue du code, tests et autorisation expresse.

## Protection de production

Aucune migration, suppression, réinitialisation, modification massive, publication automatique, changement de permissions ou déploiement n'est autorisé par cet audit. Les données de production, comptes, médias, statuts et historiques doivent rester intacts.
