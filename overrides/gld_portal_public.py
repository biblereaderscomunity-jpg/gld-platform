from pathlib import Path
import re

root = Path('/src/app')
web = root / 'routes/web.php'
source = web.read_text(encoding='utf-8')

# Re-enable the rebuilt public portal, while keeping the dynamic catalogue API
# disabled. All links on this page are fixed, same-origin application paths.
source = re.sub(r"(?m)^\s*Route::view\('/portail',\s*'gld-portal'\)->name\('gld\.portal\.public'\);\s*\n?", "", source)
source = re.sub(r"(?m)^\s*Route::redirect\('/portail',\s*'/'\)->name\('gld\.portal\.temporarily_hidden'\);\s*\n?", "", source)
source = re.sub(r"(?m)^\s*Route::redirect\('/applications',\s*'/'\)->name\('gld\.applications\.temporarily_hidden'\);\s*\n?", "", source)
source = re.sub(r"(?m)^\s*Route::redirect\('/applications',\s*'/portail'\)->name\('gld\.applications\.portal'\);\s*\n?", "", source)
source = re.sub(r"(?s)Route::get\('/api/v1/public/digital-applications', function \(\) \{.*?\n\}\);\s*", "", source)

routes = "\nRoute::view('/espaces-gld', 'gld-spaces')->name('gld.spaces.public');\nRoute::view('/tableau-de-bord-public', 'gld-spaces')->name('gld.dashboard.public');\nRoute::redirect('/tableau-de-bord', '/tableau-de-bord-public')->name('gld.dashboard.public_alias');\nRoute::redirect('/portail', '/espaces-gld')->name('gld.portal.legacy_redirect');\nRoute::redirect('/applications', '/espaces-gld')->name('gld.applications.spaces');\n"
anchor = re.search(r"(?m)^\s*Route::fallback\s*\(", source)
if anchor:
    source = source[:anchor.start()] + routes + source[anchor.start():]
else:
    opening = re.search(r"<\?php\s*", source)
    if not opening:
        raise SystemExit("GLD portal: routes/web.php has no PHP opening tag.")
    source = source[:opening.end()] + routes + source[opening.end():]
web.write_text(source, encoding='utf-8')

view = root / 'resources/views/gld-spaces.blade.php'
view.parent.mkdir(parents=True, exist_ok=True)
view.write_text(r"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="Espaces publics officiels de God's Life Demonstration : informations, formations, missions, projets, ressources et participation.">
<meta name="theme-color" content="#102b55">
<meta property="og:title" content="Espaces GLD — God's Life Demonstration">
<meta property="og:description" content="Les outils et espaces publics au service de l'annonce, de la transformation et de la mission.">
<title>Espaces GLD — God's Life Demonstration</title>
<style>
:root{color-scheme:light;--navy:#102b55;--blue:#1e5aa8;--gold:#e9b949;--ink:#182230;--muted:#596579;--paper:#f4f6fa;--line:#e1e7f0;--white:#fff;--green:#176b50}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.65 system-ui,-apple-system,"Segoe UI",sans-serif}
a{color:inherit}
.wrap{width:min(1140px,calc(100% - 40px));margin-inline:auto}
.skip{position:absolute;left:-9999px;top:auto}.skip:focus{left:12px;top:12px;z-index:20;background:white;padding:10px}
header{background:var(--navy);color:white;border-bottom:4px solid var(--gold)}
.top{min-height:78px;display:flex;align-items:center;justify-content:space-between;gap:20px;padding:14px 0}
.brand{color:white;text-decoration:none;font-weight:900;letter-spacing:.09em;line-height:1.25}
.brand small{display:block;color:#d5e2f3;font-size:.68rem;font-weight:600;letter-spacing:.12em;margin-top:4px}
nav{display:flex;align-items:center;gap:20px;flex-wrap:wrap}
nav a{color:#f5f8fd;text-decoration:none;font-size:.9rem}
nav a:hover,nav a:focus{text-decoration:underline;text-underline-offset:4px}
.hero{background:linear-gradient(118deg,#0c2348 0%,#17477f 65%,#1e5aa8 100%);color:white;padding:76px 0 70px}
.eyebrow{color:#f5d889;font-size:.76rem;font-weight:850;letter-spacing:.19em}
.hero h1{font-size:clamp(2.35rem,5.7vw,4.35rem);line-height:1.08;letter-spacing:-.035em;max-width:850px;margin:16px 0}
.hero p{max-width:760px;color:#e5edf8;font-size:1.08rem;margin:0}
.hero-actions{display:flex;gap:12px;flex-wrap:wrap;margin-top:27px}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:10px 17px;border-radius:9px;background:var(--gold);color:#182b49;text-decoration:none;font-weight:850;border:2px solid var(--gold)}
.btn:hover{filter:brightness(.96)}
.btn.secondary{background:transparent;color:white;border-color:#a9c2e3}
main{padding:48px 0 70px}
.section-head{max-width:790px;margin-bottom:23px}
.section-head h2{color:var(--navy);font-size:clamp(1.55rem,3vw,2.15rem);line-height:1.2;margin:0 0 9px}
.section-head p{color:var(--muted);margin:0}
.apps{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:17px}
.app{display:flex;flex-direction:column;min-width:0;min-height:240px;background:white;border:1px solid var(--line);border-radius:15px;padding:22px;box-shadow:0 5px 18px #102b5508}
.symbol{display:grid;place-items:center;width:46px;height:46px;border-radius:13px;background:#eaf1fb;color:var(--navy);font-size:1.35rem;font-weight:900}
.app h3{color:var(--navy);font-size:1.15rem;margin:14px 0 6px}
.app p{color:var(--muted);font-size:.94rem;margin:0 0 17px}
.app .link{margin-top:auto;align-self:flex-start;color:#174f91;text-decoration:none;font-weight:850}
.app .link:hover{text-decoration:underline;text-underline-offset:4px}
.label{display:inline-flex;align-self:flex-start;margin-top:13px;padding:4px 9px;border-radius:30px;background:#edf3fb;color:#31547e;font-size:.73rem;font-weight:800}
.group{margin-top:48px}
.access{display:grid;grid-template-columns:1fr 1fr;gap:17px}
.access-card{background:white;border:1px solid var(--line);border-radius:14px;padding:22px}
.access-card h3{margin:0 0 7px;color:var(--navy)}
.access-card p{margin:0 0 13px;color:var(--muted)}
.access-card a{color:#174f91;font-weight:850;text-decoration:none}
.access-card a:hover{text-decoration:underline}
.principles{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:15px}
.principle{background:#fff;border:1px solid var(--line);border-radius:13px;padding:19px}
.principle strong{color:var(--navy)}
.principle p{color:var(--muted);font-size:.92rem;margin:7px 0 0}
.statement{margin-top:42px;padding:28px;border-radius:16px;background:#eaf0f8;border:1px solid #d8e3f1}
.statement h2{margin:0 0 7px;color:var(--navy)}
.statement p{margin:0;color:#42536c}
footer{background:#0b1f3d;color:#d8e3f2;padding:25px 0;font-size:.9rem}
.footer-row{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}
footer a{color:white;text-decoration:none}
footer a:hover{text-decoration:underline}
@media(max-width:850px){.apps{grid-template-columns:repeat(2,minmax(0,1fr))}.principles{grid-template-columns:1fr}}
@media(max-width:620px){.wrap{width:min(100% - 30px,1140px)}.top{align-items:flex-start;flex-direction:column;padding:16px 0}.hero{padding:53px 0 48px}.apps,.access{grid-template-columns:1fr}.app{min-height:0}.group{margin-top:38px}main{padding-top:36px}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{transition:none!important}}
</style>
</head>
<body>
<a class="skip" href="#contenu">Aller au contenu</a>
<header>
<div class="wrap top">
<a class="brand" href="/espaces-gld" aria-label="Espaces GLD, accueil">ESPACES GLD<small>GOD'S LIFE DEMONSTRATION</small></a>
<nav aria-label="Navigation principale">
<a href="/">Accueil GLD</a><a href="/info">GLD INFO</a><a href="/formation">Formations</a><a href="/contribuer">Participer</a>
</nav>
</div>
</header>
<section class="hero">
<div class="wrap">
<div class="eyebrow">ANNONCE • TRANSFORMATION • MISSION</div>
<h1>Des outils au service d’une mission commune.</h1>
<p>Bienvenue dans les espaces publics officiels de God's Life Demonstration. Retrouvez les espaces publics pour vous informer, vous former, découvrir les actions de terrain et prendre part à la mission.</p>
<div class="hero-actions">
<a class="btn" href="/info">Découvrir GLD INFO</a>
<a class="btn secondary" href="/contribuer">Exprimer mon intérêt</a>
</div>
</div>
</section>
<main class="wrap" id="contenu">
<section aria-labelledby="public-title">
<div class="section-head">
<h2 id="public-title">Explorer les espaces GLD</h2>
<p>Chaque espace a une fonction précise. Les informations présentées publiquement sont destinées à la consultation ; les contenus sensibles et les outils de gestion restent réservés aux personnes autorisées.</p>
</div>
<div class="apps">
<article class="app"><div class="symbol" aria-hidden="true">i</div><h3>GLD INFO</h3><p>Actualités officielles, annonces, témoignages, événements et nouvelles de la mission.</p><span class="label">Information publique</span><a class="link" href="/info">Consulter GLD INFO →</a></article>
<article class="app"><div class="symbol" aria-hidden="true">✦</div><h3>GLD Formation</h3><p>Découvrez les parcours de formation publiés et les modalités pour manifester votre intérêt.</p><span class="label">Apprentissage & capacitation</span><a class="link" href="/formation">Découvrir les formations →</a></article>
<article class="app"><div class="symbol" aria-hidden="true">◎</div><h3>GLD Missions</h3><p>Suivez les missions rendues publiques, les actions de terrain et les nouvelles communiquées par les équipes.</p><span class="label">Missions & terrain</span><a class="link" href="/missions">Voir les missions publiées →</a></article>
<article class="app"><div class="symbol" aria-hidden="true">▦</div><h3>GLD Projets</h3><p>Découvrez les projets et initiatives publiés, leurs objectifs et les avancées validées pour diffusion.</p><span class="label">Projets & initiatives</span><a class="link" href="/projets">Explorer les projets →</a></article>
<article class="app"><div class="symbol" aria-hidden="true">▤</div><h3>GLD Ressources</h3><p>Accédez aux documents, publications et supports rendus publics après validation.</p><span class="label">Bibliothèque & ressources</span><a class="link" href="/ressources">Consulter les ressources →</a></article>
<article class="app"><div class="symbol" aria-hidden="true">＋</div><h3>Participation GLD</h3><p>Proposez votre engagement, vos compétences, une collaboration ou une initiative à examiner par l’équipe.</p><span class="label">Engagement & collaboration</span><a class="link" href="/contribuer">Proposer ma participation →</a></article>
<article class="app"><div class="symbol" aria-hidden="true">⇄</div><h3>GLD Transfer</h3><p>Consultez les informations relatives aux contributions et transferts. Aucune transaction n’est proposée par ce portail.</p><span class="label">Information uniquement</span><a class="link" href="/transfer">Lire les informations GLD Transfer →</a></article>
</div>
</section>
<section class="group" aria-labelledby="access-title">
<div class="section-head"><h2 id="access-title">Tableau de bord public GLD</h2><p>Tout visiteur peut accéder à cet espace et parcourir librement les rubriques, informations et activités rendues publiques par GLD.</p></div>
<div class="access">
<div class="access-card"><h3>Explorer le tableau de bord</h3><p>Accès public aux actualités, missions, projets, formations, ressources, événements et informations institutionnelles publiées.</p><a href="/tableau-de-bord-public">Ouvrir le tableau de bord public →</a></div>
<div class="access-card"><h3>Confidentialité et sécurité</h3><p>Les données personnelles, dossiers internes, informations financières détaillées et commandes d’administration restent protégés et ne sont jamais exposés dans l’espace public.</p><a href="/info">Consulter les informations publiques GLD →</a></div>
</div>
</section>
<section class="group" aria-labelledby="principles-title">
<div class="section-head"><h2 id="principles-title">Un cadre commun</h2><p>La technologie accompagne la mission ; elle ne remplace ni la validation humaine ni la responsabilité des équipes.</p></div>
<div class="principles">
<div class="principle"><strong>Des contenus vérifiés</strong><p>Les contenus destinés au public doivent être examinés et autorisés avant leur publication.</p></div>
<div class="principle"><strong>Des accès distincts</strong><p>Les espaces publics et les outils internes sont séparés. Les accès réservés nécessitent une autorisation.</p></div>
<div class="principle"><strong>Une mission commune</strong><p>Chaque outil contribue à l’annonce, à la transformation et à la mission de God's Life Demonstration.</p></div>
</div>
</section>
<section class="statement" aria-labelledby="statement-title">
<h2 id="statement-title">Ensemble, faisons avancer la mission.</h2>
<p>ANNONCE • TRANSFORMATION • MISSION — <strong>LIGHT ALWAYS OVERCOMES.</strong></p>
</section>
</main>
<footer><div class="wrap footer-row"><span>© <span id="year"></span> God's Life Demonstration</span><span><a href="/">Accueil GLD</a> · <a href="/info">GLD INFO</a> · <a href="/contribuer">Participer</a></span></div></footer>
<script>document.getElementById('year').textContent=String(new Date().getFullYear());</script>
</body>
</html>
""", encoding='utf-8')

# Fail the build early if the public spaces route/view or any fixed internal destination is missing.
generated_routes = web.read_text(encoding="utf-8")
generated_view = view.read_text(encoding="utf-8")
required_routes = [
    "Route::view('/espaces-gld', 'gld-spaces')->name('gld.spaces.public');",
    "Route::redirect('/portail', '/espaces-gld')->name('gld.portal.legacy_redirect');",
    "Route::redirect('/applications', '/espaces-gld')->name('gld.applications.spaces');",
]
for required in required_routes:
    if generated_routes.count(required) != 1:
        raise SystemExit("GLD spaces verification failed: expected exactly one route: " + required)
fallback = re.search(r"(?m)^\s*Route::fallback\s*\(", generated_routes)
spaces_route = generated_routes.find(required_routes[0])
if fallback and spaces_route > fallback.start():
    raise SystemExit("GLD spaces verification failed: public route is placed after the fallback.")
if not view.is_file() or "<title>Espaces GLD" not in generated_view:
    raise SystemExit("GLD spaces verification failed: generated public view is missing or invalid.")
for destination in ["/", "/info", "/formation", "/missions", "/projets", "/ressources", "/contribuer", "/transfer", "/tableau-de-bord-public"]:
    if f'href="{destination}"' not in generated_view:
        raise SystemExit("GLD spaces verification failed: missing internal destination " + destination)
if re.search(r'''href=["']https?://''', generated_view, flags=re.I):
    raise SystemExit("GLD spaces verification failed: external link found in public view.")

print("GLD public portal rebuilt with fixed same-origin links and no dynamic app catalogue.")
