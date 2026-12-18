from pathlib import Path
import re

root = Path("/src/app")
views = [
    "resources/views/gld-portal.blade.php",
    "resources/views/gld-about.blade.php",
    "resources/views/welcome.blade.php",
    "resources/views/gld-info.blade.php",
    "resources/views/gld-training.blade.php",
    "resources/views/gld-contributions.blade.php",
    "resources/views/gld-transfer.blade.php",
    "resources/views/gld-missions.blade.php",
    "resources/views/gld-projects.blade.php",
    "resources/views/gld-resources.blade.php",
]
navigation = """<nav class="gld-global-nav" aria-label="Navigation générale GLD">
<a href="/" data-gld-nav="home">Accueil</a>
<a href="/a-propos" data-gld-nav="about">À propos</a>
<a href="/portail" data-gld-nav="portal">Portail</a>
<a href="/info" data-gld-nav="info">GLD INFO</a>
<a href="/formation" data-gld-nav="training">Formation</a>
<a href="/missions" data-gld-nav="missions">Missions</a>
<a href="/projets" data-gld-nav="projects">Projets</a>
<a href="/ressources" data-gld-nav="resources">Ressources</a>
<details class="gld-nav-menu">
<summary>Participer</summary>
<div class="gld-nav-submenu">
<a href="/contribuer#proposer">Proposer une idée / s’engager</a>
<a href="/contribuer#contribution-financiere">Participer financièrement</a>
<a href="/transfer">Applications de transfert</a>
<a href="/transfer#applications">Prestataires et applications</a>
</div>
</details>
</nav>"""
patch = r"""
<style id="gld-global-navigation-style">
.gld-global-nav{display:flex;flex-wrap:wrap;align-items:center;gap:6px 9px;padding:10px max(18px,calc((100% - 1120px)/2));background:#fff;border-bottom:1px solid #e4e9f1}
.gld-global-nav a{display:inline-flex;align-items:center;min-height:40px;padding:7px 10px;border-radius:7px;color:#52606d;background:transparent;text-decoration:none;font-size:.9rem;touch-action:manipulation}
.gld-global-nav a[aria-current="page"]{color:#fff!important;background:#b69a58!important;box-shadow:0 2px 8px rgba(15,38,59,.14)}
.gld-global-nav a:focus-visible,.gld-nav-menu summary:focus-visible{outline:3px solid #b69a58;outline-offset:2px}
.gld-nav-menu{position:relative}
.gld-nav-menu summary{display:inline-flex;align-items:center;min-height:40px;padding:7px 10px;border-radius:7px;color:#52606d;font-size:.9rem;cursor:pointer;list-style:none;touch-action:manipulation}
.gld-nav-menu summary::-webkit-details-marker{display:none}
.gld-nav-menu summary:after{content:"▾";margin-left:7px;font-size:.75em}
.gld-nav-submenu{position:absolute;z-index:1000;top:calc(100% + 5px);left:0;min-width:235px;padding:7px;background:#fff;border:1px solid #e4e9f1;border-radius:10px;box-shadow:0 12px 28px rgba(15,38,59,.16);display:grid;gap:3px}
.gld-nav-submenu a{display:block;min-height:40px;padding:9px 11px;color:#344054;border-radius:7px;text-decoration:none;font-size:.88rem}
.gld-nav-submenu a:hover,.gld-nav-submenu a:focus-visible{background:#f5f7fa;color:#102b55}
@media(max-width:760px){.gld-global-nav{gap:4px 5px;padding:8px 12px}.gld-global-nav a,.gld-nav-menu summary{min-height:44px;padding:7px 8px;font-size:13px}.gld-nav-submenu{position:static;min-width:0;box-shadow:none;margin-top:4px}.gld-nav-menu{flex-basis:100%}}
</style>
<script id="gld-global-navigation-script">
(function(){
 "use strict";
 function update(){
  var path=window.location.pathname.replace(/\/+$/,"")||"/";
  document.querySelectorAll(".gld-global-nav a[data-gld-nav]").forEach(function(link){
   var url;try{url=new URL(link.getAttribute("href"),window.location.origin)}catch(e){return}
   var target=url.pathname.replace(/\/+$/,"")||"/";
   var active=target===path;
   link.classList.toggle("gld-nav-active",active);
   if(active)link.setAttribute("aria-current","page");else link.removeAttribute("aria-current");
  });
 }
 if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",update);else update();
 window.addEventListener("pageshow",update);
})();
</script>
"""
for relative in views:
    path = root / relative
    if not path.is_file():
        continue
    source = path.read_text(encoding="utf-8")
    if "gld-global-nav" not in source:
        header_end = re.search(r"</header\s*>", source, flags=re.I)
        if not header_end:
            body_end = re.search(r"<body\b[^>]*>", source, flags=re.I)
            if not body_end:
                raise SystemExit(f"GLD global navigation: no safe insertion point in {relative}")
            insertion = body_end.end()
        else:
            insertion = header_end.end()
        source = source[:insertion] + "\n" + navigation + "\n" + patch + source[insertion:]
    path.write_text(source, encoding="utf-8")
# GLD ABOUT — short public presentation and objectives
web_routes = root / "routes/web.php"
routes_source = web_routes.read_text(encoding="utf-8")
about_route = "Route::view('/a-propos', 'gld-about')->name('gld.about');"
if about_route not in routes_source:
    web_routes.write_text(routes_source.rstrip() + "\n\n" + about_route + "\n", encoding="utf-8")
about_view = root / "resources/views/gld-about.blade.php"
about_view.parent.mkdir(parents=True, exist_ok=True)
if not about_view.exists():
    about_view.write_text(r"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="À propos de God's Life Demonstration : vision, mission et objectifs.">
<meta name="theme-color" content="#102b55"><title>À propos — God's Life Demonstration</title>
<style>
:root{--navy:#102b55;--blue:#1e5aa8;--gold:#e9b949;--ink:#182230;--muted:#667085;--paper:#f4f6fa;--line:#e3e9f2}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.65 system-ui,-apple-system,"Segoe UI",sans-serif}.wrap{width:min(1080px,calc(100% - 36px));margin:auto}
header{background:var(--navy);color:#fff;border-bottom:4px solid var(--gold)}.top{padding:18px 0}.brand{color:#fff;text-decoration:none;font-weight:850;letter-spacing:.07em}.brand small{display:block;color:#d7e4f5;font-size:.7rem;letter-spacing:.14em}
.hero{background:linear-gradient(120deg,#102b55,#1e5aa8);color:#fff;padding:66px 0}.eyebrow{color:#f5d889;font-size:.78rem;font-weight:800;letter-spacing:.18em}.hero h1{font-size:clamp(2.4rem,6vw,4rem);line-height:1.08;margin:13px 0}.hero p{max-width:760px;color:#e4edfa;font-size:1.1rem}
main{padding:42px 0 64px}.lead,.card{background:#fff;border:1px solid var(--line);border-radius:14px;padding:24px}.lead{margin-bottom:20px}.lead h2,.card h2{margin-top:0;color:var(--navy)}.lead p,.card p,.card li{color:var(--muted)}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}.card ul{padding-left:21px}.motto{margin-top:24px;background:#102b55;color:#fff;border-radius:13px;padding:22px;font-weight:800;letter-spacing:.08em}.motto span{display:block;color:#f5d889;font-size:.85rem;margin-top:6px}
footer{background:#0b1f3d;color:#d8e3f2;padding:22px 0;font-size:.9rem}
@media(max-width:720px){.hero{padding:48px 0}.grid{grid-template-columns:1fr}}
</style></head><body>
<header><div class="wrap top"><a class="brand" href="/">GOD'S LIFE DEMONSTRATION<small>ANNONCE • TRANSFORMATION • MISSION</small></a></div></header>
<section class="hero"><div class="wrap"><div class="eyebrow">QUI SOMMES-NOUS ?</div><h1>À propos de GLD</h1><p>God's Life Demonstration (GLD) est une initiative chrétienne tournée vers l'annonce de l'Évangile, la transformation des vies et le service de la mission, au sein des communautés et au-delà des frontières.</p></div></section>
<main class="wrap">
<section class="lead"><h2>Notre vision</h2><p>Voir la lumière de la Parole de Dieu se manifester dans les vies, les familles et les communautés, et encourager chacun à devenir un témoin actif de cette transformation.</p></section>
<div class="grid">
<section class="card"><h2>Notre mission</h2><p>Faire avancer la mission à travers l'annonce, l'enseignement biblique, l'accompagnement, la formation et des actions concrètes adaptées aux réalités locales.</p></section>
<section class="card"><h2>Nos objectifs</h2><ul><li>Partager le message de l'Évangile et les enseignements bibliques.</li><li>Encourager la transformation spirituelle et personnelle.</li><li>Former et accompagner des personnes engagées dans la mission.</li><li>Développer des missions, projets et collaborations entre pays.</li><li>Mobiliser les compétences et les ressources avec responsabilité et transparence.</li></ul></section>
</div>
<section class="motto">ANNONCE • TRANSFORMATION • MISSION<span>LIGHT ALWAYS OVERCOMES</span></section>
</main><footer><div class="wrap">© <span id="year"></span> God's Life Demonstration</div></footer>
<script>document.getElementById('year').textContent=new Date().getFullYear();</script></body></html>""", encoding="utf-8")

# The about page is created after the first pass; add the shared menu to it as well.
about_source = about_view.read_text(encoding="utf-8")
if "gld-global-nav" not in about_source:
    about_header = re.search(r"</header\\s*>", about_source, flags=re.I)
    if not about_header:
        raise SystemExit("GLD about page has no safe navigation insertion point.")
    about_source = about_source[:about_header.end()] + "\\n" + navigation + "\\n" + patch + about_source[about_header.end():]
    about_view.write_text(about_source, encoding="utf-8")

print("Installed GLD about page and unified participation navigation.")
