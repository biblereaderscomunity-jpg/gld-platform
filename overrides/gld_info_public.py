from pathlib import Path
import re

root = Path("/src/app")
routes = root / "routes/web.php"
if not routes.exists():
    raise SystemExit("GLD INFO: routes/web.php not found.")
source = routes.read_text(encoding="utf-8")
route = "\n\n// GLD INFO — public information application\n\\Illuminate\\Support\\Facades\\Route::view('/info', 'gld-info')->name('gld.info');\n"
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
<header><div class="wrap top"><a class="brand" href="/info" style="text-decoration:none">GLD INFO<small>GOD'S LIFE DEMONSTRATION</small></a><nav aria-label="Navigation principale"><a href="#actualites">Actualités</a><a href="#missions">Missions</a><a href="#temoignages">Témoignages</a><a href="#evenements">Événements</a><a href="/a-propos">À propos</a></nav></div></header>
<section class="hero"><div class="wrap"><div class="kicker">ANNONCE • TRANSFORMATION • MISSION</div><h1>GLD INFO — RESTER INFORMÉ</h1><p>Suivez les nouvelles, les initiatives, les témoignages et les activités de God's Life Demonstration à travers les pays.</p><div class="hero-actions"><a class="btn" href="#actualites">Découvrir les actualités</a><a class="btn alt" href="/welcome">Découvrir GLD</a></div></div></section>
<main class="wrap">
<section id="actualites"><div class="section-head"><div><h2>Actualités GLD</h2><p>Les informations officielles de la mission.</p></div></div><div id="gld-info-news" class="grid"><div class="notice">Chargement des actualités publiées…</div></div></section>
<section id="missions" style="margin-top:42px"><div class="section-head"><div><h2>La mission dans les pays</h2><p>Suivez les actions et les nouvelles des équipes sur le terrain.</p></div></div><div id="gld-info-missions" class="grid"><div class="notice">Chargement des missions approuvées…</div></div><div id="gld-info-activities" class="grid" style="margin-top:18px"></div></section>
<section id="temoignages" style="margin-top:42px"><div class="section-head"><div><h2>Témoignages et transformations</h2><p>Des récits partagés avec l'accord des personnes concernées.</p></div></div><div id="gld-info-testimonies" class="grid"><div class="notice">Chargement des témoignages publiés et autorisés…</div></div></section>
<section id="evenements" style="margin-top:42px"><div class="section-head"><div><h2>Événements et programmes</h2><p>Restez au courant des rendez-vous et activités à venir.</p></div></div><div id="gld-info-events" class="grid"><div class="notice">Chargement des événements publiés…</div></div><div id="gld-info-gallery" class="grid" style="margin-top:18px"></div></section>
<section id="apropos" style="margin-top:42px"><div class="section-head"><div><h2>À propos de GLD</h2><p>LIGHT ALWAYS OVERCOMES.</p></div></div><div class="card"><p>God's Life Demonstration œuvre autour de l'annonce, de la transformation et de la mission. Cette plateforme publique a pour vocation de rendre les informations officielles accessibles et faciles à partager.</p></div></section>
</main>
<footer><div class="wrap">© <span id="year"></span> God's Life Demonstration · GLD INFO — RESTER INFORMÉ · <a href="/welcome">Site GLD</a></div></footer>
<script>document.getElementById('year').textContent=new Date().getFullYear();</script>
</body></html>
"""
html = html.replace("</body>", "<script>\n(function(){\n const feeds=[\n  {id:'gld-info-news',url:'/api/v1/public/news',kind:'news',empty:'Aucune actualité publique pour le moment.'},\n  {id:'gld-info-events',url:'/api/v1/public/events',kind:'event',empty:'Aucun événement publié pour le moment.'},\n  {id:'gld-info-missions',url:'/api/v1/public/missions',kind:'mission',empty:'Aucune mission approuvée à afficher pour le moment.'},\n  {id:'gld-info-testimonies',url:'/api/v1/public/testimonies',kind:'testimony',empty:'Aucun témoignage autorisé à la publication pour le moment.'},\n  {id:'gld-info-activities',url:'/api/v1/public/youth-activities',kind:'activity',empty:'Aucune activité publique à afficher pour le moment.'},\n  {id:'gld-info-gallery',url:'/api/v1/public/gallery',kind:'gallery',empty:'Aucune photo ou activité publiée pour le moment.'}\n ];\n function esc(v){return String(v??'').replace(/[&<>\"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;',\"'\":'&#39;'}[c]));}\n function date(v){if(!v)return '';const d=new Date(v);return Number.isNaN(d.getTime())?'':d.toLocaleDateString('fr-FR',{year:'numeric',month:'long',day:'numeric'});}\n function pick(d){if(Array.isArray(d))return d;if(Array.isArray(d.data))return d.data;if(d.data&&Array.isArray(d.data.data))return d.data.data;return [];}\n function card(x,kind){\n  let title=x.title||'Information GLD',summary=x.summary||x.description||x.operational_description||x.story||'';\n  if(kind==='testimony'&&x.person_display_name)summary=(x.use_pseudonym?'Témoignage partagé sous pseudonyme':'Témoignage de '+x.person_display_name)+'. '+summary;\n  let startDate=date(x.starts_at||x.activity_date||x.starts_on||x.published_at),endDate=date(x.ends_at||x.ends_on);\n  let dateLabel=startDate+(endDate&&endDate!==startDate?' – '+endDate:'');\n  let meta=[x.country_name,x.location_name||x.venue,x.language,dateLabel].filter(Boolean).map(esc).join(' · ');\n  let image=x.cover_url||x.cover_path||'';\n  let media=image?'<img src=\"'+esc(image)+'\" alt=\"\" loading=\"lazy\" style=\"width:100%;height:170px;object-fit:cover;border-radius:9px;margin-bottom:12px\">':'';\n  return '<article class=\"card\">'+media+'<div class=\"symbol\">'+(kind==='mission'?'🌍':kind==='testimony'?'💬':kind==='activity'?'🤝':kind==='gallery'?'📷':kind==='event'?'📅':'📰')+'</div><h3>'+esc(title)+'</h3>'+(meta?'<p style=\"font-size:.82rem;margin-bottom:8px\">'+meta+'</p>':'')+'<p>'+esc(summary)+'</p></article>';\n }\n async function load(f){\n  const el=document.getElementById(f.id);if(!el)return;\n  try{\n   const r=await fetch(f.url,{headers:{'Accept':'application/json'}});\n   if(!r.ok)throw new Error('HTTP '+r.status);\n   const data=await r.json(),items=pick(data);\n   el.innerHTML=items.length?items.slice(0,6).map(x=>card(x,f.kind)).join(''):'<div class=\"notice\">'+esc(f.empty)+'</div>';\n  }catch(e){el.innerHTML='<div class=\"notice\">Cette rubrique est momentanément indisponible. Merci de revenir plus tard.</div>';console.warn('GLD INFO feed '+f.kind,e);}\n }\n feeds.forEach(load);\n})();\n</script>" + "\n</body>")

# Expose only published public events; no admin endpoint is made public.
api_routes = root / "routes/api.php"
api_source = api_routes.read_text(encoding="utf-8")
event_marker = "// GLD_INFO_PUBLIC_EVENTS_V1"
if event_marker not in api_source:
    anchor = "Route::get('/public/news', [NewsController::class, 'index']);"
    if api_source.count(anchor) != 1:
        raise SystemExit("GLD INFO: public news route anchor missing or ambiguous.")
    event_route = r"""// GLD_INFO_PUBLIC_EVENTS_V1
Route::get('/public/events', function (\Illuminate\Http\Request $request) {
    return \App\Models\GldEvent::query()
        ->where('status', 'published')
        ->whereNotNull('published_at')
        ->when($request->filled('country_id'), fn ($query) => $query->where('country_id', $request->integer('country_id')))
        ->orderBy('starts_at')
        ->paginate(12, ['id', 'title', 'slug', 'description', 'event_type', 'venue', 'online_url', 'starts_at', 'ends_at', 'timezone', 'published_at']);
});"""
    api_source = api_source.replace(anchor, anchor + "\n    " + event_route, 1)
api_routes.write_text(api_source, encoding="utf-8")

event_controller = root / "app/Http/Controllers/Api/V1/Public/EventController.php"
event_controller.parent.mkdir(parents=True, exist_ok=True)
event_controller.write_text(r'''<?php

namespace App\Http\Controllers\Api\V1\Public;

use App\Http\Controllers\Controller;
use App\Models\GldEvent;
use Illuminate\Http\Request;

class EventController extends Controller
{
    public function index(Request $request)
    {
        return GldEvent::query()
            ->with('country:id,name')
            ->where('status', 'published')
            ->whereNotNull('published_at')
            ->when($request->filled('country_id'), fn ($query) => $query->where('country_id', $request->integer('country_id')))
            ->orderBy('starts_at')
            ->paginate(12, [
                'id', 'country_id', 'title', 'slug', 'description', 'event_type',
                'venue', 'online_url', 'starts_at', 'ends_at', 'timezone', 'published_at',
            ])
            ->through(fn (GldEvent $event) => [
                'id' => $event->id,
                'title' => $event->title,
                'slug' => $event->slug,
                'description' => $event->description,
                'event_type' => $event->event_type,
                'country_name' => $event->country?->name,
                'venue' => $event->venue,
                'online_url' => $event->online_url,
                'starts_at' => $event->starts_at?->toIso8601String(),
                'ends_at' => $event->ends_at?->toIso8601String(),
                'timezone' => $event->timezone,
                'published_at' => $event->published_at?->toIso8601String(),
            ]);
    }
}
''', encoding="utf-8")

# Add the public events feed to GLD INFO and show its actual schedule/location.
html = html.replace(
    '<div class="notice">Les événements seront affichés dès que leur point d’accès public sera activé. Seuls les événements publiés seront visibles.</div>',
    '<div id="gld-info-events" class="grid"><div class="notice">Chargement des événements publiés…</div></div>'
)
html = html.replace(
    "{id:'gld-info-news',url:'/api/v1/public/news',kind:'news',empty:'Aucune actualité publique pour le moment.'},",
    "{id:'gld-info-news',url:'/api/v1/public/news',kind:'news',empty:'Aucune actualité publique pour le moment.'},\n  {id:'gld-info-events',url:'/api/v1/public/events',kind:'event',empty:'Aucun événement public programmé pour le moment.'},"
)
html = html.replace(
    "let meta=[x.country_name,x.language,date(x.published_at||x.activity_date||x.starts_on)].filter(Boolean).map(esc).join(' · ');",
    "let meta=[x.country_name,x.venue,x.language,date(x.starts_at||x.published_at||x.activity_date||x.starts_on)].filter(Boolean).map(esc).join(' · ');"
)
html = html.replace(
    "(kind==='mission'?'🌍':kind==='testimony'?'💬':kind==='activity'?'🤝':kind==='gallery'?'📷':'📰')",
    "(kind==='mission'?'🌍':kind==='testimony'?'💬':kind==='activity'?'🤝':kind==='gallery'?'📷':kind==='event'?'📅':'📰')"
)

html = html.replace('href="/welcome"', 'href="/info#apropos"')

# Render public, approved media (images, videos and documents) without exposing storage paths.
if "GLD_PUBLIC_MEDIA_RENDER_V1" not in html:
    media_helper = r""" function publicMediaMarkup(x){
  const output=[],seen=new Set();
  function add(url,mime,kind,alt){
   if(typeof url!=='string'||!url.trim())return;
   url=url.trim();
   if(!(url.startsWith('/')||/^https:\/\//i.test(url))||seen.has(url))return;
   seen.add(url);
   const hint=(String(mime||'')+' '+String(kind||'')+' '+url).toLowerCase();
   const label=esc(alt||x.title||'Média GLD');
   if(/video\/(mp4|webm)|\.(mp4|webm)(\?|$)/.test(hint)||/\bvideo\b/.test(hint))
    output.push('<video controls playsinline preload="metadata" src="'+esc(url)+'" aria-label="'+label+'" style="display:block;width:100%;max-height:260px;aspect-ratio:16/9;object-fit:contain;border-radius:9px;margin-bottom:12px;background:#101828"></video>');
   else if(/application\/pdf|\.pdf(\?|$)|\bdocument\b/.test(hint))
    output.push('<a href="'+esc(url)+'" target="_blank" rel="noopener noreferrer" style="display:inline-block;margin:0 0 12px;padding:9px 12px;border-radius:8px;background:#edf3fb;color:#234f85">Ouvrir le document</a>');
   else
    output.push('<img src="'+esc(url)+'" alt="'+label+'" loading="lazy" style="display:block;width:100%;max-height:260px;aspect-ratio:16/9;object-fit:cover;border-radius:9px;margin-bottom:12px">');
  }
  add(x.cover_url||x.cover_image_url||x.image_url||x.featured_image_url,'image','cover','Illustration de '+(x.title||'GLD'));
  ['media','media_assets','attachments','files'].forEach(key=>{
   const entries=Array.isArray(x[key])?x[key]:[];
   entries.forEach(entry=>{
    if(typeof entry==='string')add(entry,'','');
    else if(entry&&typeof entry==='object')add(entry.public_url||entry.url||entry.media_url||entry.preview_url||entry.download_url,entry.mime_type||entry.mime,entry.type||entry.kind,entry.alt_text||entry.caption);
   });
  });
  return output.join('');
 }
"""
    card_anchor = " function card(x,kind){"
    if html.count(card_anchor) != 1:
        raise SystemExit("GLD INFO media renderer: card anchor missing or ambiguous.")
    html = html.replace(card_anchor, media_helper + card_anchor, 1)
    old_media = """  let image=x.cover_url||x.cover_path||'';
  let media=image?'<img src="'+esc(image)+'" alt="" loading="lazy" style="width:100%;height:170px;object-fit:cover;border-radius:9px;margin-bottom:12px">':'';
"""
    new_media = """  let media=publicMediaMarkup(x);
"""
    if html.count(old_media) != 1:
        raise SystemExit("GLD INFO media renderer: cover markup anchor missing or ambiguous.")
    html = html.replace(old_media, new_media, 1)
    html = html.replace("GLD INFO — Rester informé", "GLD INFO — Rester informé")
    html = html.replace("</style>", ".gld-public-media{display:grid;gap:10px}\\n.gld-public-media img,.gld-public-media video{max-width:100%}\\n</style>", 1)
    html = html.replace("""return '<article class="card">'+media""", """return '<article class="card"><div class="gld-public-media">'+media+'</div>""", 1)
    html = html.replace("function publicMediaMarkup(x){", "function publicMediaMarkup(x){", 1)
    html = html.replace("function card(x,kind){", "function card(x,kind){", 1)
    html = html.replace("let media=publicMediaMarkup(x);", "let media=publicMediaMarkup(x);", 1)
    html = html.replace("GLD_PUBLIC_MEDIA_RENDER_V1", "GLD_PUBLIC_MEDIA_RENDER_V1", 1)


view.write_text(html, encoding="utf-8")
print("GLD INFO public page, live public-content feeds and /info route installed.")
