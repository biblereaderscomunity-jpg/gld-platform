from pathlib import Path

root = Path("/src/app")
app = root / "resources/js/App.vue"
css = root / "resources/css/app.css"
if not app.is_file() or not css.is_file():
    raise SystemExit("GLD ABOUT HOME: central Vue application or stylesheet missing.")

source = app.read_text(encoding="utf-8")
style = css.read_text(encoding="utf-8")
marker = "GLD_ABOUT_CONTENT_IN_MAIN_HOME_V1"
if marker in source and marker in style:
    print("GLD About content already present in the main home page.")
    raise SystemExit(0)
if marker in source or marker in style:
    raise SystemExit("GLD About home patch is incomplete; refusing duplicate insertion.")

anchor = '<section id="vision" class="intro-section" v-show="activeSection === \'vision\'">'
if source.count(anchor) != 1:
    raise SystemExit("GLD ABOUT HOME: the main site's À propos section was not found exactly once.")

content = r"""
<!-- GLD_ABOUT_CONTENT_IN_MAIN_HOME_V1 -->
<div class="gld-about-main">
  <div class="gld-about-eyebrow">IDENTITÉ • VISION • MISSION</div>
  <h2>Qui sommes-nous ?</h2>
  <p class="gld-about-lead">God's Life Demonstration (GLD) est une initiative chrétienne consacrée à l'annonce, à la transformation et à la mission. GLD veut mettre la foi en action par le partage de la Parole de Dieu, la formation, le service et des initiatives qui répondent aux besoins des personnes et des communautés.</p>
  <section class="gld-about-identity">
    <h3>Notre identité et notre raison d'être</h3>
    <p>GLD signifie God's Life Demonstration. Le projet porte la conviction que la foi doit aussi se traduire par une vie de témoignage, de service et de responsabilité. Il crée un cadre pour annoncer le message chrétien, encourager la croissance spirituelle et mettre les personnes en relation autour d'actions utiles.</p>
  </section>
  <div class="gld-about-columns">
    <section class="gld-about-card">
      <h3>Notre vision</h3>
      <p>Voir des personnes et des communautés éclairées par la Parole de Dieu, grandir dans la foi et devenir à leur tour des acteurs de transformation et de service.</p>
    </section>
    <section class="gld-about-card">
      <h3>Notre mission</h3>
      <p>Faire avancer la mission en reliant l'annonce de l'Évangile à l'enseignement biblique, à la formation, à l'accompagnement et au service concret. GLD encourage les initiatives et les collaborations qui contribuent à cette mission.</p>
    </section>
  </div>
  <section class="gld-about-goals">
    <h3>Nos objectifs</h3>
    <ul>
      <li>Faire connaître le message de l'Évangile et favoriser l'accès aux ressources bibliques.</li>
      <li>Encourager la transformation spirituelle et une mise en pratique de la foi au quotidien.</li>
      <li>Développer des formations et accompagner les personnes qui souhaitent servir.</li>
      <li>Faire émerger et soutenir des activités, missions et projets adaptés aux réalités des communautés.</li>
      <li>Faciliter les échanges, les partenariats et la collaboration au-delà des frontières.</li>
      <li>Gérer les contributions, les informations et les responsabilités avec sérieux et transparence.</li>
    </ul>
  </section>
  <div class="gld-about-motto">ANNONCE • TRANSFORMATION • MISSION<span>LIGHT ALWAYS OVERCOMES</span></div>
</div>
"""
source = source.replace(anchor, anchor + "\n" + content, 1)
style += r"""

/* GLD_ABOUT_CONTENT_IN_MAIN_HOME_V1 */
#vision .gld-about-main{width:min(1080px,calc(100% - 36px));margin:0 auto;padding:clamp(24px,5vw,56px) 0;color:#182230;text-align:left}
#vision>.gld-about-main~*{display:none!important}
#vision>.gld-about-main{display:block!important}
#vision .gld-about-eyebrow{color:#8b6b27;font-size:.78rem;font-weight:800;letter-spacing:.16em;margin-bottom:12px}
#vision .gld-about-main>h2{color:#102b55;font-size:clamp(2rem,4vw,3rem);line-height:1.15;margin:0 0 16px}
#vision .gld-about-lead{max-width:900px;color:#344054;font-size:1.12rem;line-height:1.75;margin:0 0 26px}
#vision .gld-about-identity,#vision .gld-about-card,#vision .gld-about-goals{background:#fff;border:1px solid #e3e9f2;border-radius:14px;padding:clamp(18px,3vw,28px);box-shadow:0 4px 16px rgba(16,43,85,.06)}
#vision .gld-about-main h3{color:#102b55;font-size:1.25rem;margin:0 0 10px}
#vision .gld-about-main p,#vision .gld-about-main li{color:#344054;line-height:1.75}
#vision .gld-about-identity{margin-bottom:18px}
#vision .gld-about-columns{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;margin-bottom:18px}
#vision .gld-about-card p{margin-bottom:0}
#vision .gld-about-goals ul{padding-left:22px;margin-bottom:0}
#vision .gld-about-goals li{margin:8px 0}
#vision .gld-about-motto{margin-top:22px;padding:22px;border-radius:12px;background:#102b55;color:#fff;font-weight:800;letter-spacing:.08em;text-align:center}
#vision .gld-about-motto span{display:block;color:#f5d889;font-size:.86rem;margin-top:6px}
@media(max-width:700px){#vision .gld-about-columns{grid-template-columns:1fr}#vision .gld-about-main{width:calc(100% - 28px)}}
"""
app.write_text(source, encoding="utf-8")
css.write_text(style, encoding="utf-8")
print("Inserted the full institutional presentation into the À propos section of the central homepage.")
