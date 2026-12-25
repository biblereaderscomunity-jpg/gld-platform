from pathlib import Path
import re

root = Path("/src/app")
views = [
    "resources/views/gld-portal.blade.php",
    "resources/views/gld-about.blade.php",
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
<a href="/#activites" data-gld-nav="activities">Activités</a>
<a href="/formation" data-gld-nav="training">Formations</a>
<a href="/missions" data-gld-nav="missions">Missions</a>
<a href="/projets" data-gld-nav="projects">Projets</a>
<a href="/ressources" data-gld-nav="resources">Ressources</a>
<a href="/#temoignages" data-gld-nav="testimonials">Témoignages</a>
<a href="/info" data-gld-nav="news">Actualités</a>
<a href="/#contact" data-gld-nav="contact">Contact</a>
<a href="/contribuer" data-gld-nav="participate">Participer</a>
</nav>"""
patch = r"""
<style id="gld-global-navigation-style">
/* One shared navigation below the page header; remove each page-specific duplicate menu. */
header nav{display:none!important}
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
  var hash=window.location.hash.replace(/^#/,"");
  document.querySelectorAll(".gld-global-nav a[data-gld-nav]").forEach(function(link){
   var url;try{url=new URL(link.getAttribute("href"),window.location.origin)}catch(e){return}
   var target=url.pathname.replace(/\/+$/,"")||"/";
   var targetHash=url.hash.replace(/^#/,"");
   var active=target===path && (targetHash ? targetHash===hash : !url.hash);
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
    # Remove legacy public links to the portal and internal-only destinations.
    def remove_internal_link(match):
        tag = match.group(0)
        href = re.search(r"""href=["']([^"']+)["']""", tag, flags=re.I)
        label = re.sub(r"<[^>]+>", " ", tag).lower()
        target = href.group(1).lower() if href else ""
        internal_target = any(token in target for token in ("/dashboard", "/admin", "/collaboration", "/international-reports", "/portail"))
        internal_label = any(token in label for token in ("tableau de bord", "espace sécurisé", "gld collaboration", "rapports internationaux"))
        return "" if internal_target or internal_label else tag
    source = re.sub(r"<a\b[^>]*>.*?</a>", remove_internal_link, source, flags=re.S | re.I)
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
if True:  # GLD_ABOUT_CONTENT_V2: replace the obsolete participation-style page with the real institutional presentation.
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
<section class="hero"><div class="wrap"><div class="eyebrow">IDENTITÉ • VISION • MISSION</div><h1>Qui sommes-nous ?</h1><p>God's Life Demonstration (GLD) est une initiative chrétienne consacrée à l'annonce, à la transformation et à la mission. GLD veut mettre la foi en action par le partage de la Parole de Dieu, la formation, le service et des initiatives qui répondent aux besoins des personnes et des communautés.</p></div></section>
<main class="wrap">
<section class="lead"><h2>Notre identité et notre raison d'être</h2><p>GLD signifie God's Life Demonstration. Le projet porte la conviction que la foi doit aussi se traduire par une vie de témoignage, de service et de responsabilité. Il crée un cadre pour annoncer le message chrétien, encourager la croissance spirituelle et mettre les personnes en relation autour d'actions utiles.</p></section><section class="lead"><h2>Notre vision</h2><p>Voir des personnes et des communautés éclairées par la Parole de Dieu, grandir dans la foi et devenir à leur tour des acteurs de transformation et de service.</p></section>
<div class="grid">
<section class="card"><h2>Notre mission</h2><p>Faire avancer la mission en reliant l'annonce de l'Évangile à l'enseignement biblique, à la formation, à l'accompagnement et au service concret. GLD encourage les initiatives et les collaborations qui contribuent à cette mission.</p></section>
<section class="card"><h2>Nos objectifs</h2><ul><li>Faire connaître le message de l'Évangile et favoriser l'accès aux ressources bibliques.</li><li>Encourager la transformation spirituelle et une mise en pratique de la foi au quotidien.</li><li>Développer des formations et accompagner les personnes qui souhaitent servir.</li><li>Faire émerger et soutenir des activités, missions et projets adaptés aux réalités des communautés.</li><li>Faciliter les échanges, les partenariats et la collaboration au-delà des frontières.</li><li>Gérer les contributions, les informations et les responsabilités avec sérieux et transparence.</li></ul></section>
</div>
<section class="motto">ANNONCE • TRANSFORMATION • MISSION<span>LIGHT ALWAYS OVERCOMES</span></section>
</main><footer><div class="wrap">© <span id="year"></span> God's Life Demonstration</div></footer>
<script>document.getElementById('year').textContent=new Date().getFullYear();</script></body></html>""", encoding="utf-8")

# The about page is created after the first pass; add the shared menu to it as well.
about_source = about_view.read_text(encoding="utf-8")
if "gld-global-nav" not in about_source:
    about_header = re.search(r"</header\s*>", about_source, flags=re.I)
    if not about_header:
        raise SystemExit("GLD about page has no safe navigation insertion point.")
    about_source = about_source[:about_header.end()] + "\n" + navigation + "\n" + patch + about_source[about_header.end():]
    about_view.write_text(about_source, encoding="utf-8")

# Final public-page link guard. Internal collaboration, dashboard and reporting
# remain available in the authenticated dashboard, never in public links.
public_pages = list((root / "resources/views").glob("gld-*.blade.php"))
home_page = root / "resources/views/welcome.blade.php"
if home_page.is_file():
    public_pages.append(home_page)
for page in public_pages:
    html = page.read_text(encoding="utf-8")
    cleaned = re.sub(r"<a\b[^>]*>.*?</a>", remove_internal_link, html, flags=re.S | re.I)
    if cleaned != html:
        page.write_text(cleaned, encoding="utf-8")
    for match in re.finditer(r"<a\b[^>]*>.*?</a>", cleaned, flags=re.S | re.I):
        tag = match.group(0).lower()
        if any(token in tag for token in ("/dashboard", "/admin", "/collaboration", "/international-reports", "/portail", "tableau de bord", "espace sécurisé", "gld collaboration", "rapports internationaux")):
            raise SystemExit("GLD public-link guard failed in " + str(page))

print("Installed GLD about page and unified participation navigation.")

# GLD DESIGN SYSTEM V1 — shared visual tokens and common components.
# Applied additively to every public microsite, the public Vue application,
# the central dashboard and the internal chat. Existing page content is preserved.
design_css = r"""
/* GLD_DESIGN_SYSTEM_V1 */
:root {
  --gld-navy:#102b55;
  --gld-blue:#1e5aa8;
  --gld-gold:#e9b949;
  --gld-gold-soft:#fff7e5;
  --gld-green:#16845b;
  --gld-green-soft:#eaf7f0;
  --gld-purple:#6941a5;
  --gld-purple-soft:#f3edfb;
  --gld-red:#c73535;
  --gld-red-soft:#fff0f0;
  --gld-ink:#182230;
  --gld-muted:#667085;
  --gld-paper:#f4f6fa;
  --gld-surface:#ffffff;
  --gld-line:#e3e9f2;
  --gld-radius:12px;
  --gld-radius-sm:8px;
  --gld-shadow:0 4px 16px rgba(16,43,85,.07);
  --navy:var(--gld-navy);
  --blue:var(--gld-blue);
  --gold:var(--gld-gold);
  --ink:var(--gld-ink);
  --muted:var(--gld-muted);
  --paper:var(--gld-paper);
  --line:var(--gld-line);
}
html{scroll-behavior:smooth}
body{font-family:system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;color:var(--gld-ink)}
h1,h2,h3,h4,h5{color:var(--gld-navy);line-height:1.25;letter-spacing:-.012em}
/* Maintain readable contrast on every dark hero/banner background. */
.hero h1,.hero h2,.hero h3,.hero h4,.hero h5{color:#fff!important}
.hero p,.hero li{color:#edf3fb}
p,li,label,td,th{line-height:1.55}
button,.button,[type=button],[type=submit],[type=reset]{
  border-radius:var(--gld-radius-sm);
  font:inherit;font-weight:650;transition:background-color .16s,border-color .16s,box-shadow .16s,transform .16s;
}
button:focus-visible,a:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible{
  outline:3px solid rgba(233,185,73,.65);outline-offset:2px
}
input:not([type=checkbox]):not([type=radio]),select,textarea{
  border:1px solid #cbd5e1;border-radius:var(--gld-radius-sm);font:inherit;color:var(--gld-ink);
}
input:focus,select:focus,textarea:focus{border-color:var(--gld-blue);box-shadow:0 0 0 3px rgba(30,90,168,.12)}
.card,.panel,.admin-form,.lead,.gld-chat-side,.gld-chat-main{
  border-radius:var(--gld-radius);border-color:var(--gld-line);box-shadow:var(--gld-shadow)
}
table{border-collapse:collapse}
th{color:var(--gld-navy);font-weight:750}
td,th{border-color:var(--gld-line)}
.success,.status-success,.badge-success{color:var(--gld-green)}
.error,.status-error,.badge-danger{color:var(--gld-red)}
.badge-category,.category-badge{color:var(--gld-purple)}
.gld-global-nav{border-bottom-color:var(--gld-line)}
.gld-global-nav a[aria-current=page]{background:var(--gld-navy)!important;color:#fff!important;border-bottom:3px solid var(--gld-gold)}
.gld-brand,.brand{letter-spacing:.02em}
#gldInternalChatLauncher{background:var(--gld-navy)!important;border:2px solid var(--gld-gold)!important}
#gldInternalChatHeader{background:var(--gld-navy)!important;border-bottom:3px solid var(--gld-gold)}
#gldInternalChatSpaces button[aria-pressed=true]{background:var(--gld-navy)!important;border-color:var(--gld-gold)!important}
@media(max-width:700px){
  .card,.panel,.admin-form,.lead{padding:16px}
  table{font-size:.92rem}
}
"""
design_marker = "GLD_DESIGN_SYSTEM_V1"
# Marker checks below make this overlay safe to run repeatedly.
for relative in views:
    page = root / relative
    if not page.is_file():
        continue
    html = page.read_text(encoding="utf-8")
    if design_marker not in html:
        if re.search(r"</head\s*>", html, flags=re.I):
            html = re.sub(r"</head\s*>", lambda m: '<style id="gld-design-system">\n' + design_css + "\n</style>\n" + m.group(0), html, count=1, flags=re.I)
        else:
            html += "\n<style id=\"gld-design-system\">\n" + design_css + "\n</style>\n"
        page.write_text(html, encoding="utf-8")

# Include all GLD public views created by other overlays earlier in the build.
for page in (root / "resources/views").glob("gld-*.blade.php"):
    html = page.read_text(encoding="utf-8")
    if design_marker not in html:
        html = re.sub(r"</head\s*>", lambda m: '<style id="gld-design-system">\n' + design_css + "\n</style>\n" + m.group(0), html, count=1, flags=re.I)
        page.write_text(html, encoding="utf-8")

# The main public Vue site is built from this stylesheet.
public_css = root / "resources/css/app.css"
if public_css.is_file():
    css = public_css.read_text(encoding="utf-8")
    if design_marker not in css:
        public_css.write_text(css + "\n" + design_css + "\n", encoding="utf-8")

# The admin dashboard and its standalone chat share one document.
dashboard = root / "resources/views/dashboard.blade.php"
if dashboard.is_file():
    html = dashboard.read_text(encoding="utf-8")
    if design_marker not in html:
        style_tag = '<style id="gld-design-system">\n' + design_css + "\n</style>\n"
        head = re.search(r"</head\s*>", html, flags=re.I)
        if head:
            html = html[:head.start()] + style_tag + html[head.start():]
        else:
            html = style_tag + html
        dashboard.write_text(html, encoding="utf-8")

print("GLD shared visual design system installed across public pages, dashboard and internal chat.")

