from pathlib import Path

root = Path("/src/app")
app = root / "resources/js/App.vue"
if not app.is_file():
    raise SystemExit("GLD FUNDAMENTAL TEXTS: App.vue missing.")

source = app.read_text(encoding="utf-8")
marker = "GLD_FUNDAMENTAL_TEXTS_COMPLETION_V1"
if marker in source:
    print("GLD fundamental texts completion already installed.")
    raise SystemExit(0)

home_anchor = '    <div class="gld-home-actions">'
about_anchor = '  <div class="gld-about-motto">'
if source.count(home_anchor) != 1:
    raise SystemExit("GLD FUNDAMENTAL TEXTS: homepage insertion point not unique.")
if source.count(about_anchor) != 1:
    raise SystemExit("GLD FUNDAMENTAL TEXTS: About insertion point not unique.")

# Bring existing homepage wording into line with the approved fundamental document.
replacements = {
"God's Life Demonstration (GLD) est une initiative chrétienne engagée à faire connaître Jésus-Christ, à promouvoir les valeurs du Royaume de Dieu et à contribuer à la transformation des vies et des communautés.": "God's Life Demonstration (GLD) est un projet missionnaire international né en République démocratique du Congo, avec sa base à Lubumbashi. Sa vocation est de contribuer à l'annonce de l'Évangile dans le monde entier, à l'implantation et à la consolidation des assemblées chrétiennes, ainsi qu'au retour à la foi et à la vie chrétiennes initiales telles qu'elles sont présentées dans la Bible. Son champ d'action ne se limite à aucun pays ni à aucune région.",
"Nous croyons que l'Évangile ne se limite pas à un message annoncé, mais qu'il se manifeste aussi dans les vies transformées, les personnes formées, les communautés accompagnées et les actions concrètes inspirées par la foi.": "La mission de GLD est d'annoncer l'Évangile, de gagner des âmes, d'organiser des campagnes et des croisades d'évangélisation, d'implanter de nouvelles assemblées chrétiennes et de contribuer à la restauration et à la consolidation des communautés existantes.",
"À travers l'enseignement biblique, la formation, les missions, les projets, les ressources et la collaboration, GLD œuvre pour une foi vivifiante qui porte du fruit et répond aux besoins de l'expansion du Royaume de Dieu sur la terre.": "GLD veut également établir progressivement des postes missionnaires dans différentes localités et différents pays. L'expansion se fait selon les ouvertures et les possibilités disponibles, avec le souci de préparer des personnes capables de poursuivre le travail après le départ de l'équipe missionnaire initiale.",
"Voir des vies transformées par la Parole de Dieu et des communautés grandir dans la sainteté et devenir des acteurs de lumière, d'espérance et de changement.": "Transformer le monde par la propagation de l'Évangile et contribuer à l'établissement progressif d'un peuple uni dans la foi, l'enseignement et la vie chrétienne, attaché à Dieu et désireux de manifester sa sainteté dans la vie quotidienne.",
"Partager l'Évangile et rendre la Parole de Dieu accessible au plus grand nombre par divers moyens.": "Annoncer l'Évangile dans les nations, les villes, les villages et les localités, et gagner des âmes.",
"Encourager la croissance spirituelle, le renouvellement des vies et la mise en pratique de la foi en Jésus.": "Contribuer à la restauration de la foi chrétienne initiale et de la vie des assemblées selon l'enseignement biblique.",
"Transmettre la vie de Dieu, inculquer la passion des Saintes Écritures, développer les capacités nécessaires et préparer des personnes au service du Saint-Esprit.": "Former des disciples, accompagner les personnes appelées à servir et préparer des responsables capables de poursuivre l'œuvre missionnaire localement.",
"Initier et accompagner des missions, des projets et des actions utiles aux personnes et aux communautés.": "Organiser des campagnes et des croisades, implanter des assemblées et accompagner leur stabilité et leur continuité.",
"Créer des liens, encourager les partenariats et mobiliser les compétences au-delà des frontières.": "Développer une organisation internationale, des équipes et des postes missionnaires dans différents pays, sans limitation de langue ou de nationalité."
}
for old, new in replacements.items():
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"GLD FUNDAMENTAL TEXTS: expected one homepage phrase, found {count}: {old[:70]}")
    source = source.replace(old, new, 1)

home_extra = r"""
    <div class="gld-fundamental-extra" data-gld-fundamental="mission">
      <h3>Comment la mission se poursuit sur le terrain</h3>
      <p>Le travail missionnaire commence par l'identification d'une localité où une ouverture existe. L'équipe prépare ensuite son déplacement, se rend sur place pour annoncer l'Évangile et organise, selon les possibilités, des campagnes ou des croisades. Les personnes touchées sont accompagnées dans un cadre de suivi et de formation des disciples.</p>
      <p>Lorsque les conditions le permettent, une personne est installée ou désignée pour poursuivre le travail. GLD entend accompagner cette personne et la communauté jusqu'à une stabilité suffisante, puis étendre progressivement l'œuvre à d'autres localités.</p>
      <h3>Nos objectifs missionnaires</h3>
      <ul>
        <li>Évangéliser dans les nations, les villes, les villages et les autres localités.</li>
        <li>Implanter de nouvelles assemblées chrétiennes là où le besoin se présente.</li>
        <li>Accompagner, consolider et contribuer à restaurer les assemblées existantes.</li>
        <li>Promouvoir le retour à la foi et à la vie chrétiennes initiales présentées dans la Bible.</li>
        <li>Établir progressivement des postes missionnaires et assurer la continuité du travail sur le terrain.</li>
      </ul>
      <h3>Accompagner les missionnaires</h3>
      <p>Dans les localités éloignées ou difficiles, GLD prévoit, selon les besoins et les ressources disponibles, un soutien temporaire aux missionnaires et aux personnes chargées de poursuivre l'œuvre. Cet accompagnement peut contribuer aux besoins alimentaires, au logement, aux dépenses de vie et à la continuité du travail. Sa durée est déterminée selon les circonstances et peut prendre fin lorsque la personne ou la structure locale atteint une stabilité suffisante. Il ne constitue pas une promesse automatique de financement.</p>
      <h3>Un projet né en RDC, ouvert au monde</h3>
      <p>Née en République démocratique du Congo et basée à Lubumbashi, GLD porte une vision internationale. Le projet est destiné à accueillir et à coordonner des activités dans différentes nations, sans distinction de langue, de nationalité ou de localisation géographique.</p>
    </div>
"""
source = source.replace(home_anchor, home_extra + "\n" + home_anchor, 1)

about_extra = r"""
  <section class="gld-fundamental-extra" data-gld-fundamental="origin">
    <h3>Nos origines et notre portée internationale</h3>
    <p>GLD est né en République démocratique du Congo et a sa base à Lubumbashi. Cette origine situe le point de départ du projet, mais ne limite pas son appel : son champ d'action est le monde entier. GLD souhaite développer progressivement une organisation capable de préparer, coordonner et accompagner des activités missionnaires dans différents pays, selon les ouvertures et les moyens disponibles.</p>
    <h3>Une vision : transformer le monde</h3>
    <p>La vision de GLD est de contribuer à la transformation du monde par la propagation de l'Évangile et l'établissement progressif d'un peuple à part, uni dans sa foi, son enseignement, sa manière de vivre et son attachement à Dieu. Cette vision aspire à voir des personnes converties, vivant en communion avec Dieu et manifestant concrètement la sainteté et la nature de Dieu. Elle exprime le désir de voir le Royaume de Dieu s'étendre et son règne s'établir dans les cœurs.</p>
    <h3>Une mission organisée et durable</h3>
    <p>GLD annonce l'Évangile, cherche à gagner des âmes, organise des campagnes et des croisades d'évangélisation, contribue à implanter des assemblées chrétiennes et accompagne leur consolidation et leur restauration. Le projet veut aussi établir des postes missionnaires afin que la présence et le travail missionnaires puissent se poursuivre durablement.</p>
    <p>La démarche envisagée est progressive : repérer les localités ouvertes à la mission, préparer et effectuer les déplacements, annoncer l'Évangile, organiser des campagnes selon les possibilités, accompagner les personnes touchées, former des disciples, désigner une personne pour poursuivre le travail, puis accompagner la communauté vers une stabilité suffisante avant d'étendre l'œuvre ailleurs.</p>
    <h3>Nos valeurs fondamentales</h3>
    <ul>
      <li>La sainteté et la piété.</li>
      <li>La passion pour les Saintes Écritures et le zèle pour l'Évangile.</li>
      <li>Le dévouement à l'œuvre de Dieu.</li>
      <li>L'unité dans la foi, l'enseignement et la manière de vivre.</li>
      <li>Une conversion réelle et vivante ainsi qu'une communion sincère avec Dieu.</li>
    </ul>
    <h3>Le soutien aux personnes engagées sur le terrain</h3>
    <p>Lorsque les conditions de vie et de travail sont difficiles, notamment dans les villages ou les localités éloignées, GLD prévoit un accompagnement temporaire des missionnaires et des personnes chargées de poursuivre l'œuvre. Selon les besoins, les circonstances et les ressources disponibles, ce soutien peut contribuer à l'alimentation, au logement, aux dépenses de vie et aux besoins nécessaires à la continuité de la mission. Il est accordé pour une période déterminée et peut prendre fin lorsque le missionnaire ou la structure locale atteint une stabilité suffisante.</p>
    <h3>Le parcours et les relations ecclésiastiques</h3>
    <p>La présentation de GLD doit aussi permettre de comprendre le parcours du porteur du projet et le cadre ecclésiastique dans lequel s'inscrit son cheminement missionnaire, notamment ses relations avec les Églises Camp de Jésus et l'École de lecteurs de la Bible. Ces références présentent le parcours et son contexte ; elles ne signifient pas, à elles seules, que ces entités sont des partenaires institutionnels ou des financeurs officiels de GLD.</p>
    <h3>Participation et gestion responsable</h3>
    <p>Toute personne qui souhaite contribuer volontairement à l'œuvre peut, selon ses possibilités, soutenir les activités missionnaires, les missionnaires sur le terrain, les postes missionnaires, les campagnes d'évangélisation ou les initiatives d'implantation et de consolidation. Les contributions doivent être reçues, enregistrées et suivies dans un cadre organisé, avec une gestion responsable et transparente des ressources.</p>
    <h3>Une plateforme au service de la mission</h3>
    <p>La plateforme officielle présente l'identité, l'histoire, le parcours, la vision, les objectifs, les missions, les activités, les projets et les postes missionnaires de GLD. Elle permet également de suivre les actualités, de découvrir les possibilités de participation et de soutien, et de prendre contact avec le projet à l'échelle internationale.</p>
  </section>
"""
source = source.replace(about_anchor, about_extra + "\n" + about_anchor, 1)

# Styling for the newly completed text blocks.
style_path = root / "resources/css/app.css"
if not style_path.is_file():
    raise SystemExit("GLD FUNDAMENTAL TEXTS: stylesheet missing.")
style = style_path.read_text(encoding="utf-8")
style += r"""

/* GLD_FUNDAMENTAL_TEXTS_COMPLETION_V1 */
.gld-fundamental-extra{max-width:1000px;margin:30px auto 0;padding:clamp(20px,3.5vw,32px);background:#fff;border:1px solid #e2e8f0;border-radius:14px;color:#344054;text-align:left;line-height:1.8}
.gld-fundamental-extra h3{color:#102b55;font-size:1.18rem;line-height:1.35;margin:24px 0 8px}
.gld-fundamental-extra h3:first-child{margin-top:0}
.gld-fundamental-extra p{margin:0 0 14px;line-height:1.8}
.gld-fundamental-extra ul{padding-left:22px;margin:8px 0 16px}
.gld-fundamental-extra li{margin:7px 0;line-height:1.7}
.gld-home-overview .gld-fundamental-extra{margin-top:30px}
#vision .gld-fundamental-extra{margin:24px auto}
@media(max-width:600px){.gld-fundamental-extra{padding:18px;border-radius:10px}.gld-fundamental-extra h3{font-size:1.08rem}}
"""
app.write_text(source, encoding="utf-8")
style_path.write_text(style, encoding="utf-8")
print("Completed GLD homepage and About texts from the fundamental presentation.")
