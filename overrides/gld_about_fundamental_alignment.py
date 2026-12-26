from pathlib import Path

root = Path("/src/app")
app = root / "resources/js/App.vue"
if not app.is_file():
    raise SystemExit("GLD ABOUT ALIGNMENT: App.vue missing.")

source = app.read_text(encoding="utf-8")
marker = "GLD_ABOUT_FUNDAMENTAL_ALIGNMENT_V1"
if marker in source:
    print("GLD About fundamental alignment already installed.")
    raise SystemExit(0)

replacements = {
"""<p class="gld-about-lead">God's Life Demonstration (GLD) est une initiative chrétienne consacrée à l'annonce, à la transformation et à la mission. GLD veut mettre la foi en action par le partage de la Parole de Dieu, la formation, le service et des initiatives qui répondent aux besoins des personnes et des communautés.</p>""":
"""<p class="gld-about-lead">GOD’S LIFE DEMONSTRATION (GLD) est un projet missionnaire international né en République démocratique du Congo, avec sa base à Lubumbashi. Il a pour vocation de contribuer à l’annonce de l’Évangile dans le monde entier, à l’implantation et à la consolidation des assemblées chrétiennes, ainsi qu’à la restauration de la foi et de la vie chrétiennes initiales telles qu’elles sont présentées dans la Bible.</p>""",
"""<p>GLD signifie God's Life Demonstration. Le projet porte la conviction que la foi doit aussi se traduire par une vie de témoignage, de service et de responsabilité. Il crée un cadre pour annoncer le message chrétien, encourager la croissance spirituelle et mettre les personnes en relation autour d'actions utiles.</p>""":
"""<p>GLD signifie GOD’S LIFE DEMONSTRATION. Le projet entend développer une structure internationale capable d’organiser, d’accompagner et de soutenir les activités missionnaires dans différentes localités et différents pays, selon les possibilités et les ouvertures qui se présentent. Son champ d’action est le monde entier et ne se limite ni à la RDC, ni au Malawi, ni à une région particulière.</p>""",
"""<p>Voir des personnes et des communautés éclairées par la Parole de Dieu, grandir dans la foi et devenir à leur tour des acteurs de transformation et de service.</p>""":
"""<p>Transformer le monde par la propagation de l’Évangile et contribuer à l’établissement progressif d’un peuple uni dans sa foi, son enseignement, sa manière de vivre et son attachement à Dieu, dont la conversion et la communion avec Dieu manifestent la sainteté et la nature de Dieu.</p>""",
"""<p>Faire avancer la mission en reliant l'annonce de l'Évangile à l'enseignement biblique, à la formation, à l'accompagnement et au service concret. GLD encourage les initiatives et les collaborations qui contribuent à cette mission.</p>""":
"""<p>Annoncer l’Évangile dans le monde entier, gagner des âmes, organiser des campagnes et des croisades d’évangélisation, implanter des assemblées chrétiennes, contribuer à leur consolidation et à leur restauration, et établir progressivement des postes missionnaires afin de rendre possible une présence missionnaire organisée et durable.</p>""",
"""<ul>
      <li>Faire connaître le message de l'Évangile et favoriser l'accès aux ressources bibliques.</li>
      <li>Encourager la transformation spirituelle et une mise en pratique de la foi au quotidien.</li>
      <li>Développer des formations et accompagner les personnes qui souhaitent servir.</li>
      <li>Faire émerger et soutenir des activités, missions et projets adaptés aux réalités des communautés.</li>
      <li>Faciliter les échanges, les partenariats et la collaboration au-delà des frontières.</li>
      <li>Gérer les contributions, les informations et les responsabilités avec sérieux et transparence.</li>
    </ul>""":
"""<ul>
      <li>Évangéliser dans les nations, les villes, les villages et les autres localités.</li>
      <li>Implanter de nouvelles assemblées chrétiennes là où le besoin se présente.</li>
      <li>Consolider et contribuer à restaurer les assemblées chrétiennes existantes.</li>
      <li>Promouvoir le retour à la foi et à la vie chrétiennes initiales telles qu’elles sont présentées dans la Bible.</li>
      <li>Développer progressivement des postes missionnaires dans différentes parties du monde.</li>
      <li>Préparer et accompagner des personnes capables de poursuivre le travail missionnaire dans les localités atteintes.</li>
      <li>Organiser et soutenir les activités missionnaires selon les ouvertures, les besoins et les ressources disponibles.</li>
    </ul>"""
}

for old, new in replacements.items():
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"GLD ABOUT ALIGNMENT: expected one exact source block, found {count}: {old[:90]}")
    source = source.replace(old, new, 1)

source = source.replace(
    '<!-- GLD_ABOUT_CONTENT_IN_MAIN_HOME_V1 -->',
    '<!-- GLD_ABOUT_CONTENT_IN_MAIN_HOME_V1 -->\n<!-- GLD_ABOUT_FUNDAMENTAL_ALIGNMENT_V1 -->',
    1
)
app.write_text(source, encoding="utf-8")
print("GLD About identity, vision, mission and objectives aligned with the fundamental document.")
