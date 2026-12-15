# GLD — Audit technique de la gestion du cycle de vie

Date de l'audit : 15 décembre 2026  
Branche examinée : `gld-consolidation`  
Source : archive Laravel exacte `GLD-STEP54-LOT1-FUSION-RAILWAY-CORRIGE-FINAL.zip`, extraite par le workflow GitHub Actions **GLD Full Source Audit** (succès, run 83).  
Périmètre : routes API, contrôleurs, modèles et migrations présents dans l'archive. Cet audit statique ne prouve pas le comportement de chaque écran en production.

## Résumé

La gestion du cycle de vie n'est pas encore uniforme. Le backend dispose déjà de flux éditoriaux (brouillon, soumission, revue, publication, archivage) pour certains contenus, d'actions métier spécifiques pour les finances et les utilisateurs, et de suppressions logiques pour quelques entités d'organisation. En revanche, la plupart des modules ne disposent pas d'un cycle complet de restauration/archivage/suppression et plusieurs contrôleurs ne proposent aucune action de suppression. Ne pas ajouter une suppression générique sans tenir compte des relations et obligations de conservation.

## Inventaire observé dans le code source

| Domaine | Capacités backend observées | Lacunes / précautions |
|---|---|---|
| Missions | Création, consultation, modification, archivage; modèle avec SoftDeletes | Lister les archives/restaurer de manière cohérente; audit et permissions des opérations sensibles à vérifier |
| Projets | Création, consultation, modification, revue, publication, archivage; modèle avec SoftDeletes | Lister/restaurer; préserver budgets, contributions, bénéficiaires et mises à jour liées |
| Actualités | Brouillon, modification du brouillon, soumission, revue, publication, archivage | Pas de restauration ni suppression exposée dans les routes examinées; prévoir dépublication/révision sans perdre l'historique |
| Événements | Création, modification du brouillon, publication, annulation | Pas d'archivage/restauration exposé; distinguer annulation, dépublication et archivage |
| Galerie | Création, modification, soumission, publication, archivage | Restauration et gestion sûre des médias à compléter; ne jamais supprimer un fichier encore référencé |
| Témoignages | Création, soumission, revue, publication, retrait/withdraw | Le retrait et le consentement sont prioritaires; ne pas réactiver une publication sans consentement valide |
| Ressources / bibliothèque | Création, modification, soumission et revue; catégories et traductions | Archivage/restauration et gestion des fichiers/traductions à compléter |
| Formations | Cours et apprenants : création/lecture/modification; séances et inscriptions : création/modification | Pas de cycle d'archivage/désactivation explicite observé; préserver présences, évaluations et certificats |
| Activités jeunesse | Création, modification, soumission, approbation, présence et clôture | Ajouter archivage/désactivation encadrés; conserver les données de sauvegarde et de protection des mineurs |
| Contacts et demandes | Lecture, consultation détaillée, mise à jour et messages | Utiliser clôture/résolution et conservation; éviter suppression des échanges et preuves |
| Applications numériques | Création, modification et traductions | Ajouter désactivation/archivage et restauration contrôlée; vérifier les dépendances des traductions |
| Finances | Création/lecture, approbation, pièces justificatives et contrepassation | Ne pas supprimer transactions, reçus ou écritures validées; utiliser contrepassation/annulation avec piste d'audit |
| Organisation (pays, directions, unités) | CRUD; les trois modèles concernés utilisent SoftDeletes | Vérifier dépendances territoriales avant suppression logique; lister/restaurer avec contrôles d'intégrité |
| Utilisateurs, rôles et affectations | Création, modification, activation/désactivation, gestion des rôles et permissions | Désactiver/révoquer plutôt que supprimer; protéger le dernier administrateur et journaliser chaque changement |
| Collaboration / espaces | Création d'espaces, membres, messages et tâches; modification des tâches | Prévoir fermeture/archivage d'espace et gestion des membres; conserver les messages et historiques |
| Paramètres et sécurité | Lecture et mise à jour des paramètres; lecture du journal d'audit | Pas de suppression; journal d'audit immuable et changements sensibles journalisés |
| Rapports internationaux | Endpoint de consultation dédié | Vérifier les actions de correction, validation, clôture et archivage; ne pas effacer les rapports soumis |

## Preuves techniques

- Les routes API montrent explicitement des actions `archive`, `publish`, `cancel`, `withdraw`, `reverse`, `approve`, `setActive` selon les domaines.
- Les modèles utilisant `SoftDeletes` dans la source sont : `Mission`, `Project`, `Country`, `NationalDirectorate` et `OrganizationalUnit`.
- Les migrations correspondantes créent des colonnes `deleted_at` pour ces cinq types seulement.
- La route API ne déclare pas de suppression générique pour les actualités, événements, formations, ressources, galerie, témoignages, demandes de contact, finances ou collaboration.
- Le workflow de collecte de source s'est terminé avec succès et a produit l'artefact d'audit; cela valide la collecte, pas les fonctionnalités applicatives.

## Ordre d'implémentation recommandé

1. **Sécuriser les transitions éditoriales** : actualités, événements, galerie, témoignages, ressources et activités jeunesse. Ajouter les actions manquantes (dépublier, archiver, restaurer) selon les états autorisés, avec journalisation et permissions dédiées. Le retrait de témoignage et le consentement restent prioritaires.
2. **Compléter missions et projets** : vues d'archives et restauration testée; conserver l'état antérieur et les relations.
3. **Modules opérationnels** : désactivation/fermeture pour formations, applications, contacts et collaboration; conservation des certificats, échanges, pièces jointes et historiques.
4. **Organisation et accès** : restauration des entités SoftDeletes, contrôles d'intégrité et prévention de suppression des derniers accès administrateurs.
5. **Finances, rapports, paramètres et journaux** : actions métier réversibles et traçables uniquement; aucune suppression destructive de données comptables ou d'audit.

## Critères obligatoires avant déploiement

- Autorisation vérifiée côté serveur pour chaque transition et selon le périmètre territorial.
- Validation stricte des états source et destination; réponses 409/422 explicites pour les transitions interdites.
- Journal d'audit avec acteur, date, entité, identifiant, opération et résultat; aucune donnée secrète dans les métadonnées.
- Aucune suppression en cascade implicite de médias, pièces justificatives, messages, reçus, certificats ou relations historiques.
- Confirmation explicite pour toute suppression définitive, permission dédiée et politique de rétention documentée; aucune suppression en masse.
- Les interfaces publiques ne présentent que les éléments approuvés et publiés.
- Tests automatisés des transitions autorisées/interdites, des permissions et de l'isolation territoriale.
- Déploiement uniquement après validation des tests; ne pas réinitialiser ni modifier la base de production pour cet audit.

**Statut :** audit statique initial terminé. Les éléments ci-dessus décrivent les capacités observées dans la source, pas une garantie de disponibilité dans chaque écran de production. Aucune modification du code applicatif ni déploiement n'a été effectué dans le cadre de cet audit.


## Première tranche d'implémentation — 15 décembre 2026

Code ajouté sur `gld-consolidation` par l'overlay `overrides/gld_lifecycle_management.py`, appelé pendant la construction Docker :

- Actualités : dépublication vers l'état approuvé non public; archivage avec conservation de l'état antérieur; restauration non publique.
- Événements : dépublication vers brouillon; annulation distincte; transitions publication/annulation journalisées.
- Galerie : publication et archivage journalisés; restauration en état non public (une nouvelle publication est requise).
- Ressources : dépublication et restauration en brouillon privé; revue publiée/rejetée/archivée journalisée; fichiers et traductions conservés.
- Journal commun : acteur, type d'entité, identifiant, opération et métadonnées non sensibles via `system_audit_events`.
- Les nouvelles routes héritent des groupes de permissions existants; aucun endpoint de suppression définitive n'a été ajouté.

Validation locale de cette tranche : le script a été appliqué deux fois sur une extraction propre de l'archive (idempotence vérifiée); tous les contrôleurs PHP et `routes/api.php` passent `php -l`. Cela ne remplace pas les tests fonctionnels Laravel ni la validation Docker.

**État de déploiement : non déployé.** Les routes et actions backend sont préparées, mais les boutons correspondants dans l'interface dashboard et les tests d'intégration HTTP restent à faire. Aucune modification de la base de production n'a été exécutée.


### Interface d'administration — première tranche

Les boutons correspondants ont également été ajoutés au rendu des lignes du tableau de bord :
- Actualités : dépublier, archiver, restaurer.
- Événements : dépublier.
- Galerie : archiver, restaurer.
- Ressources : dépublier, restaurer.

Chaque transition sensible demande une confirmation dans l'interface. Les éléments restaurés ne sont jamais remis automatiquement en ligne : une nouvelle publication est nécessaire. Le script d'overlay et les contrôleurs sont conçus pour être réappliqués sans dupliquer les ajouts.

Validation locale supplémentaire : le JavaScript du tableau de bord passe `node --check`; les contrôleurs PHP modifiés et les routes passent `php -l`. Le build Docker distant et les tests HTTP d'intégration ne sont pas encore confirmés.
