from pathlib import Path
import re

root = Path("/src/app")
views = [
    "resources/views/gld-portal.blade.php",
    "resources/views/gld-info.blade.php",
    "resources/views/gld-training.blade.php",
    "resources/views/gld-contributions.blade.php",
    "resources/views/gld-transfer.blade.php",
]
navigation = """<nav class="gld-primary-nav" aria-label="Navigation GLD">
<a href="/" data-gld-nav="home">Accueil principal GLD</a>
<a href="/portail" data-gld-nav="portal">Portail des applications</a>
<a href="/info" data-gld-nav="info">GLD INFO</a>
<a href="/formation" data-gld-nav="training">GLD Formation</a>
<a href="/contribuer" data-gld-nav="participate">Participer</a>
<a href="/transfer" data-gld-nav="transfer">GLD Transfer</a>
</nav>"""
patch = r"""
<style id="gld-navigation-state-style">
.gld-primary-nav { display:flex; flex-wrap:wrap; align-items:center; gap:8px 14px; }
.gld-primary-nav a { display:inline-flex; align-items:center; min-height:42px; padding:8px 10px; border-radius:7px; color:#52606d; background:transparent; text-decoration:none; transition:background-color .18s ease,color .18s ease; touch-action:manipulation; }
.gld-primary-nav a[aria-current="page"] { color:#fff !important; background:#b69a58 !important; box-shadow:0 2px 8px rgba(15,38,59,.14); }
.gld-primary-nav a:focus-visible { outline:3px solid #b69a58; outline-offset:3px; }
@media(max-width:760px) {
 .gld-primary-nav { gap:5px 7px; }
 .gld-primary-nav a { min-height:44px; padding:8px 9px; font-size:14px; }
}
</style>
<script id="gld-navigation-state-script">
(function(){
 "use strict";
 function update(){
  var navs=document.querySelectorAll(".gld-primary-nav");
  var path=window.location.pathname.replace(/\/+$/,"") || "/";
  navs.forEach(function(nav){
   nav.querySelectorAll("a[data-gld-nav]").forEach(function(link){
    var url; try{url=new URL(link.getAttribute("href"),window.location.origin);}catch(e){return;}
    var target=url.pathname.replace(/\/+$/,"") || "/";
    var active=(target===path);
    link.classList.toggle("gld-nav-active",active);
    if(active){link.setAttribute("aria-current","page");}
    else{link.removeAttribute("aria-current");}
   });
  });
 }
 if(document.readyState==="loading"){document.addEventListener("DOMContentLoaded",update);}
 else{update();}
 window.addEventListener("pageshow",update);
})();
</script>
"""
for relative in views:
 path = root / relative
 if not path.is_file():
  raise SystemExit(f"Navigation GLD: expected public page missing: {relative}")
 source = path.read_text(encoding="utf-8")
 source, count = re.subn(r"<nav\b[^>]*>.*?</nav>", navigation, source, count=1, flags=re.I | re.S)
 if count != 1:
  raise SystemExit(f"Navigation GLD: expected exactly one navigation block in {relative}; found {count}")
 if "gld-navigation-state-style" not in source:
  source = re.sub(r"</body\s*>", patch + r"\n</body>", source, count=1, flags=re.I)
 path.write_text(source, encoding="utf-8")
print("GLD navigation now highlights only the page actually selected; Participate is active only on its own page.")
