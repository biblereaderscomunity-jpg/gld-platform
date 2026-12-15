from pathlib import Path
import re

root = Path("/src/app")
routes = root / "routes/web.php"
if not routes.exists():
    raise SystemExit("GLD INFO: routes/web.php not found.")
source = routes.read_text(encoding="utf-8")
route = "\\n\\n// GLD INFO — public information application\\n\\\\Illuminate\\\\Support\\\\Facades\\\\Route::view('/info', 'gld-info')->name('gld.info');\\n"
if "name('gld.info')" not in source:
    routes.write_text(source.rstrip() + route, encoding="utf-8")

view = root / "resources/views/gld-info.blade.php"
view.parent.mkdir(parents=True, exist_ok=True)
html = r"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="GLD INFO — Rester informé des actualités, missions et témoignages de God's Life Demonstration.">
<meta name="theme-color" content="#102b55">
<title>GLD INFO — RESTER INFORMÉ</title>
<style>
:root{--navy:#102b55;--blue:#1e5aa8;--gold:#e9b949;--ink:#182230;--muted:#667085;--paper:#f5f7fb;--line:#e4e9f1}
*{box-sizing:border-box}body{margin:0;font-family:Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--ink);background:var(--paper);line-height:1.6}
a{color:inherit}.wrap{width:min(1120px,calc(100% - 36px));margin:auto}
header{background:var(--navy);color:#fff;border-bottom:4px solid var(--gold)}
.top{display:flex;align-items:center;justify-content:space-between;gap:20px;padding:18px 0}.brand{font-weight:850;letter-spacing:.06em;font-size:1.35rem}.brand small{display:block;font-size:.72rem;font-weight:500;letter-spacing:.16em;color:#d9e5f6}
nav{display:flex;gap:20px;flex-wrap:wrap;font-size:.92rem}nav a{text-decoration:none;color:#edf3fb}
.hero{background:linear-gradient(120deg,#102b55,#1e5aa8);color:#fff;padding:76px 0 72px}
.kicker{color:#f5d889;font-size:.78rem;letter-spacing:.18em;font-weight:800}.hero h1{font-size:clamp(2.4rem,6vw,4.5rem);line-height:1.04;max-width:760px;margin:14px 0}.hero p{font-size:1.12rem;max-width:680px;color:#e4edfa}
.hero-actions{display:flex;gap:12px;flex-wrap:wrap;margin-top:28px}.btn{display:inline-flex;align-items:center;justify-content:center;padding:12px 18px;border-radius:8px;text-decoration:none;font-weight:750;background:var(--gold);color:#172b48}.btn.alt{background:transparent;color:#fff;border:1px solid #b9cbe2}
main{padding:44px 0 64px}.section-head{display:flex;justify-content:space-between;align-items:end;gap:16px;margin-bottom:20px}.section-head h2{margin:0;color:var(--navy);font-size:1.65rem}.section-head p{margin:4px 0 0;color:var(--muted)}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}.card{background:#fff;border:1px solid var(--line);border-radius:14px;padding:22px;box-shadow:0 4px 16px #102b5508;min-width:0}.card .symbol{font-size:1.5rem}.card h3{color:var(--navy);margin:10px 0 6px}.card p{margin:0;color:var(--muted)}
.notice{margin:26px 0;background:#fff;border:1px dashed #b8c7dc;border-radius:12px;padding:20px;color:var(--muted)}
footer{background:#0b1f3d;color:#d8e3f2;padding:28px 0;font-size:.9rem}footer a{color:#fff}
@media(max-width:760px){.top{align-items:flex-start;flex-direction:column}.grid{grid-template-columns:1fr}.hero{padding:54px 0}.section-head{display:block}}
</style>
</head>
<body>
<header><div class="wrap top"><a class="brand" href="/info" style="text-decoration:none">GLD INFO<small>GOD'S LIFE DEMONSTRATION</small></a><nav aria-label="Navigation principale"><a href="#actualites">Actualités</a><a href="#missions">Missions</a><a href="#temoignages">Témoignages</a><a href="#evenements">Événements</a><a href="#apropos">À propos</a></nav></div></header>
<section class="hero"><div class="wrap"><div class="kicker">ANNONCE • TRANSFORMATION • MISSION</div><h1>GLD INFO — RESTER INFORMÉ</h1><p>Suivez les nouvelles, les initiatives, les témoignages et les activités de God's Life Demonstration à travers les pays.</p><div class="hero-actions"><a class="btn" href="#actualites">Découvrir les actualités</a><a class="btn alt" href="/welcome">Découvrir GLD</a></div></div></section>
<main class="wrap">
<section id="actualites"><div class="section-head"><div><h2>Actualités GLD</h2><p>Les informations officielles de la mission.</p></div></div><div class="notice">Les actualités validées par l'équipe GLD seront présentées dans cet espace. Les publications seront mises en ligne après leur validation éditoriale.</div></section>
<section id="missions" style="margin-top:42px"><div class="section-head"><div><h2>La mission dans les pays</h2><p>Suivez les actions et les nouvelles des équipes sur le terrain.</p></div></div><div class="grid"><article class="card"><div class="symbol">🌍</div><h3>Actions de terrain</h3><p>Initiatives, rencontres et activités des équipes GLD.</p></article><article class="card"><div class="symbol">🤝</div><h3>Partenariats</h3><p>Informations sur les collaborations et les projets communs.</p></article><article class="card"><div class="symbol">📍</div><h3>Actualités par pays</h3><p>Un espace organisé pour retrouver les nouvelles de chaque pays.</p></article></div></section>
<section id="temoignages" style="margin-top:42px"><div class="section-head"><div><h2>Témoignages et transformations</h2><p>Des récits partagés avec l'accord des personnes concernées.</p></div></div><div class="notice">Les témoignages autorisés à la publication seront affichés ici.</div></section>
<section id="evenements" style="margin-top:42px"><div class="section-head"><div><h2>Événements et programmes</h2><p>Restez au courant des rendez-vous et activités à venir.</p></div></div><div class="notice">Le calendrier public des événements GLD sera disponible ici.</div></section>
<section id="apropos" style="margin-top:42px"><div class="section-head"><div><h2>À propos de GLD</h2><p>LIGHT ALWAYS OVERCOMES.</p></div></div><div class="card"><p>God's Life Demonstration œuvre autour de l'annonce, de la transformation et de la mission. Cette plateforme publique a pour vocation de rendre les informations officielles accessibles et faciles à partager.</p></div></section>
</main>
<footer><div class="wrap">© <span id="year"></span> God's Life Demonstration · GLD INFO — RESTER INFORMÉ · <a href="/welcome">Site GLD</a></div></footer>
<script>document.getElementById('year').textContent=new Date().getFullYear();</script>
</body></html>
"""
view.write_text(html, encoding="utf-8")
print("GLD INFO public page and /info route installed.")
