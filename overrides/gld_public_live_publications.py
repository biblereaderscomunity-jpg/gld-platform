from pathlib import Path
import re, sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "/src/app")
marker = "GLD_PUBLIC_LIVE_PUBLICATIONS_V1"

def edit(path, replacements, css=False):
    p = root / path
    if not p.is_file():
        raise SystemExit(f"GLD public live publications: missing {path}")
    source = p.read_text(encoding="utf-8")
    if marker in source:
        print(f"Already patched: {path}")
        return
    for old, new, label in replacements:
        count = source.count(old)
        if count != 1:
            raise SystemExit(f"{path}: expected exactly one anchor for {label}; found {count}.")
        source = source.replace(old, new, 1)
    if css:
        style = r"""
/* GLD_PUBLIC_LIVE_PUBLICATIONS_V1 — shared public publication presentation */
:root{--gld-public-navy:#102b55;--gld-public-blue:#1e5aa8;--gld-public-gold:#e9b949;--gld-public-line:#e3e9f2;--gld-public-muted:#667085}
.gld-public-feed-card{border:1px solid var(--gld-public-line)!important;border-radius:14px!important;background:#fff!important;box-shadow:0 4px 16px rgba(16,43,85,.055)!important;min-width:0;overflow-wrap:anywhere}
.gld-public-feed-card h3{color:var(--gld-public-navy)!important;line-height:1.35}
.gld-public-feed-card p{color:#475467;line-height:1.65;overflow-wrap:anywhere}
.gld-public-feed-meta{color:var(--gld-public-muted)!important;font-size:.84rem}
.gld-public-feed{align-items:stretch}
.gld-public-feed-empty{border:1px dashed #cbd5e1;border-radius:12px;background:#f8fafc;color:var(--gld-public-muted);padding:16px}
@media(max-width:760px){.gld-public-feed{grid-template-columns:minmax(0,1fr)!important}}
"""
        style_block = "<style>\n" + style + "\n</style>"
        # Public Blade pages do not all own an inline stylesheet. Insert before
        # </body> when available; otherwise append a valid style block.
        body_anchor = "</body>"
        if source.count(body_anchor) == 1:
            source = source.replace(body_anchor, style_block + "\n" + body_anchor, 1)
        else:
            source = source.rstrip() + "\n" + style_block + "\n"
    else:
        source = "<!-- " + marker + " -->\n" + source
    p.write_text(source, encoding="utf-8")
    print(f"Patched {path}")

# Main public homepage: cache-bypass plus a lightweight 60-second refresh.
edit("resources/js/App.vue", [
    ("fetch(endpoint, { cache: 'no-store', headers: { Accept: 'application/json' } })",
     "fetch(endpoint, { cache: 'no-store', headers: { Accept: 'application/json' } })", "homepage feed fetch"),
    ("  loadPublicFeed('/api/v1/public/events', publicEvents);",
     """  loadPublicFeed('/api/v1/public/events', publicEvents);
  // Refresh only approved public feeds; drafts and pending records remain server-filtered.
  window.setInterval(() => {
    if (document.hidden) return;
    loadGallery();
    loadPublicFeed('/api/v1/public/youth-activities', publicActivities);
    loadPublicFeed('/api/v1/public/courses', publicCourses);
    loadPublicFeed('/api/v1/public/missions', publicMissions);
    loadPublicFeed('/api/v1/public/projects', publicProjects);
    loadPublicFeed('/api/v1/resources', publicResources);
    loadPublicFeed('/api/v1/public/testimonies', publicTestimonies);
    loadPublicFeed('/api/v1/public/news', publicNews);
    loadPublicFeed('/api/v1/public/events', publicEvents);
  }, 60000);
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) return;
    loadGallery();
    loadPublicFeed('/api/v1/public/youth-activities', publicActivities);
    loadPublicFeed('/api/v1/public/courses', publicCourses);
    loadPublicFeed('/api/v1/public/missions', publicMissions);
    loadPublicFeed('/api/v1/public/projects', publicProjects);
    loadPublicFeed('/api/v1/resources', publicResources);
    loadPublicFeed('/api/v1/public/testimonies', publicTestimonies);
    loadPublicFeed('/api/v1/public/news', publicNews);
    loadPublicFeed('/api/v1/public/events', publicEvents);
  });""", "homepage refresh scheduler"),
], css=False)

# GLD INFO news, events, missions, testimonies, youth activities and gallery.
edit("resources/views/gld-info.blade.php", [
    ("fetch(f.url,{headers:{'Accept':'application/json'}})",
     "fetch(f.url,{cache:'no-store',headers:{'Accept':'application/json'}})", "GLD INFO feed fetch"),
    (" feeds.forEach(load);",
     """ feeds.forEach(load);
 window.setInterval(()=>{if(!document.hidden)feeds.forEach(load);},60000);
 document.addEventListener('visibilitychange',()=>{if(!document.hidden)feeds.forEach(load);});""", "GLD INFO refresh scheduler"),
    ("   el.innerHTML=items.length?items.slice(0,6).map(x=>card(x,f.kind)).join(''):'<div class=\"notice\">'+esc(f.empty)+'</div>';", "   el.dataset.gldLoaded='1';\n   el.innerHTML=items.length?items.slice(0,6).map(x=>card(x,f.kind)).join(''):'<div class=\"notice\">'+esc(f.empty)+'</div>';", "preserve GLD INFO feed after successful load"),
    ("  }catch(e){el.innerHTML='<div class=\"notice\">Cette rubrique est momentanément indisponible. Merci de revenir plus tard.</div>';console.warn('GLD INFO feed '+f.kind,e);}", "  }catch(e){if(!el.dataset.gldLoaded){el.innerHTML='<div class=\"notice\">Cette rubrique est momentanément indisponible. Merci de revenir plus tard.</div>';}console.warn('GLD INFO feed '+f.kind,e);}", "preserve GLD INFO feed on refresh failure"),
], css=True)

# Dedicated public catalogues.
for view, fetch_old, fetch_new, load_anchor, load_new, label in [
    ("resources/views/gld-missions.blade.php",
     "fetch('/api/v1/public/missions',{headers:{Accept:'application/json'}})",
     "fetch('/api/v1/public/missions',{cache:'no-store',headers:{Accept:'application/json'}})",
     "search.addEventListener('input',render);country.addEventListener('change',render);load();",
     "search.addEventListener('input',render);country.addEventListener('change',render);load();window.setInterval(()=>{if(!document.hidden)load();},60000);document.addEventListener('visibilitychange',()=>{if(!document.hidden)load();});",
     "missions"),
    ("resources/views/gld-projects.blade.php",
     "fetch('/api/v1/public/projects',{headers:{Accept:'application/json'}})",
     "fetch('/api/v1/public/projects',{cache:'no-store',headers:{Accept:'application/json'}})",
     "search.addEventListener('input',render);country.addEventListener('change',render);load();",
     "search.addEventListener('input',render);country.addEventListener('change',render);load();window.setInterval(()=>{if(!document.hidden)load();},60000);document.addEventListener('visibilitychange',()=>{if(!document.hidden)load();});",
     "projects"),
    ("resources/views/gld-resources.blade.php",
     "Promise.all([fetch('/api/v1/resources',{headers:{Accept:'application/json'}}),fetch('/api/v1/resources/categories',{headers:{Accept:'application/json'}})])",
     "Promise.all([fetch('/api/v1/resources',{cache:'no-store',headers:{Accept:'application/json'}}),fetch('/api/v1/resources/categories',{cache:'no-store',headers:{Accept:'application/json'}}).then(response=>response.ok?response:{ok:true,json:()=>Promise.resolve({data:[]})}).catch(()=>({ok:true,json:()=>Promise.resolve({data:[]})}))])",
     "search.addEventListener('input',render);category.addEventListener('change',render);type.addEventListener('change',render);load();",
     "search.addEventListener('input',render);category.addEventListener('change',render);type.addEventListener('change',render);load();window.setInterval(()=>{if(!document.hidden)load();},60000);document.addEventListener('visibilitychange',()=>{if(!document.hidden)load();});",
     "resources"),
    ("resources/views/gld-training.blade.php",
     "fetch('/api/v1/public/courses',{headers:{Accept:'application/json'}})",
     "fetch('/api/v1/public/courses',{cache:'no-store',headers:{Accept:'application/json'}})",
     None,
     None,
     "training"),
]:
    replacements = [(fetch_old, fetch_new, label + " API cache bypass")]
    if load_anchor is not None:
        replacements.append((load_anchor, load_new, label + " refresh scheduler"))
    edit(view, replacements, css=True)

# GLD_RESOURCE_LIBRARY_NONBLOCKING_V1 — optional media must never block catalogue rendering.
resource_view = root / "resources/views/gld-resources.blade.php"
resource_source = resource_view.read_text(encoding="utf-8")
resource_marker = "GLD_RESOURCE_LIBRARY_NONBLOCKING_V1"
if resource_marker not in resource_source:
    old_wait = "items=list(data);await loadResourceMedia();if(c.ok)"
    if resource_source.count(old_wait) != 1:
        raise SystemExit("GLD resources: expected one media wait anchor; refusing unsafe patch.")
    resource_source = resource_source.replace(old_wait, "items=list(data);if(c.ok)", 1)
    old_render = "render();}catch(e){host.innerHTML="
    if resource_source.count(old_render) != 1:
        raise SystemExit("GLD resources: expected one initial render anchor; refusing unsafe patch.")
    resource_source = resource_source.replace(old_render, "render();loadResourceMedia().then(render).catch(error=>console.warn('GLD media refresh',error));}catch(e){host.innerHTML=", 1)
    resource_source = resource_source.replace("fetch('/api/v1/resources',{cache:'no-store',headers:{Accept:'application/json'}})", "fetch('/api/v1/resources',{cache:'no-store',signal:AbortSignal.timeout(12000),headers:{Accept:'application/json'}})", 1)
    resource_source = resource_source.replace("fetch('/api/v1/resources/categories',{cache:'no-store',headers:{Accept:'application/json'}})", "fetch('/api/v1/resources/categories',{cache:'no-store',signal:AbortSignal.timeout(8000),headers:{Accept:'application/json'}})", 1)
    resource_source = resource_source.replace("</script>", "// " + resource_marker + " — catalogue renders before optional media completes.\n</script>", 1)
    resource_view.write_text(resource_source, encoding="utf-8")
    print("Patched GLD resource catalogue to render immediately and load media in background.")
else:
    print("GLD resource nonblocking patch already present.")

print("GLD_PUBLIC_LIVE_PUBLICATIONS_V1 installed: no-store requests, 60-second visible-tab refresh on instrumented pages, focus refresh, and scoped GLD public card styling. Training currently receives cache bypass only.")


# GLD_PUBLIC_CATALOG_MEDIA_REFRESH_V1 — dedicated pages use the same safe public media fields.
# Only URLs explicitly returned by the public API are rendered; storage paths are never exposed.
def patch_catalog(path, marker, replacements, style):
    target = root / path
    if not target.is_file():
        raise SystemExit(f"GLD public catalog media: missing {path}")
    content = target.read_text(encoding="utf-8")
    if marker in content:
        print(f"Already patched: {path}")
        return
    for old, new, label in replacements:
        count = content.count(old)
        if count != 1:
            raise SystemExit(f"{path}: expected one anchor for {label}; found {count}.")
        content = content.replace(old, new, 1)
    if content.count("</body>") != 1:
        raise SystemExit(f"{path}: expected one body closing tag.")
    if style:
        media_style = "<style>\n" + style + "\n</style>\n"
        content = content.replace("</body>", media_style + "<!-- " + marker + " -->\n</body>", 1)
    else:
        content = content.replace("</body>", "<!-- " + marker + " -->\n</body>", 1)
    target.write_text(content, encoding="utf-8")
    print(f"Patched public media and refresh: {path}")

media_helper = r'''
  function gldPublicMediaMarkup(item){
    const found=[],seen=new Set();
    const add=(entry,mime='',kind='',alt='')=>{
      if(typeof entry!=='string'||!entry.trim())return;
      const url=entry.trim();
      if(!(url.startsWith('/')&&!url.startsWith('//'))&&!/^https:\/\//i.test(url))return;
      if(seen.has(url))return;
      const hint=(String(mime)+' '+String(kind)+' '+url).toLowerCase();
      let type='';
      if(/image\/|\.(jpe?g|png|webp|gif)(\?|$)/.test(hint)||/\bcover\b/.test(hint))type='image';
      else if(/video\/|\.(mp4|webm)(\?|$)/.test(hint)||/\bvideo\b/.test(hint))type='video';
      else if(/application\/pdf|\.pdf(\?|$)|\bdocument\b/.test(hint))type='document';
      if(!type)return;
      seen.add(url);found.push({url,type,alt:String(alt||item.title||item.name||'Média GLD')});
    };
    add(item.cover_url||item.cover_image_url||item.image_url||item.featured_image_url,'image','cover');
    for(const key of ['media','media_assets','attachments','files']){
      const entries=Array.isArray(item[key])?item[key]:[];
      for(const entry of entries){
        if(typeof entry==='string')add(entry);
        else if(entry&&typeof entry==='object')add(entry.public_url||entry.url||entry.media_url||entry.preview_url||entry.download_url||((entry.id||entry.media_asset_id||entry.asset_id)&&(entry.publicly_approved===true||entry.is_public===true)?'/api/v1/public/media/'+encodeURIComponent(entry.id||entry.media_asset_id||entry.asset_id):''),entry.mime_type||entry.mime||'',entry.type||entry.kind||'',entry.alt_text||entry.caption||entry.original_filename||'');
      }
    }
    return found.length?'<div class="media-preview">'+found.map(m=>m.type==='image'?'<img src="'+esc(m.url)+'" alt="'+esc(m.alt)+'" loading="lazy">':m.type==='video'?'<video src="'+esc(m.url)+'" controls playsinline preload="metadata" aria-label="'+esc(m.alt)+'"></video>':'<a href="'+esc(m.url)+'" target="_blank" rel="noopener noreferrer">Ouvrir le document</a>').join('')+'</div>':'';
  }
'''
media_css = r"""
.media-preview{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,170px),1fr));gap:9px;margin:0 0 14px}
.media-preview img,.media-preview video{display:block;width:100%;max-height:230px;aspect-ratio:16/9;object-fit:contain;border-radius:9px;background:#101828}
.media-preview a{display:inline-block;padding:9px 12px;border-radius:8px;background:#edf3fb;color:#234f85;font-weight:750}
"""
patch_catalog("resources/views/gld-missions.blade.php","GLD_PUBLIC_CATALOG_MEDIA_REFRESH_V1",[(" function render(){",media_helper+"\n function render(){","mission media renderer"),("return '<article class=\"card\"><div class=\"symbol\">🌍</div><span class=\"tag\">'+esc(category)+'</span>","return '<article class=\"card\">'+gldPublicMediaMarkup(x)+'<div class=\"symbol\">🌍</div><span class=\"tag\">'+esc(category)+'</span>","mission media card"),("catch(e){host.innerHTML='<div class=\"notice\">Le registre public des missions est momentanément indisponible. Consultez GLD INFO pour les autres informations de la mission.</div>';console.warn('GLD Missions',e);}}","catch(e){if(items.length){render();}else{host.innerHTML='<div class=\"notice\">Le registre public des missions est momentanément indisponible. Consultez GLD INFO pour les autres informations de la mission.</div>';}console.warn('GLD Missions',e);}}","preserve mission catalogue on refresh failure")],media_css)
patch_catalog("resources/views/gld-projects.blade.php","GLD_PUBLIC_CATALOG_MEDIA_REFRESH_V1",[(" function render(){",media_helper+"\n function render(){","project media renderer"),("return '<article class=\"card\"><div class=\"symbol\">✦</div><span class=\"tag\">'+esc(category)+'</span>","return '<article class=\"card\">'+gldPublicMediaMarkup(x)+'<div class=\"symbol\">✦</div><span class=\"tag\">'+esc(category)+'</span>","project media card"),("catch(e){host.innerHTML='<div class=\"notice\">Le registre public des projets est momentanément indisponible. Consultez GLD INFO pour les actualités et informations de la mission.</div>';console.warn('GLD Projets',e);}}","catch(e){if(items.length){render();}else{host.innerHTML='<div class=\"notice\">Le registre public des projets est momentanément indisponible. Consultez GLD INFO pour les actualités et informations de la mission.</div>';}console.warn('GLD Projets',e);}}","preserve project catalogue on refresh failure")],media_css)
patch_catalog("resources/views/gld-training.blade.php","GLD_PUBLIC_CATALOG_MEDIA_REFRESH_V1",[(" function courseCard(c){",media_helper+"\n function courseCard(c){","training media renderer"),("function courseCard(c){return '<article class=\"course\"><span class=\"tag\">'+esc(labels[c.course_type]||c.course_type||'Formation')+'</span>","function courseCard(c){return '<article class=\"course\">'+gldPublicMediaMarkup(c)+'<span class=\"tag\">'+esc(labels[c.course_type]||c.course_type||'Formation')+'</span>","training media card"),(" load();\n})();"," load();\n window.setInterval(()=>{if(!document.hidden)load();},60000);\n document.addEventListener('visibilitychange',()=>{if(!document.hidden)load();});\n})();","training refresh scheduler"),("catch(e){list.innerHTML='<div class=\"notice\">Le catalogue est momentanément indisponible. Merci de réessayer plus tard.</div>';console.warn('GLD Formation catalogue',e);}}","catch(e){if(list.querySelector('[data-course]')){}else{list.innerHTML='<div class=\"notice\">Le catalogue est momentanément indisponible. Merci de réessayer plus tard.</div>';}console.warn('GLD Formation catalogue',e);}}","preserve training catalogue on refresh failure")],media_css)
