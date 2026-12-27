from pathlib import Path

root = Path("/src/app")
web = root / "routes/web.php"
source = web.read_text(encoding="utf-8")
route = "\\Illuminate\\Support\\Facades\\Route::view('/ressources', 'gld-resources')->name('gld.resources.public');"
if "name('gld.resources.public')" not in source:
    web.write_text(source.rstrip() + "\n\n// GLD Ressources — public digital library\n" + route + "\n", encoding="utf-8")

view = root / "resources/views/gld-resources.blade.php"
view.parent.mkdir(parents=True, exist_ok=True)
view.write_text(r"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="GLD Ressources — bibliothèque numérique publique de God's Life Demonstration.">
<meta name="theme-color" content="#102b55"><title>GLD Ressources — Bibliothèque numérique</title>
<style>
:root{--n:#102b55;--b:#1e5aa8;--g:#e9b949;--ink:#182230;--m:#667085;--p:#f4f6fa;--l:#e4e9f1}
*{box-sizing:border-box}body{margin:0;background:var(--p);color:var(--ink);font:16px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif}.wrap{width:min(1120px,calc(100% - 36px));margin:auto}
header{background:var(--n);color:white;border-bottom:4px solid var(--g)}.top{display:flex;justify-content:space-between;align-items:center;gap:18px;padding:16px 0}.brand{color:#fff;text-decoration:none;font-weight:850;letter-spacing:.08em}.brand small{display:block;font-size:.68rem;color:#d7e4f5;font-weight:500}nav{display:flex;gap:18px;flex-wrap:wrap}nav a{color:white;text-decoration:none;font-size:.92rem}
.hero{background:linear-gradient(120deg,var(--n),var(--b));color:#fff;padding:65px 0}.eyebrow{color:#f5d889;font-size:.78rem;letter-spacing:.18em;font-weight:800}.hero h1{font-size:clamp(2.4rem,6vw,4.2rem);line-height:1.08;max-width:820px;margin:13px 0}.hero p{max-width:760px;color:#e4edfa;font-size:1.08rem}
main{padding:40px 0 65px}.intro{max-width:800px;margin-bottom:24px}.intro h2{color:var(--n);margin:0 0 7px}.muted{color:var(--m)}.toolbar{display:flex;gap:12px;flex-wrap:wrap;margin:20px 0}.toolbar input,.toolbar select{min-width:0;flex:1 1 220px;padding:12px 13px;border:1px solid #cbd5e1;border-radius:9px;font:inherit;background:white}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}.card{background:white;border:1px solid var(--l);border-radius:14px;padding:22px;min-width:0;box-shadow:0 4px 16px #102b5508}.symbol{width:44px;height:44px;border-radius:12px;background:#eaf1fb;color:var(--n);display:grid;place-items:center;font-size:1.35rem}.card h3{color:var(--n);margin:12px 0 6px}.card p{color:var(--m);margin:0 0 10px;overflow-wrap:anywhere}.meta{font-size:.82rem;color:#52627a;margin:8px 0}.tag{display:inline-block;background:#edf3fb;color:#234f85;border-radius:30px;padding:4px 9px;font-size:.76rem;font-weight:750}.notice{background:white;border:1px dashed #b8c7dc;border-radius:12px;padding:20px;color:var(--m);grid-column:1/-1}.downloads{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}.media-preview{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,180px),1fr));gap:10px;margin:0 0 14px}.media-preview img,.media-preview video{display:block;width:100%;max-height:260px;aspect-ratio:16/9;object-fit:contain;border-radius:10px;background:#101828}.download{display:inline-block;padding:8px 11px;border-radius:8px;background:var(--g);color:#172b48;text-decoration:none;font-size:.82rem;font-weight:800}.none{font-size:.82rem;color:var(--m)}
footer{background:#0b1f3d;color:#d8e3f2;padding:24px 0;font-size:.9rem}footer a{color:white}
@media(max-width:760px){.top{align-items:flex-start;flex-direction:column}.hero{padding:48px 0}.grid{grid-template-columns:1fr}}
</style></head><body>
<header><div class="wrap top"><a class="brand" href="/ressources">GLD RESSOURCES<small>GOD'S LIFE DEMONSTRATION</small></a><nav aria-label="Navigation principale"><a href="/">Accueil GLD</a><a href="/portail">Portail GLD</a><a href="/info">GLD INFO</a><a href="/formation">GLD Formation</a></nav></div></header>
<section class="hero"><div class="wrap"><div class="eyebrow">ANNONCE • TRANSFORMATION • MISSION</div><h1>Des ressources pour apprendre, partager et servir.</h1><p>Retrouvez les documents, publications, supports de formation et ressources validés par God's Life Demonstration.</p></div></section>
<main class="wrap"><section class="intro"><h2>Bibliothèque numérique GLD</h2><p class="muted">Les ressources affichées ici sont publiques et publiées. Les documents privés ou réservés aux équipes restent protégés dans les espaces internes.</p></section>
<div class="toolbar"><input id="search" type="search" placeholder="Rechercher un document ou une publication" aria-label="Rechercher"><select id="category" aria-label="Filtrer par catégorie"><option value="">Toutes les catégories</option></select><select id="type" aria-label="Filtrer par type"><option value="">Tous les types</option><option value="document">Document</option><option value="audio">Audio</option><option value="video">Vidéo</option><option value="image">Image</option><option value="publication">Publication</option><option value="tool">Outil</option></select></div>
<div id="resources" class="grid"><div class="notice">Chargement des ressources publiques…</div></div>
</main><footer><div class="wrap">© <span id="year"></span> God's Life Demonstration · LIGHT ALWAYS OVERCOMES · <a href="/portail">Portail GLD</a></div></footer>
<script>
(function(){
 const host=document.getElementById('resources'),search=document.getElementById('search'),category=document.getElementById('category'),type=document.getElementById('type');let items=[];
 document.getElementById('year').textContent=new Date().getFullYear();
 const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const list=d=>Array.isArray(d)?d:Array.isArray(d.data)?d.data:Array.isArray(d.data?.data)?d.data.data:[];
 async function loadResourceMedia(){
  await Promise.all(items.map(async item=>{
   if(!item||!item.id)return;
   try{
    const response=await fetch('/api/v1/public/resources/'+encodeURIComponent(item.id)+'/media',{cache:'no-store',signal:AbortSignal.timeout(7000),headers:{Accept:'application/json'}});
    if(!response.ok)return;
    const payload=await response.json();
    item.files=list(payload).map(file=>({...file,download_url:file.download_url||('/api/v1/public/media/'+encodeURIComponent(file.id))}));
   }catch(error){console.warn('GLD public resource media unavailable',item.id,error);}
  }));
 }
 function render(){const q=search.value.trim().toLocaleLowerCase('fr'),c=category.value,t=type.value;const rows=items.filter(x=>{const name=x.category?.name||x.category_name||'';const text=[x.title,x.description,x.author_name,x.publisher_name,x.language,name].join(' ').toLocaleLowerCase('fr');return (!q||text.includes(q))&&(!c||String(name)===c)&&(!t||String(x.resource_type||'')===t);});if(!rows.length){host.innerHTML='<div class="notice">Aucune ressource publique ne correspond à ces filtres. De nouveaux documents seront ajoutés après validation.</div>';return;}host.innerHTML=rows.map(x=>{const title=x.title||'Ressource GLD';const desc=x.description||'Ressource officielle de God's Life Demonstration.';const cat=x.category?.name||x.category_name||'Ressource GLD';const meta=[cat,x.language,x.author_name].filter(Boolean).map(esc).join(' · ');const files=Array.isArray(x.files)?x.files:[];const previews=files.filter(f=>f.download_url&&String(f.mime_type||'').startsWith('image/')).map(f=>'<img src="'+esc(f.download_url)+'" alt="'+esc(f.original_filename||title)+'" loading="lazy">').join('')+files.filter(f=>f.download_url&&String(f.mime_type||'').startsWith('video/')).map(f=>'<video src="'+esc(f.download_url)+'" controls playsinline preload="metadata" aria-label="'+esc(f.original_filename||title)+'"></video>').join('');const links=files.filter(f=>f.download_url).map((f,i)=>'<a class="download" href="'+esc(f.download_url)+'" target="_blank" rel="noopener noreferrer">Ouvrir '+(files.length>1?(i+1):'le fichier')+'</a>').join('');return '<article class="card">'+(previews?'<div class="media-preview">'+previews+'</div>':'')+'<div class="symbol">▤</div><span class="tag">'+esc(x.resource_type||'Ressource')+'</span><h3>'+esc(title)+'</h3><p class="meta">'+meta+'</p><p>'+esc(desc)+'</p><div class="downloads">'+(links||'<span class="none">Aucun fichier téléchargeable associé.</span>')+'</div></article>';}).join('');}
 async function load(){try{const r=await fetch('/api/v1/resources',{cache:'no-store',headers:{Accept:'application/json'},signal:AbortSignal.timeout(12000)});if(!r.ok)throw Error('HTTP '+r.status);items=list(await r.json());render();loadResourceMedia().then(render).catch(e=>console.warn('GLD resource media loading',e));}catch(e){host.innerHTML='<div class="notice">La bibliothèque publique est momentanément indisponible. Merci de revenir plus tard.</div>';console.warn('GLD Ressources API',e);return;}try{const c=await fetch('/api/v1/resources/categories',{cache:'no-store',headers:{Accept:'application/json'},signal:AbortSignal.timeout(5000)});if(c.ok){const cats=list(await c.json());const names=[...new Set(cats.map(x=>x.name).filter(Boolean))].sort((a,b)=>a.localeCompare(b,'fr'));category.innerHTML='<option value="">Toutes les catégories</option>'+names.map(x=>'<option value="'+esc(x)+'">'+esc(x)+'</option>').join('');}}catch(e){console.warn('GLD resource categories unavailable; catalogue remains available',e);}}
 search.addEventListener('input',render);category.addEventListener('change',render);type.addEventListener('change',render);load();
})();
</script></body></html>
""", encoding="utf-8")

# GLD_RESOURCES_DOM_RENDER_V2
# Render resource cards with DOM APIs; isolate optional media failures from catalogue rendering.
html = view.read_text(encoding="utf-8")
script_start = html.find("<script>")
script_end = html.find("</script>", script_start)
if script_start < 0 or script_end < 0:
    raise SystemExit("GLD resources page script block missing.")
script_end += len("</script>")
replacement = r"""<script>
(function () {
  'use strict';
  const host = document.getElementById('resources');
  const search = document.getElementById('search');
  const category = document.getElementById('category');
  const type = document.getElementById('type');
  let items = [];
  document.getElementById('year').textContent = new Date().getFullYear();

  function rows(payload) {
    if (Array.isArray(payload)) return payload;
    if (Array.isArray(payload && payload.data)) return payload.data;
    if (payload && payload.data && Array.isArray(payload.data.data)) return payload.data.data;
    if (payload && payload.resources && Array.isArray(payload.resources)) return payload.resources;
    throw new Error('Format de réponse des ressources non reconnu.');
  }
  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = String(text);
    return node;
  }
  function safeUrl(value) {
    if (typeof value !== 'string') return '';
    const url = value.trim();
    return (url.startsWith('/') && !url.startsWith('//')) || /^https:\/\//i.test(url) ? url : '';
  }
  function mediaList(item) {
    const list = [];
    const seen = new Set();
    const add = (url, mime, label) => {
      const valid = safeUrl(url);
      if (!valid || seen.has(valid)) return;
      seen.add(valid);
      list.push({ url: valid, mime: String(mime || '').toLowerCase(), label: label || item.title || 'Média GLD' });
    };
    add(item.cover_url || item.cover_image_url || item.image_url, 'image/png');
    for (const key of ['files', 'media', 'media_assets', 'attachments']) {
      if (!Array.isArray(item[key])) continue;
      for (const file of item[key]) {
        if (typeof file === 'string') add(file, '', '');
        else if (file && typeof file === 'object') {
          add(file.download_url || file.public_url || file.url || file.media_url || file.preview_url, file.mime_type || file.mime, file.original_filename || file.alt_text || file.caption);
        }
      }
    }
    return list;
  }
  function render() {
    const query = search.value.trim().toLocaleLowerCase('fr');
    const selectedCategory = category.value;
    const selectedType = type.value;
    const filtered = items.filter(item => {
      const cat = (item.category && item.category.name) || item.category_name || '';
      const searchable = [item.title, item.description, item.author_name, item.publisher_name, item.language, cat].map(v => String(v || '')).join(' ').toLocaleLowerCase('fr');
      return (!query || searchable.includes(query)) &&
        (!selectedCategory || String(cat) === selectedCategory) &&
        (!selectedType || String(item.resource_type || '').toLowerCase() === selectedType);
    });
    host.replaceChildren();
    if (!filtered.length) {
      host.append(el('div', 'notice', items.length ? 'Aucune ressource ne correspond à cette recherche.' : 'Aucune ressource publique n’est disponible pour le moment.'));
      return;
    }
    for (const item of filtered) {
      const card = el('article', 'card');
      const media = mediaList(item);
      if (media.length) {
        const previews = el('div', 'media-preview');
        for (const file of media) {
          if (file.mime.startsWith('image/')) {
            const img = el('img');
            img.src = file.url; img.alt = file.label; img.loading = 'lazy';
            previews.append(img);
          } else if (file.mime.startsWith('video/')) {
            const video = el('video');
            video.src = file.url; video.controls = true; video.playsInline = true; video.preload = 'metadata';
            previews.append(video);
          }
        }
        if (previews.childNodes.length) card.append(previews);
      }
      card.append(el('div', 'symbol', '▤'));
      card.append(el('span', 'tag', item.resource_type || 'Ressource'));
      card.append(el('h3', '', item.title || 'Ressource GLD'));
      const cat = (item.category && item.category.name) || item.category_name || 'Ressource GLD';
      card.append(el('p', 'meta', [cat, item.language, item.author_name].filter(Boolean).join(' · ')));
      card.append(el('p', '', item.description || 'Ressource officielle de God’s Life Demonstration.'));
      const links = el('div', 'downloads');
      for (const file of media) {
        const isDownloadable = file.mime.startsWith('video/') || file.mime === 'application/pdf' || file.mime.startsWith('audio/');
        if (!isDownloadable) continue;
        const link = el('a', 'download', file.mime.startsWith('video/') ? 'Regarder la vidéo' : file.mime.startsWith('audio/') ? 'Écouter le fichier' : 'Ouvrir le document');
        link.href = file.url; link.target = '_blank'; link.rel = 'noopener noreferrer';
        links.append(link);
      }
      if (!links.childNodes.length) {
        const message = String(item.resource_type || '').toLowerCase() === 'video'
          ? 'La vidéo n’est pas encore associée à cette ressource.'
          : 'Aucun fichier téléchargeable associé.';
        links.append(el('span', 'none', message));
      }
      card.append(links);
      host.append(card);
    }
  }
  async function loadMedia() {
    await Promise.all(items.map(async item => {
      if (!item || !item.id) return;
      try {
        const response = await fetch('/api/v1/public/resources/' + encodeURIComponent(item.id) + '/media', {
          cache: 'no-store', headers: { Accept: 'application/json' }
        });
        if (!response.ok) return;
        const payload = await response.json();
        const files = rows(payload);
        item.files = files.map(file => Object.assign({}, file, {
          download_url: file.download_url || file.public_url || file.url || ('/api/v1/public/media/' + encodeURIComponent(file.id))
        }));
      } catch (error) {
        console.warn('GLD resource media unavailable', item.id, error);
      }
    }));
    render();
  }
  async function load() {
    host.replaceChildren(el('div', 'notice', 'Chargement des ressources publiques…'));
    try {
      const response = await fetch('/api/v1/resources', {
        cache: 'no-store', headers: { Accept: 'application/json' }
      });
      if (!response.ok) throw new Error('HTTP ' + response.status);
      items = rows(await response.json());
      render();
      loadMedia();
    } catch (error) {
      console.error('GLD public resources catalogue:', error);
      host.replaceChildren(el('div', 'notice', 'La bibliothèque publique est momentanément indisponible. Réessayez dans quelques instants.'));
    }
    try {
      const response = await fetch('/api/v1/resources/categories', { cache: 'no-store', headers: { Accept: 'application/json' } });
      if (response.ok) {
        const names = [...new Set(rows(await response.json()).map(item => item && item.name).filter(Boolean))].sort((a,b) => a.localeCompare(b, 'fr'));
        category.replaceChildren(new Option('Toutes les catégories', ''));
        for (const name of names) category.add(new Option(name, name));
      }
    } catch (error) {
      console.warn('GLD resource categories unavailable; catalogue remains visible.', error);
    }
  }
  search.addEventListener('input', render);
  category.addEventListener('change', render);
  type.addEventListener('change', render);
  load();
})();
</script>"""
html = html[:script_start] + replacement + html[script_end:]
view.write_text(html, encoding="utf-8")

print("GLD Ressources public library installed using the existing public resource API and guarded file downloads.")
