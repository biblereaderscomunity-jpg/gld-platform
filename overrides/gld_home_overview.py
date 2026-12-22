from pathlib import Path

root = Path("/src/app")
app = root / "resources/js/App.vue"
css = root / "resources/css/app.css"
if not app.is_file() or not css.is_file():
    raise SystemExit("GLD HOME OVERVIEW: central Vue app or stylesheet missing.")

source = app.read_text(encoding="utf-8")
style = css.read_text(encoding="utf-8")
marker = "GLD_HOME_OVERVIEW_V1"
if marker in source and marker in style:
    print("GLD homepage overview already installed.")
    raise SystemExit(0)
if marker in source or marker in style:
    raise SystemExit("GLD homepage overview patch is incomplete; refusing duplicate insertion.")

anchor = """<section id="vision" class="intro-section" v-show="activeSection === 'vision'">"""
if source.count(anchor) != 1:
    raise SystemExit("GLD HOME OVERVIEW: expected main About section anchor exactly once.")

block = r"""
<!-- GLD_HOME_OVERVIEW_V1 -->
<section class="gld-home-overview" v-show="activeSection === 'accueil'" aria-labelledby="gld-home-overview-title">
  <div class="gld-home-overview-inner">
    <div class="gld-home-kicker">UNE FOI QUI SE VIT ET SE PARTAGE</div>
    <h2 id="gld-home-overview-title">La foi en action, au service des personnes et des communautés.</h2>
    <p class="gld-home-intro">God's Life Demonstration (GLD) est une initiative chrétienne consacrée à l'annonce, à la transformation et à la mission. Nous relions le partage de la Parole de Dieu, la formation, le service et les initiatives utiles aux besoins des communautés.</p>
    <div class="gld-home-pillars">
      <article><span>01</span><h3>Annoncer</h3><p>Faire connaître l'Évangile et favoriser l'accès aux ressources bibliques.</p></article>
      <article><span>02</span><h3>Former</h3><p>Encourager la croissance spirituelle et accompagner celles et ceux qui souhaitent servir.</p></article>
      <article><span>03</span><h3>Servir</h3><p>Soutenir des activités, missions et projets adaptés aux réalités des communautés.</p></article>
      <article><span>04</span><h3>Collaborer</h3><p>Faciliter les échanges et les partenariats au-delà des frontières.</p></article>
    </div>
    <div class="gld-home-actions">
      <a href="#vision" @click.prevent="selectSection('vision')">Découvrir GLD et sa vision</a>
      <a href="/contribuer">Exprimer mon intérêt</a>
    </div>
  </div>
</section>
"""
source = source.replace(anchor, block + "\n" + anchor, 1)
style += r"""

/* GLD_HOME_OVERVIEW_V1 */
.gld-home-overview{background:#f4f6fa;color:#182230;padding:clamp(34px,6vw,76px) 18px}
.gld-home-overview-inner{width:min(1120px,100%);margin:0 auto}
.gld-home-kicker{color:#8b6b27;font-size:.78rem;font-weight:800;letter-spacing:.15em;margin-bottom:12px}
.gld-home-overview h2{max-width:850px;color:#102b55;font-size:clamp(1.8rem,4vw,2.7rem);line-height:1.18;margin:0 0 16px}
.gld-home-intro{max-width:900px;color:#344054;font-size:1.08rem;line-height:1.8;margin:0 0 28px}
.gld-home-pillars{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}
.gld-home-pillars article{min-width:0;background:#fff;border:1px solid #e3e9f2;border-radius:13px;padding:20px;box-shadow:0 4px 16px rgba(16,43,85,.05)}
.gld-home-pillars article>span{display:inline-block;color:#a17b31;font-size:.78rem;font-weight:800;letter-spacing:.12em;margin-bottom:10px}
.gld-home-pillars h3{color:#102b55;font-size:1.12rem;margin:0 0 8px}
.gld-home-pillars p{color:#475467;line-height:1.65;margin:0}
.gld-home-actions{display:flex;flex-wrap:wrap;gap:12px;margin-top:26px}
.gld-home-actions a{display:inline-flex;align-items:center;justify-content:center;min-height:46px;padding:11px 18px;border-radius:9px;background:#102b55;color:#fff;text-decoration:none;font-weight:750}
.gld-home-actions a+ a{background:#fff;color:#102b55;border:1px solid #cbd5e1}
.gld-home-actions a:focus-visible{outline:3px solid #e9b949;outline-offset:3px}
@media(max-width:850px){.gld-home-pillars{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:520px){.gld-home-pillars{grid-template-columns:1fr}.gld-home-actions{flex-direction:column}.gld-home-actions a{width:100%}}
"""
app.write_text(source, encoding="utf-8")
css.write_text(style, encoding="utf-8")
print("Added a responsive institutional overview and four mission pillars to the central GLD homepage.")
