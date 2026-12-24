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
.gld-public-feed-card,.card,.course{border:1px solid var(--gld-public-line)!important;border-radius:14px!important;background:#fff!important;box-shadow:0 4px 16px rgba(16,43,85,.055)!important;min-width:0;overflow-wrap:anywhere}
.gld-public-feed-card h3,.card h3,.course h3{color:var(--gld-public-navy)!important;line-height:1.35}
.gld-public-feed-card p,.card p,.course p{color:#475467;line-height:1.65;overflow-wrap:anywhere}
.gld-public-feed-meta,.card .meta,.course .meta{color:var(--gld-public-muted)!important;font-size:.84rem}
.gld-public-feed,.grid{align-items:stretch}
.gld-public-feed-empty,.notice{border:1px dashed #cbd5e1;border-radius:12px;background:#f8fafc;color:var(--gld-public-muted);padding:16px}
@media(max-width:760px){.gld-public-feed,.grid{grid-template-columns:minmax(0,1fr)!important}}
"""
        style_block = "<style>\\n" + style + "\n</style>"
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

# Main public homepage: cache-bypass plus a lightweight 12-second refresh.
edit("resources/js/App.vue", [
    ("fetch(endpoint, { headers: { Accept: 'application/json' } })",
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
  }, 12000);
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
 window.setInterval(()=>{if(!document.hidden)feeds.forEach(load);},12000);
 document.addEventListener('visibilitychange',()=>{if(!document.hidden)feeds.forEach(load);});""", "GLD INFO refresh scheduler"),
], css=True)

# Dedicated public catalogues.
for view, fetch_old, fetch_new, load_anchor, load_new, label in [
    ("resources/views/gld-missions.blade.php",
     "fetch('/api/v1/public/missions',{headers:{Accept:'application/json'}})",
     "fetch('/api/v1/public/missions',{cache:'no-store',headers:{Accept:'application/json'}})",
     "search.addEventListener('input',render);country.addEventListener('change',render);load();",
     "search.addEventListener('input',render);country.addEventListener('change',render);load();window.setInterval(()=>{if(!document.hidden)load();},12000);document.addEventListener('visibilitychange',()=>{if(!document.hidden)load();});",
     "missions"),
    ("resources/views/gld-projects.blade.php",
     "fetch('/api/v1/public/projects',{headers:{Accept:'application/json'}})",
     "fetch('/api/v1/public/projects',{cache:'no-store',headers:{Accept:'application/json'}})",
     "search.addEventListener('input',render);country.addEventListener('change',render);load();",
     "search.addEventListener('input',render);country.addEventListener('change',render);load();window.setInterval(()=>{if(!document.hidden)load();},12000);document.addEventListener('visibilitychange',()=>{if(!document.hidden)load();});",
     "projects"),
    ("resources/views/gld-resources.blade.php",
     "Promise.all([fetch('/api/v1/resources',{headers:{Accept:'application/json'}}),fetch('/api/v1/resources/categories',{headers:{Accept:'application/json'}})])",
     "Promise.all([fetch('/api/v1/resources',{cache:'no-store',headers:{Accept:'application/json'}}),fetch('/api/v1/resources/categories',{cache:'no-store',headers:{Accept:'application/json'}})])",
     "search.addEventListener('input',render);category.addEventListener('change',render);type.addEventListener('change',render);load();",
     "search.addEventListener('input',render);category.addEventListener('change',render);type.addEventListener('change',render);load();window.setInterval(()=>{if(!document.hidden)load();},12000);document.addEventListener('visibilitychange',()=>{if(!document.hidden)load();});",
     "resources"),
    ("resources/views/gld-training.blade.php",
     "fetch('/api/v1/public/courses',{headers:{Accept:'application/json'}})",
     "fetch('/api/v1/public/courses',{cache:'no-store',headers:{Accept:'application/json'}})",
     "  load();",
     "  load();\n  window.setInterval(()=>{if(!document.hidden)load();},12000);\n  document.addEventListener('visibilitychange',()=>{if(!document.hidden)load();});",
     "training"),
]:
    edit(view, [
        (fetch_old, fetch_new, label + " API cache bypass"),
        (load_anchor, load_new, label + " refresh scheduler"),
    ], css=True)

print("GLD_PUBLIC_LIVE_PUBLICATIONS_V1 installed: no-store requests, 12-second visible-tab refresh, focus refresh, and shared public card styling.")
