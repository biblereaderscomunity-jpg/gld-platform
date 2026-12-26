from pathlib import Path
import re
import subprocess
import sys

root = Path(sys.argv[1])
view = root / "resources/views/dashboard.blade.php"
if not view.is_file():
    raise SystemExit("GLD dashboard detail alignment: dashboard view missing.")
source = view.read_text(encoding="utf-8")
marker = "GLD_DASHBOARD_COMPLETE_DETAILS_V2"
if marker in source:
    print("GLD complete dashboard details already installed.")
    raise SystemExit(0)

anchor = "const controls=document.createElement('div');"
if source.count(anchor) != 1:
    raise SystemExit("GLD dashboard detail alignment: expected one module toolbar anchor; refusing unsafe patch.")

injection = r"""
   // GLD_DASHBOARD_COMPLETE_DETAILS_V2
   const gldModuleText=String(m.key||'')+' '+String(m.label||'');
   const gldDetailCatalog=[
    {match:/about|a.?propos|vision|identity|presentation|fondat|general/i,title:'Identité, présentation et vision GLD',intro:'GOD’S LIFE DEMONSTRATION (GLD) est un projet missionnaire international né en République démocratique du Congo, avec sa base à Lubumbashi et une vocation mondiale. La devise officielle est ANNONCE • TRANSFORMATION • MISSION. Le slogan secondaire est LIGHT ALWAYS OVERCOMES.',sections:[
     ['Présentation et portée',['Présenter l’origine du projet en RDC et sa base à Lubumbashi.','Montrer que le champ d’action est international et non limité à la RDC ou au Malawi.','Expliquer que GLD veut organiser, accompagner et soutenir des activités missionnaires dans différentes localités, selon les ouvertures et les possibilités.']],
     ['Vision',['Contribuer à transformer le monde par la propagation de l’Évangile.','Œuvrer à l’établissement progressif d’un peuple uni dans la foi, l’enseignement et la vie chrétienne.','Présenter l’aspiration à une vie chrétienne caractérisée par la sainteté, la communion avec Dieu et l’attachement à Dieu, sans ajouter de doctrine ou d’enseignement non validé.']],
     ['Sept objectifs fondamentaux',['Évangéliser le monde.','Implanter des assemblées chrétiennes.','Consolider les assemblées implantées.','Contribuer à la restauration des assemblées chrétiennes.','Promouvoir le retour à la foi chrétienne initiale telle que présentée dans la Bible.','Développer une présence missionnaire internationale et des postes dans différents pays.','Préparer des personnes capables d’assurer la continuité de l’œuvre après le départ des équipes initiales.']],
     ['Valeurs communiquées',['Sainteté et piété.','Passion pour les Saintes Écritures et dévouement à l’œuvre de Dieu.','Zèle pour l’Évangile.','Unité dans la foi, l’enseignement et la manière de vivre.','Conversion réelle et vivante, communion avec Dieu.']],
     ['Histoire et relations à documenter',['Présenter le parcours du porteur du projet uniquement à partir des faits et formulations qu’il a validés.','Présenter les relations avec les Églises Camp de Jésus et l’École de lecteurs de la Bible sans inventer de statut, d’affiliation ou d’accord institutionnel.','Les éléments biographiques et spirituels restent soumis à validation du porteur du projet avant publication.']]
    ]},
    {match:/activity|activit|realisation|gallery|galerie/i,title:'Gestion détaillée des activités et réalisations',intro:'Les activités rendent visible le travail missionnaire et alimentent la rubrique publique « Nos activités ». Chaque fiche doit être rattachée à une activité réelle et à un lieu identifiable.',sections:[
     ['Dix domaines d’activité',['Évangélisation.','Enseignements bibliques.','Implantation et développement des Églises.','Croisades et campagnes.','Conférences, conventions et rassemblements.','Écoles bibliques et centres permanents d’enseignement.','Équipes missionnaires et accompagnement musical.','Création et développement des cités missionnaires.','Accompagnement et suivi des assemblées implantées.','Organisation et coordination des missions internationales.']],
     ['Détails à renseigner dans chaque fiche',['Titre et catégorie de l’activité.','Description factuelle, objectif et date.','Pays, ville, village ou localité.','Équipe ou département responsable, si l’information est confirmée.','Compte rendu et résultats vérifiables.','Photographies, vidéos ou documents associés.','État de publication et lien vers la rubrique publique correspondante.']]
    ]},
    {match:/training|formation|learner|apprenant|course|cours|school|école/i,title:'Gestion des formations et des apprenants',intro:'Organiser les formations sans créer ni modifier le contenu doctrinal ou biblique : les contenus spirituels et bibliques sont définis et validés par le porteur du projet.',sections:[
     ['Deux catégories',['Formations bibliques.','Formations pratiques et opérationnelles.']],
     ['Modalités et publics',['Présentiel ou en ligne.','Formations ouvertes à tous les publics intéressés, sans exclusion.','Rattacher chaque formation à un programme, une session ou un parcours existant.']],
     ['Suivi administratif',['Intitulé, description, catégorie et objectifs validés.','Formateur et équipe responsable, uniquement si confirmés.','Lieu ou lien en ligne, dates, durée et capacité si définis.','Inscriptions, liste des apprenants, présence et progression.','Supports pédagogiques, langue, statut et rapport de session.']]
    ]},
    {match:/mission|field|terrain|post|implantation/i,title:'Gestion complète des missions et postes missionnaires',intro:'La mission de GLD consiste à annoncer l’Évangile, gagner des âmes, organiser des campagnes, implanter et consolider des assemblées, restaurer la vie chrétienne et établir des postes missionnaires.',sections:[
     ['Types et échelles',['Missions locales, nationales et internationales.','Missions de courte durée ou permanentes.','Interventions à l’échelle des rues et quartiers, villages, villes, provinces, pays et continents.','Développement progressif d’équipes et de postes missionnaires dans différents pays.']],
     ['Cycle opérationnel de mission',['Identifier une localité où une ouverture missionnaire existe.','Définir les objectifs et préparer le déplacement.','Constituer l’équipe et préciser les moyens, la durée et la logistique.','Se rendre sur le terrain et annoncer l’Évangile.','Organiser des campagnes ou croisades selon les possibilités.','Accueillir les personnes intéressées et mettre en place un cadre de suivi et de formation des disciples.','Désigner ou installer une personne chargée de poursuivre le travail.','Accompagner cette personne et la communauté jusqu’à une stabilité suffisante.','Documenter la continuité, puis poursuivre l’expansion dans d’autres localités.']],
     ['Fiche de mission',['Nom de la mission, type, objectif et état.','Pays, province, ville, village ou quartier.','Dates prévues et durée ; équipe et responsabilités.','Moyens, transport, hébergement et logistique.','Campagne, activités et suivi des personnes.','Assemblée ou poste concerné et responsable local confirmé.','Besoins, soutien demandé, rapports, pièces et médias.','État de continuité et prochaine étape.']]
    ]},
    {match:/project|projet|infrastructure|cité|city/i,title:'Gestion détaillée des projets et infrastructures',intro:'Chaque projet doit être traçable, localisé et relié à un objectif de GLD. Les montants et avancements affichés doivent provenir des données réellement enregistrées.',sections:[
     ['États de projet',['Proposé.','En étude.','Approuvé.','En cours de réalisation.','Achevé.','Suspendu.','Reporté.']],
     ['Contenu d’une fiche projet',['Titre, image et description.','Objectif et justification.','Pays, ville ou localité.','Bénéficiaires concernés.','Budget prévisionnel et devise.','Contributions reçues et montant restant, calculés à partir des enregistrements financiers.','Avancement, étapes, calendrier et rapports.','Responsable et pièces justificatives, si confirmés.']],
     ['Familles de projets',['Projets missionnaires et postes missionnaires.','Implantation et consolidation des assemblées.','Cités missionnaires : peuple uni et, lorsque des projets concrets existent, infrastructures telles que lieux de rassemblement, centres de formation, logements missionnaires et équipements.','Équipements et infrastructures nécessaires à la mission.']],
     ['Lien public',['La fiche publiée alimente la rubrique Projets.','Le bouton « CONTRIBUER À CE PROJET » doit pointer vers le mécanisme de contribution réellement disponible.']]
    ]},
    {match:/finance|financial|budget|payment|transaction|don|contribution|support|soutien/i,title:'Gestion financière, dons et soutien missionnaire',intro:'Enregistrer chaque ressource avec sa destination, sa preuve et son suivi. Ne jamais confondre les budgets des missions, des assemblées et le soutien personnel.',sections:[
     ['Sources de financement prévues',['Contributions générales.','Contributions affectées à un projet précis.','Dons matériels : équipements, véhicules, ordinateurs, terrains, bâtiments et autres ressources utiles.','Partenariats institutionnels.','Contributions ponctuelles ou régulières.']],
     ['Trois budgets séparés',['Soutien personnel du missionnaire ou du formateur.','Fonctionnement de l’assemblée locale.','Activités missionnaires.']],
     ['Soutien temporaire des missionnaires et formateurs',['Besoins possibles : alimentation, logement, santé et hygiène, transport local, communication, installation et besoins nécessaires à la mission.','Période de référence généralement envisagée : 12 à 18 mois, avec réévaluation selon la situation réelle.','Soutien temporaire : ce n’est ni un salaire permanent ni un droit automatique.','Suivre les bénéficiaires, besoins, paiements, dépenses et état de stabilisation.']],
     ['Contrôles de gestion',['Distinguer contribution générale, contribution affectée et don matériel.','Enregistrer montant, devise, date, canal, affectation et justificatif.','Suivre reçus, dépenses, solde, validation et historique selon les permissions existantes.','Ne publier aucun montant non vérifié.']]
    ]},
    {match:/resource|ressource|library|biblioth|media|publication/i,title:'Gestion des ressources, médias et bibliothèque',intro:'La bibliothèque publique GLD est prévue comme gratuite et accessible sans compte. Les contenus doivent être classés, lisibles et rattachés à une catégorie et à une langue.',sections:[
     ['Types de ressources',['Documents et PDF.','Audios et vidéos.','Photographies.','Publications et outils numériques.']],
     ['Langues prévues',['Français, anglais, portugais, espagnol, swahili, chichewa et autres langues au fur et à mesure de leur disponibilité.']],
     ['Informations à classer',['Titre, description, type de média et catégorie.','Langue, auteur ou source si confirmés.','Fichier ou URL de média, miniature et date.','Statut de publication et rubrique publique correspondante.']],
     ['Publication',['Vérifier que le fichier est effectivement enregistré et consultable.','Vérifier l’aperçu, le lien public et l’affichage mobile.','Publier dans la rubrique correspondante après validation.']]
    ]},
    {match:/testimon|témoignage/i,title:'Gestion des témoignages',intro:'Les témoignages publiés doivent être authentiques et utilisés avec l’autorisation nécessaire.',sections:[
     ['Formats acceptés',['Témoignages écrits.','Enregistrements audio.','Vidéos.','Photographies accompagnant un témoignage.']],
     ['Contrôles avant publication',['Vérifier l’authenticité et le contexte du récit.','Obtenir l’autorisation d’utiliser le témoignage et, le cas échéant, le nom, le visage, la voix et les images.','Respecter l’anonymat ou le pseudonyme demandé.','Ne jamais utiliser les noms, visages ou récits illustratifs des maquettes comme témoignages réels.']]
    ]},
    {match:/news|actualit|communication|event|événement|announcement/i,title:'Gestion des actualités, annonces et événements',intro:'Centraliser les informations nationales et internationales, avec un circuit de validation avant publication publique.',sections:[
     ['Contenus à gérer',['Actualités nationales et internationales.','Rapports de missions.','Événements à venir.','Réalisations et témoignages.','Annonces officielles.','Actualités liées aux projets.']],
     ['Circuit de publication',['Les directions nationales peuvent soumettre des informations.','La validation internationale s’effectue selon le processus défini.','Vérifier texte, date, lieu, images ou vidéos et rubrique cible.','Après publication, contrôler l’affichage réel sur le site public.']]
    ]},
    {match:/contact|request|demande|message|inbox/i,title:'Gestion des contacts et demandes reçues',intro:'Centraliser les messages du site et les demandes adressées à GLD, avec accès limité aux personnes autorisées.',sections:[
     ['Classement de travail proposé',['Information générale.','Partenariat.','Projet.','Mission.','Formation.','Soutien ou contribution.','Autre demande.']],
     ['États de traitement proposés',['Nouveau.','En cours.','Répondu.','Clôturé.']],
     ['Fonctions attendues',['Consulter le message et les coordonnées fournies.','Rechercher et filtrer les demandes.','Attribuer un responsable autorisé et suivre les réponses.','Archiver les demandes et conserver un historique des actions.','Gérer les coordonnées publiques après confirmation.']],
     ['Coordonnées',['Vérifier chaque adresse, numéro et canal de contact avant toute publication.']]
    ]},
    {match:/application|digital|outil|software/i,title:'Gestion des applications et outils numériques',intro:'Suivre les applications prévues ou disponibles, leur utilité, leur état et leur accès.',sections:[
     ['Familles d’outils envisagées',['Transferts et contributions.','Distribution de contenus audio et vidéo.','Diffusion en ligne.','Formations.','Bibliothèque numérique.','École de lecteurs de la Bible.','Application de lecture biblique.','Suivi des apprenants.','Coordination des missions.','Interfaces multilingues.']],
     ['Fiche application',['Nom, description, utilité et public concerné.','État : idée, étude, développement, test, disponible ou suspendu selon le cycle réellement adopté.','Responsable, lien d’accès, version et documentation si disponibles.','Niveau d’accès : public ou réservé aux personnes autorisées.']]
    ]},
    {match:/international|national|direction|governance|organisation|department|département/i,title:'Organisation institutionnelle et directions',intro:'La gouvernance doit refléter la structure communiquée, tout en respectant les rôles et permissions déjà configurés dans le système.',sections:[
     ['Direction internationale',['Un Directeur international principal et un Conseil international.','Les décisions ordinaires relèvent du Directeur international principal.','Les décisions importantes nécessitent l’accord du Conseil international.']],
     ['Directions nationales',['Établies dans les pays où GLD exerce.','Le responsable national est nommé par la direction internationale.','Autonomie opérationnelle sous supervision internationale.','Le responsable national peut désigner des collaborateurs locaux selon les besoins.','Les fonctions peuvent être regroupées selon les effectifs ; aucun département RH indépendant n’a été retenu.']],
     ['Six départements internationaux',['Administration et coordination générale.','Communication, information et médias.','Projets et infrastructures.','Finances et gestion des ressources.','Relations internationales et partenariats.','Suivi, évaluation et contrôle.']],
     ['Continuité institutionnelle',['En cas de difficulté, la direction internationale peut reprendre temporairement la coordination, réorganiser une structure et nommer de nouveaux responsables.','Les implantations ne doivent pas être abandonnées définitivement.']]
    ]},
    {match:/user|member|membre|role|permission|responsable|staff|équipe/i,title:'Gestion des utilisateurs, membres et responsables',intro:'Administrer les comptes et responsabilités sans élargir les accès au-delà des autorisations attribuées.',sections:[
     ['Informations de suivi',['Identité et coordonnées professionnelles nécessaires.','Pays, direction, département ou équipe de rattachement.','Fonction et responsabilité attribuées.','État du compte et affectations actives.']],
     ['Contrôles',['Respecter les rôles et permissions existants.','Limiter les accès aux données selon les responsabilités.','Conserver l’historique des actions sensibles.','Ne pas créer de département ou de niveau hiérarchique non validé.']]
    ]},
    {match:/report|statistic|rapport|statistique|evaluation|évaluation/i,title:'Rapports et statistiques internationales',intro:'Produire une vue consolidée de l’activité réelle de GLD, sans chiffres fictifs ni indicateurs calculés à partir de données incomplètes.',sections:[
     ['Domaines de suivi',['Missions par pays, localité, période et état.','Assemblées implantées, accompagnées ou en restauration.','Postes missionnaires et continuité locale.','Équipes et personnes affectées, selon les données autorisées.','Activités, campagnes, formations et apprenants.','Projets, étapes, avancement et rapports.','Contributions, dépenses et budgets séparés.','Ressources et publications disponibles.']],
     ['Qualité des rapports',['Préciser la période, la source et la date de mise à jour.','Distinguer les données confirmées, en attente et manquantes.','Exporter uniquement les informations accessibles à l’utilisateur.']]
    ]},
    {match:/setting|paramètre|security|sécurité|system|système|configuration/i,title:'Paramètres généraux et sécurité',intro:'Cette rubrique centralise la configuration technique et la protection de la plateforme. Toute modification doit respecter les accès et les réglages de production existants.',sections:[
     ['Périmètres de configuration',['Identité et informations générales de GLD.','Langues et préférences d’affichage.','Paramètres de publication et notifications.','Rôles, permissions et accès administratifs.','Journalisation, sauvegardes et suivi technique.']],
     ['Règles de sécurité',['Ne jamais exposer les liens ou données du tableau de bord sur le site public.','Ne pas désactiver les contrôles d’accès.','Tracer les modifications sensibles.','Ne pas modifier les paramètres de production ou les accès sans autorisation explicite.']]
    ]}
   ];
   const gldDetail=gldDetailCatalog.find(entry=>entry.match.test(gldModuleText));
   if(gldDetail){
    const panel=document.createElement('section');
    panel.className='gld-complete-module-details';
    panel.setAttribute('aria-label','Détails de référence GLD');
    const top=document.createElement('div'); top.className='gld-details-heading';
    const title=document.createElement('strong'); title.textContent=gldDetail.title;
    const intro=document.createElement('p'); intro.textContent=gldDetail.intro;
    top.append(title,intro); panel.appendChild(top);
    gldDetail.sections.forEach(group=>{
     const block=document.createElement('div'); block.className='gld-detail-group';
     const heading=document.createElement('h4'); heading.textContent=group[0];
     const list=document.createElement('ul');
     group[1].forEach(item=>{const li=document.createElement('li');li.textContent=item;list.appendChild(li);});
     block.append(heading,list);panel.appendChild(block);
    });
    const note=document.createElement('p');note.className='gld-detail-note';
    note.textContent='Référence de gestion : document fondamental GLD et décisions de passation. Les champs déjà présents dans le formulaire restent la référence de saisie ; ces détails servent à organiser et contrôler le contenu, sans remplacer les données ni les circuits existants.';
    panel.appendChild(note);
    host.appendChild(panel);
   }
"""
source = source.replace(anchor, injection + "\n   " + anchor, 1)

style = r"""
<style id="gld-dashboard-complete-details">
/* GLD_DASHBOARD_COMPLETE_DETAILS_V2 - structured guidance; no schema, permissions, API or existing form changes */
#moduleView .gld-complete-module-details{margin:12px 0 18px;padding:16px 18px;border:1px solid #d9e3f0;border-left:4px solid #c5a15a;border-radius:12px;background:#f7f9fc;color:#263b56}
#moduleView .gld-details-heading strong{display:block;color:#10243a;font-size:1.02rem;margin-bottom:6px}
#moduleView .gld-details-heading p{margin:0 0 10px;line-height:1.55}
#moduleView .gld-detail-group{margin-top:12px}
#moduleView .gld-detail-group h4{margin:0 0 5px;color:#10243a;font-size:.93rem}
#moduleView .gld-detail-group ul{margin:0;padding-left:20px}
#moduleView .gld-detail-group li{margin:4px 0;line-height:1.45}
#moduleView .gld-detail-note{margin:14px 0 0;padding-top:10px;border-top:1px solid #d9e3f0;color:#596b80;font-size:.82rem;line-height:1.45}
@media(max-width:640px){#moduleView .gld-complete-module-details{padding:12px}}
</style>
"""
head = re.search(r"</head\s*>", source, flags=re.I)
if head:
    source = source[:head.start()] + style + source[head.start():]
else:
    source = style + source

scripts = re.findall(r"<script\b[^>]*>(.*?)</script>", source, flags=re.S | re.I)
if len(scripts) != 1:
    raise SystemExit(f"Expected one inline dashboard script, found {len(scripts)}.")
check = Path("/tmp/gld-dashboard-complete-details.js")
check.write_text(scripts[0], encoding="utf-8")
subprocess.run(["node", "--check", str(check)], check=True)
view.write_text(source, encoding="utf-8")
print("GLD complete dashboard reference details installed; JavaScript syntax OK.")
