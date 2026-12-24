# Architecture cible du tableau de bord GLD

## Décision d'architecture

Le tableau de bord doit être une application d'administration cohérente, et non une collection de formulaires ou de correctifs ajoutés module par module. Cette architecture est additive : elle conserve les routes, les modèles, les données, les identifiants et les règles d'accès existants tant qu'un audit ne démontre pas qu'un changement est indispensable.

## 1. Navigation principale

La navigation est organisée en cinq espaces stables :

1. **Vue d'ensemble** — indicateurs, éléments nécessitant une action, activité récente et alertes de sécurité.
2. **Contenus** — Projets, Missions, Activités de jeunesse, Réalisations / Galerie, Ressources, Formations, Actualités, Événements et Témoignages.
3. **Validation** — file transversale des éléments soumis, avec filtres par type, pays, date et état.
4. **Médiathèque** — fichiers et médias associés, droits d'utilisation, consentements et rattachement aux fiches.
5. **Administration** — utilisateurs, rôles, permissions, périmètres géographiques, paramètres et journal d'audit.

Les rubriques de contenu utilisent toutes le même gabarit. Les modules spécialisés (Organisation, Utilisateurs, Contacts, Finances, Applications, Rapports) restent accessibles dans leur espace métier et ne sont pas forcés dans le gabarit éditorial.

## 2. Gabarit commun des rubriques

Chaque rubrique de contenu expose les mêmes zones, dans le même ordre :

- **Liste** : recherche, filtres, pagination, compteur total et états vides explicites.
- **Fiche** : consultation complète, métadonnées, pays/localité, dates, historique et médias.
- **Édition** : création et modification avec validation des champs et conservation des valeurs existantes.
- **Historique** : auteur, dates, changements d'état, commentaires de revue et événements d'audit.
- **Actions autorisées** : boutons calculés depuis les permissions et l'état courant; aucune action ne doit être seulement décorative.

La liste doit toujours être visible avant le formulaire de création. Le formulaire ne remplace jamais la liste et l'enregistrement réussi retourne à la fiche créée ou modifiée.

## 3. Cycle éditorial commun

États de référence à mapper sur les états réellement utilisés par chaque modèle (sans migration automatique) :

- Brouillon — privé, modifiable par les personnes autorisées.
- Soumis — en attente d'examen.
- À corriger / rejeté — privé, avec motif de revue et retour en édition.
- Approuvé — validé mais pas nécessairement public.
- Publié — public uniquement si la politique du module le permet.
- Dépublié — conservé, non public.
- Archivé — conservé dans les archives, non public.

Règles impératives :

- L'approbation et la publication sont deux décisions distinctes.
- Une publication exige les permissions appropriées et les contrôles propres au module.
- Les transitions sont exécutées côté serveur; masquer un bouton dans le navigateur ne constitue pas un contrôle d'accès.
- Chaque transition enregistre l'acteur, l'heure, l'état précédent/nouveau et un motif lorsque requis.
- Restaurer un élément archivé ne le republie jamais automatiquement.
- Aucune publication automatique de brouillons.

## 4. Contrôles propres aux modules

- **Projets** : liste des projets et archives distincte de la Galerie; statut et validation propres au projet.
- **Réalisations / Galerie** : fiche de réalisation documentée; résultats vérifiés avant toute publication si le workflow l'exige.
- **Activités de jeunesse** : consentements, évaluation des risques, supervision et transport contrôlés avant approbation/publication. Les dossiers incomplets restent privés.
- **Ressources / Formations / Actualités / Événements / Témoignages** : médias, droits, visibilité et validations selon les règles du module.
- **Médiathèque** : contrôle du type, taille, intégrité, accès privé/public et autorisations attachées au média.

## 5. Cohérence des données et compatibilité

- Ne pas renommer les valeurs du catalogue pays; utiliser les identifiants et codes existants. Pour la RDC, conserver la valeur officielle GLD existante (ISO CD, ID 51).
- Ne pas recréer les fiches déjà présentes ni fusionner les catégories par approximation.
- Ne pas changer les identifiants, propriétaires, statuts, consentements, médias ou dates lors de la refonte de l'interface.
- Utiliser les API administrateur existantes après vérification de leur contrat, de leur pagination, de leur périmètre et de leurs permissions.
- Ne pas supposer qu'un endpoint existe parce qu'un bouton ou un nom de route apparaît dans un script.

## 6. Principes d'interface

- Une seule navigation principale, avec titres et libellés français homogènes.
- Sur ordinateur : liste et panneau de détail lorsque l'espace le permet; sur mobile : liste puis fiche pleine largeur.
- Barre d'actions constante et contextuelle; actions destructrices ou de publication confirmées.
- États visibles et compréhensibles : chargement, aucun résultat, erreur, accès refusé, sauvegarde réussie.
- Les médias sont prévisualisés dans la fiche; les formulaires n'exigent pas de coller une URL lorsqu'un téléversement sécurisé est disponible.
- Ne pas charger plusieurs rubriques à la fois; ne pas rafraîchir toutes les listes après une modification locale.

## 7. Plan d'exécution et critères d'acceptation

### Étape A — Inventaire sans modification
Pour chaque rubrique, relever : route GET, routes create/update, transitions, modèle/table, permissions, filtres, pagination, pièces jointes, validations et état actuel des données. Vérifier les réponses réelles de l'API et les contrôles serveur.

### Étape B — Socle partagé
Créer un shell de navigation et des composants réutilisables (liste, détail, éditeur, historique, états de chargement/erreur, barre d'actions). Les vues spécialisées ne sont conservées que lorsqu'elles répondent à un besoin métier distinct.

### Étape C — Cycle de validation
Unifier l'affichage des files d'attente et l'expérience de revue sans uniformiser abusivement les règles métier. Ajouter seulement les transitions serveur manquantes après audit des contrôleurs, policies et routes.

### Étape D — Tests
Pour chaque module, tester avec un compte autorisé et un compte non autorisé : lecture, création, modification, soumission, approbation, rejet, publication, dépublication, archivage et restauration, selon les transitions prévues. Vérifier également les cas sans données, erreurs API, pagination, petit écran et médias.

### Étape E — Déploiement maîtrisé
Construire et tester sur une branche de travail; examiner les différences; obtenir l'autorisation avant fusion et déploiement. Aucun changement de schéma ou de données de production n'est inclus sans justification et validation distinctes.

## 8. Critères de sortie

La refonte n'est considérée terminée que si :
- chaque rubrique montre réellement ses fiches déjà enregistrées;
- les fiches peuvent être ouvertes et modifiées selon les permissions;
- les files de validation affichent les éléments soumis et leur état réel;
- chaque action visible fonctionne côté serveur et est auditée;
- aucun brouillon ni dossier de jeunesse non conforme n'est rendu public;
- les données et accès existants sont préservés;
- les parcours essentiels fonctionnent sur mobile et ordinateur.
