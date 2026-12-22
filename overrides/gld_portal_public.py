from pathlib import Path
import re

root = Path('/src/app')
web = root / 'routes/web.php'
source = web.read_text(encoding='utf-8')

# Register public pages before any catch-all/fallback route. The earlier
# append-only patch could leave a route unreachable or outside PHP after ?>.
portal_route = "Route::view('/portail', 'gld-portal')->name('gld.portal.public');"
applications_alias = "Route::redirect('/applications', '/portail')->name('gld.applications.portal');"
public_api_route = r"""Route::get('/api/v1/public/digital-applications', function () {
    $applications = \\App\\Models\\DigitalApplication::query()
        ->where('status', 'published')
        ->where('access_type', 'public')
        ->whereIn('launch_mode', ['internal', 'external'])
        ->orderBy('sort_order')
        ->get(['slug', 'name', 'description', 'category', 'access_type', 'launch_mode', 'launch_url', 'is_featured']);
    return response()->json(['data' => $applications]);
});"""

# Remove only the exact route declarations owned by this overlay, including
# any copy that may have been appended after a closing PHP tag.
source = re.sub(r"(?m)^\\s*Route::view\\('/portail',\\s*'gld-portal'\\)->name\\('gld\\.portal\\.public'\\);\\s*\\n?", "", source)
source = re.sub(r"(?m)^\\s*Route::redirect\\('/applications',\\s*'/portail'\\)->name\\('gld\\.applications\\.portal'\\);\\s*\\n?", "", source)
source = re.sub(r"(?s)Route::get\\('/api/v1/public/digital-applications', function \\(\\) \\{.*?\\n\\}\\);\\s*", "", source)

# Insert before the first fallback/catch-all route, otherwise immediately after
# the PHP opening tag. Never append after a closing PHP tag.
routes = "\\n" + portal_route + "\\n" + applications_alias + "\\n\\n" + public_api_route + "\\n"
anchor = re.search(r"(?m)^\\s*Route::fallback\\s*\\(", source)
if anchor:
    source = source[:anchor.start()] + routes + source[anchor.start():]
else:
    opening = re.search(r"<\\?php\\s*", source)
    if not opening:
        raise SystemExit("GLD portal: routes/web.php has no PHP opening tag.")
    source = source[:opening.end()] + routes + source[opening.end():]
web.write_text(source, encoding='utf-8')

view = root / 'resources/views/gld-portal.blade.php'
view.parent.mkdir(parents=True, exist_ok=True)
view.write_text(r"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="Portail GLD — applications et services numériques de God's Life Demonstration."><meta name="theme-color" content="#102b55"><title>Portail GLD</title>
<style>
:root{--n:#102b55;--b:#1e5aa8;--g:#e9b949;--m:#667085;--p:#f4f6fa;--l:#e4e9f1}*{box-sizing:border-box}body{margin:0;background:var(--p);color:#182230;font:16px/1.6 system-ui,sans-serif}.wrap{width:min(1100px,calc(100% - 36px));margin:auto}header{background:var(--n);color:white;border-bottom:4px solid var(--g)}.top{display:flex;justify-content:space-between;align-items:center;gap:18px;padding:17px 0}.brand{font-weight:850;letter-spacing:.08em;color:white;text-decoration:none}.brand small{display:block;font-size:.68rem;color:#d7e4f5}nav{display:flex;gap:18px;flex-wrap:wrap}nav a{color:white;text-decoration:none}.hero{background:linear-gradient(120deg,var(--n),var(--b));color:white;padding:64px 0}.hero h1{font-size:clamp(2.3rem,6vw,4rem);line-height:1.1;max-width:780px;margin:14px 0}.hero p{max-width:700px;color:#e4edfa}.kicker{color:#f5d889;font-size:.78rem;letter-spacing:.18em;font-weight:800}main{padding:42px 0 65px}.intro{max-width:780px;margin-bottom:24px}.intro h2,.section-title{color:var(--n)}.muted{color:var(--m)}.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}.app{background:white;border:1px solid var(--l);border-radius:15px;padding:22px;display:flex;flex-direction:column;min-height:230px}.ico{width:44px;height:44px;border-radius:12px;background:#eaf1fb;color:var(--n);display:grid;place-items:center;font-size:1.4rem}.app h3{color:var(--n);margin:13px 0 6px}.app p{color:var(--m);margin:0 0 14px}.meta{font-size:.8rem;color:#52627a;margin-bottom:14px}.btn{margin-top:auto;align-self:flex-start;padding:10px 15px;border-radius:8px;background:var(--g);color:#172b48;text-decoration:none;font-weight:800}.notice{background:white;border:1px dashed #b8c7dc;border-radius:12px;padding:18px;color:var(--m);grid-column:1/-1}.principles{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.principle{padding:17px;background:white;border:1px solid var(--l);border-radius:12px}.principle strong{color:var(--n)}footer{background:#0b1f3d;color:#d8e3f2;padding:24px 0}footer a{color:white}@media(max-width:760px){.top{align-items:flex-start;flex-direction:column}.grid,.principles{grid-template-columns:1fr}.hero{padding:46px 0}}
</style></head><body>
<header><div class="wrap top"><a class="brand" href="/portail">PORTAIL GLD<small>GOD'S LIFE DEMONSTRATION</small></a><nav aria-label="Navigation principale"><a href="/">Accueil GLD</a><a href="/info">GLD INFO</a><a href="/formation">GLD Formation</a></nav></div></header>
<section class="hero"><div class="wrap"><div class="kicker">ANNONCE • TRANSFORMATION • MISSION</div><h1>Un portail. Des outils pour faire avancer la mission.</h1><p>Retrouvez au même endroit les applications et services numériques de God's Life Demonstration. Chaque outil possède sa fonction et ses propres conditions d'accès.</p></div></section>
<main class="wrap"><section><div class="intro"><h2>Applications GLD</h2><p class="muted">Choisissez l'application dont vous avez besoin. Les outils disponibles s'ouvrent séparément ; les applications en préparation ne sont pas présentées comme opérationnelles.</p></div><div class="grid">
<article class="app"><div class="ico">ℹ</div><h3>GLD INFO</h3><p>Actualités, missions, témoignages, activités et informations publiques de la mission.</p><div class="meta">Accès public · Informations</div><a class="btn" href="/info">Ouvrir GLD INFO</a></article>
<article class="app"><div class="ico">✦</div><h3>GLD Formation</h3><p>Découvrez les formations publiées et envoyez une demande d'inscription.</p><div class="meta">Accès public · Formation</div><a class="btn" href="/formation">Ouvrir GLD Formation</a></article>
</div></section><section><h2 class="section-title">Autres applications publiées</h2><div id="apps" class="grid"><div class="notice">Chargement du catalogue officiel…</div></div></section>
<section><h2 class="section-title">Un cadre commun</h2><div class="principles"><div class="principle"><strong>Un accès clair</strong><p class="muted">Chaque application indique sa fonction et ses conditions d'accès.</p></div><div class="principle"><strong>Des données protégées</strong><p class="muted">Les espaces privés et les actions sensibles restent protégés.</p></div><div class="principle"><strong>Une mission commune</strong><p class="muted">Les outils servent l'annonce, la transformation et la mission.</p></div></div></section></main>
<footer><div class="wrap">© <span id="year"></span> God's Life Demonstration · LIGHT ALWAYS OVERCOMES · <a href="/">Accueil GLD</a></div></footer>
<script>
(function(){const host=document.getElementById('apps');document.getElementById('year').textContent=new Date().getFullYear();const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));function safe(x){let v=String(x.launch_url||'').trim();if(v.startsWith('/')&&!v.startsWith('//'))return v;try{let u=new URL(v);if(u.protocol==='https:'||u.protocol==='http:')return u.href}catch(e){}return '';}async function load(){try{let r=await fetch('/api/v1/public/digital-applications',{headers:{Accept:'application/json'}});if(!r.ok)throw Error('HTTP '+r.status);let d=await r.json(),a=Array.isArray(d.data)?d.data:(Array.isArray(d)?d:[]);a=a.filter(x=>x&&!['gld-info','gld-formation'].includes(String(x.slug||'').toLowerCase())&&!['gld info','gld formation'].includes(String(x.name||'').trim().toLowerCase()));if(!a.length){host.innerHTML='<div class="notice">Les autres applications seront ajoutées ici dès leur publication officielle dans le tableau de bord GLD.</div>';return;}host.innerHTML=a.map(x=>{let u=safe(x),staff=String(x.access_type||'').toLowerCase()==='staff',access=staff?'Accès réservé · Connexion requise':'Accès public',link=u?'<a class="btn" href="'+esc(u)+'"'+(/^https?:\/\//i.test(u)?' target="_blank" rel="noopener noreferrer"':'')+'>'+(staff?'Accéder à l’espace sécurisé':'Ouvrir l’application')+'</a>':'<span class="meta">Lien de lancement non communiqué</span>';return '<article class="app"><div class="ico">◆</div><h3>'+esc(x.name||'Application GLD')+'</h3><p>'+esc(x.description||'Application officielle GLD.')+'</p><div class="meta">'+esc(x.category||'Application')+' · '+esc(access)+'</div>'+link+'</article>';}).join('');}catch(e){host.innerHTML='<div class="notice">Le catalogue complémentaire est momentanément indisponible. GLD INFO et GLD Formation restent accessibles ci-dessus.</div>';console.warn(e);}}load();})();
</script></body></html>
""", encoding='utf-8')
print('GLD Portail public page and route installed.')
