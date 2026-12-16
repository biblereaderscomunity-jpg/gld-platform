from pathlib import Path
import re

root = Path("/src/app")
views = root / "resources/views"
home = None
for path in views.rglob("*.blade.php"):
    try:
        source = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        continue
    if "Ensemble, faisons avancer la mission" in source or ("ANNONCE" in source and "TRANSFORMATION" in source and "MISSION" in source):
        home = path
        break
if home is None:
    home = views / "welcome.blade.php"
    if not home.is_file():
        raise SystemExit("GLD homepage view not found; refusing to alter an unknown view.")

source = home.read_text(encoding="utf-8")
start = source.find("<!-- GLD_SINGLE_SECTION_NAV_V1 -->")
if start >= 0:
    end_marker = "<!-- /GLD_SINGLE_SECTION_NAV_V1 -->"
    end = source.find(end_marker, start)
    if end < 0:
        raise SystemExit("Incomplete previous GLD navigation patch; refusing unsafe edit.")
    source = source[:start] + source[end + len(end_marker):]

# Each menu item opens its own dedicated page. Do not hide arbitrary sections
# on the homepage: doing so can conceal the direct-access panel and page content.
safe_patch = r"""
<!-- GLD_SINGLE_SECTION_NAV_V2 -->
<style>
@media(max-width:760px){
 header nav,nav[aria-label*="avigation"],.navbar nav{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;max-width:100%}
 header nav a,nav[aria-label*="avigation"] a,.navbar nav a{display:inline-flex;align-items:center;min-height:44px;padding:8px 7px;line-height:1.25;white-space:normal;touch-action:manipulation}
 a[href*="contribuer"],a[href*="particip"]{position:relative;inset:auto;float:none;transform:none;max-width:100%;min-height:44px;align-items:center;justify-content:center;pointer-events:auto;touch-action:manipulation}
}
</style>
<script>
(function(){
 "use strict";
 function markCurrent(){
  var path=window.location.pathname.replace(/\\/+$/,"")||"/";
  document.querySelectorAll("nav a[href]").forEach(function(link){
   var url;try{url=new URL(link.getAttribute("href"),window.location.origin)}catch(e){return}
   var target=url.pathname.replace(/\\/+$/,"")||"/";
   var active=target===path;
   link.classList.toggle("gld-nav-active",active);
   if(active)link.setAttribute("aria-current","page");else link.removeAttribute("aria-current");
  });
 }
 if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",markCurrent);else markCurrent();
 window.addEventListener("pageshow",markCurrent);
})();
</script>
<!-- /GLD_SINGLE_SECTION_NAV_V2 -->
"""
match = re.search(r"</body\\s*>", source, flags=re.I)
if match:
    source = source[:match.start()] + safe_patch + "\\n" + source[match.start():]
else:
    source += "\\n" + safe_patch
home.write_text(source, encoding="utf-8")
print("Removed unsafe automatic section hiding; public navigation now uses dedicated pages and preserves homepage content.")
