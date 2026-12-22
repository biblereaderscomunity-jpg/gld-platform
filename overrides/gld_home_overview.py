from pathlib import Path

root = Path("/src/app")
app = root / "resources/js/App.vue"
css = root / "resources/css/app.css"
if not app.is_file() or not css.is_file():
    raise SystemExit("GLD HOME OVERVIEW: central Vue app or stylesheet missing.")

source = app.read_text(encoding="utf-8")
style = css.read_text(encoding="utf-8")
marker = "GLD_HOME_OVERVIEW_V2"
old_marker = "GLD_HOME_OVERVIEW_V1"
if marker in source and marker in style:
    print("GLD homepage overview V2 already installed.")
    raise SystemExit(0)
if marker in source or marker in style or old_marker in source or old_marker in style:
    raise SystemExit("GLD homepage overview has an old or incomplete overlay; refusing duplicate insertion.")

anchor = """<section id="vision" class="intro-section" v-show="activeSection === 'vision'">"""
if source.count(anchor) != 1:
    raise SystemExit("GLD HOME OVERVIEW: expected main About section anchor exactly once.")

block = r"""
<!-- GLD_HOME_OVERVIEW_V2 -->
<section class="gld-home-overview" v-show="activeSection === 'accueil'" aria-labelledby="gld-home-overview-title">
  <div class="gld-home-overview-inner">
    <div class="gld-home-kicker">ANNONCE • TRANSFORMATION • MISSION</div>
    <h2 id="gld-home-overview-title">Manifester la vie de Dieu en chair, par les œuvres de la foi, le service et la transformation des vies et des communautés.</h2>

    <p class="gld-home-intro">God's Life Demonstration (GLD) est une initiative chrétienne engagée à faire connaître Jésus-Christ, à promouvoir les valeurs du Royaume de Dieu et à contribuer à la transformation des vies et des communautés.</p>
    <p class="gld-home-intro">Nous croyons que l'Évangile ne se limite pas à un message annoncé, mais qu'il se manifeste aussi dans les vies transformées, les personnes formées, les communautés accompagnées et les actions concrètes inspirées par la foi.</p>
    <p class="gld-home-intro">À travers l'enseignement biblique, la formation, les missions, les projets, les ressources et la collaboration, GLD œuvre pour une foi vivifiante qui porte du fruit et répond aux besoins de l'expansion du Royaume de Dieu sur la terre.</p>

    <div class="gld-home-vision">
      <h3>Notre vision</h3>
      <p>Voir des vies transformées par la Parole de Dieu et des communautés grandir dans la sainteté et devenir des acteurs de lumière, d'espérance et de changement.</p>
    </div>

    <h3 class="gld-home-section-title">UNE MISSION, PLUSIEURS ENGAGEMENTS</h3>
    <div class="gld-home-pillars">
      <article><span>01</span><h4>Annoncer</h4><p>Partager l'Évangile et rendre la Parole de Dieu accessible au plus grand nombre par divers moyens.</p></article>
      <article><span>02</span><h4>Transformer</h4><p>Encourager la croissance spirituelle, le renouvellement des vies et la mise en pratique de la foi en Jésus.</p></article>
      <article><span>03</span><h4>Former</h4><p>Transmettre la vie de Dieu, inculquer la passion des Saintes Écritures, développer les capacités nécessaires et préparer des personnes au service du Saint-Esprit.</p></article>
      <article><span>04</span><h4>Agir</h4><p>Initier et accompagner des missions, des projets et des actions utiles aux personnes et aux communautés.</p></article>
      <article><span>05</span><h4>Unir</h4><p>Créer des liens, encourager les partenariats et mobiliser les compétences au-delà des frontières.</p></article>
    </div>

    <div class="gld-home-together">
      <h3>UNE ŒUVRE QUI SE CONSTRUIT ENSEMBLE</h3>
      <p>GLD est un espace de vision, d'engagement et de collaboration, ouvert à tous.</p>
      <p>Nous accueillons les personnes, les communautés et les partenaires qui partagent le désir de contribuer à une œuvre porteuse de sens et d'espérance.</p>
      <p>Nous laissons également aux volontaires la possibilité de rejoindre le travail de l'équipe. Ceux en qui naît la soif de Dieu et de son œuvre — le salut des âmes — peuvent ainsi apporter leur contribution selon leurs moyens et leurs compétences.</p>
      <p class="gld-home-callout">Il est donc à noter que vos compétences et vos moyens nous sont utiles pour faire avancer cette œuvre.</p>
    </div>

    <div class="gld-home-actions">
      <a href="#vision" @click.prevent="selectSection('vision')">Découvrir notre identité et notre vision</a>
      <a href="#activites" @click.prevent="selectSection('activites')">Explorer nos activités et nos projets</a>
      <a href="/contribuer">Prendre part à la mission</a>
    </div>
    <div class="gld-home-motto">LIGHT ALWAYS OVERCOMES <span>La lumière triomphe toujours.</span></div>
  </div>
</section>
"""
source = source.replace(anchor, block + "\n" + anchor, 1)
style += r"""

/* GLD_HOME_OVERVIEW_V2 */
.gld-home-overview{background:#f4f6fa;color:#182230;padding:clamp(36px,6vw,78px) 18px}
.gld-home-overview-inner{width:min(1120px,100%);margin:0 auto}
.gld-home-kicker{color:#8b6b27;font-size:.78rem;font-weight:800;letter-spacing:.15em;margin-bottom:14px}
.gld-home-overview h2{max-width:1000px;color:#102b55;font-size:clamp(1.8rem,3.8vw,2.65rem);line-height:1.2;margin:0 0 24px}
.gld-home-intro{max-width:980px;color:#344054;font-size:1.04rem;line-height:1.82;margin:0 0 14px}
.gld-home-vision{max-width:980px;margin:28px 0 34px;padding:22px 24px;background:#fff;border-left:4px solid #e9b949;border-radius:8px}
.gld-home-vision h3{color:#102b55;margin:0 0 8px;font-size:1.2rem}
.gld-home-vision p{color:#344054;line-height:1.75;margin:0}
.gld-home-section-title,.gld-home-together h3{color:#102b55;font-size:clamp(1.25rem,2.5vw,1.7rem);line-height:1.3;margin:34px 0 18px}
.gld-home-pillars{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.gld-home-pillars article{min-width:0;background:#fff;border:1px solid #e3e9f2;border-radius:13px;padding:21px;box-shadow:0 4px 16px rgba(16,43,85,.05)}
.gld-home-pillars article>span{display:inline-block;color:#a17b31;font-size:.78rem;font-weight:800;letter-spacing:.12em;margin-bottom:10px}
.gld-home-pillars h4{color:#102b55;font-size:1.12rem;margin:0 0 8px}
.gld-home-pillars p{color:#475467;line-height:1.7;margin:0}
.gld-home-together{max-width:980px;margin-top:36px}
.gld-home-together h3{margin-top:0}
.gld-home-together p{color:#344054;line-height:1.8;margin:0 0 13px}
.gld-home-together .gld-home-callout{margin-top:18px;padding:17px 20px;background:#eaf0f8;border-radius:9px;color:#102b55;font-weight:700}
.gld-home-actions{display:flex;flex-wrap:wrap;gap:12px;margin-top:28px}
.gld-home-actions a{display:inline-flex;align-items:center;justify-content:center;min-height:46px;padding:11px 18px;border-radius:9px;background:#102b55;color:#fff;text-decoration:none;font-weight:750;text-align:center}
.gld-home-actions a:nth-child(2){background:#1e5aa8}
.gld-home-actions a:nth-child(3){background:#fff;color:#102b55;border:1px solid #cbd5e1}
.gld-home-actions a:focus-visible{outline:3px solid #e9b949;outline-offset:3px}
.gld-home-motto{margin-top:36px;color:#102b55;font-weight:850;letter-spacing:.13em}
.gld-home-motto span{display:block;margin-top:6px;color:#667085;font-size:.92rem;font-weight:500;letter-spacing:0}
@media(max-width:850px){.gld-home-pillars{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:520px){.gld-home-pillars{grid-template-columns:1fr}.gld-home-actions{flex-direction:column}.gld-home-actions a{width:100%}.gld-home-vision{padding:18px}.gld-home-overview{padding-left:15px;padding-right:15px}}
"""
app.write_text(source, encoding="utf-8")
css.write_text(style, encoding="utf-8")
print("Installed the complete user-approved GLD homepage text with five mission commitments and responsive layout.")
