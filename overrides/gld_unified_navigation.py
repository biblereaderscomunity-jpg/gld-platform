from pathlib import Path
import re

root = Path("/src/app")
views = [
    "resources/views/gld-portal.blade.php",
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
<a href="/portail" data-gld-nav="portal">Portail</a>
<a href="/info" data-gld-nav="info">GLD INFO</a>
<a href="/formation" data-gld-nav="training">Formation</a>
<a href="/missions" data-gld-nav="missions">Missions</a>
<a href="/projets" data-gld-nav="projects">Projets</a>
<a href="/ressources" data-gld-nav="resources">Ressources</a>
<a href="/contribuer" data-gld-nav="participate">Participer</a>
<a href="/transfer" data-gld-nav="transfer">GLD Transfer</a>
</nav>"""
patch = r"""
<style id="gld-global-navigation-style">
.gld-global-nav{display:flex;flex-wrap:wrap;align-items:center;gap:6px 9px;padding:10px max(18px,calc((100% - 1120px)/2));background:#fff;border-bottom:1px solid #e4e9f1}
.gld-global-nav a{display:inline-flex;align-items:center;min-height:40px;padding:7px 10px;border-radius:7px;color:#52606d;background:transparent;text-decoration:none;font-size:.9rem;touch-action:manipulation}
.gld-global-nav a[aria-current="page"]{color:#fff!important;background:#b69a58!important;box-shadow:0 2px 8px rgba(15,38,59,.14)}
.gld-global-nav a:focus-visible{outline:3px solid #b69a58;outline-offset:2px}
@media(max-width:760px){.gld-global-nav{gap:4px 5px;padding:8px 12px}.gld-global-nav a{min-height:44px;padding:7px 8px;font-size:13px}}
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
print("Installed global navigation without replacing local subsection navigation.")
