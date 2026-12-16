from pathlib import Path

root = Path("/src/app")
view = root / "resources/views/welcome.blade.php"
if not view.is_file():
    raise SystemExit("GLD homepage: welcome.blade.php not found; refusing to patch an unknown page.")

source = view.read_text(encoding="utf-8")
marker = "GLD_SINGLE_SECTION_NAV_V1"
if marker in source:
    print("GLD single-section navigation already installed.")
    raise SystemExit(0)

patch = r"""
<!-- GLD_SINGLE_SECTION_NAV_V1 -->
<style id="gld-home-active-nav-style">
nav a.gld-nav-active { color:#fff !important; background:#b69a58 !important; border-radius:7px; }
nav a { touch-action:manipulation; }
</style>
<script id="gld-home-active-nav-script">
(function(){
 "use strict";
 function update(){
  var path=window.location.pathname.replace(/\\/+$/,"") || "/";
  document.querySelectorAll("nav").forEach(function(nav){
   nav.querySelectorAll("a[href]").forEach(function(link){
    var url; try{url=new URL(link.getAttribute("href"),window.location.origin);}catch(e){return;}
    var target=url.pathname.replace(/\\/+$/,"") || "/";
    var active=target===path;
    link.classList.toggle("gld-nav-active",active);
    if(active) link.setAttribute("aria-current","page");
    else link.removeAttribute("aria-current");
   });
  });
 }
 if(document.readyState==="loading") document.addEventListener("DOMContentLoaded",update);
 else update();
 window.addEventListener("pageshow",update);
})();
</script>
<style>
/* A compact, touch-friendly public header on phones. */
@media (max-width: 760px) {
  header nav, nav[aria-label*="avigation"], .navbar nav {
    display:flex !important; flex-wrap:wrap !important; gap:7px 12px !important;
    align-items:center !important; justify-content:flex-start !important;
    max-width:100% !important; overflow:visible !important;
  }
  header nav a, nav[aria-label*="avigation"] a, .navbar nav a {
    display:inline-flex !important; align-items:center !important;
    min-height:42px !important; padding:8px 5px !important;
    white-space:normal !important; line-height:1.25 !important;
    touch-action:manipulation !important;
  }
  header a[href*="contribuer"], header a[href*="particip"],
  a[href*="contribuer"].btn, a[href*="particip"].btn {
    display:inline-flex !important; position:relative !important;
    inset:auto !important; float:none !important; transform:none !important;
    max-width:100% !important; min-height:44px !important;
    align-items:center !important; justify-content:center !important;
    margin:10px 0 !important; z-index:2 !important;
    pointer-events:auto !important; touch-action:manipulation !important;
  }
}
.gld-section-hidden { display:none !important; }
</style>
<script>
(function () {
  "use strict";
  var marker = "GLD_SINGLE_SECTION_NAV_V1";
  if (window.__gldSingleSectionNavV1) return;
  window.__gldSingleSectionNavV1 = true;

  function getSections() {
    var main = document.querySelector("main");
    if (!main) return [];
    var direct = Array.prototype.slice.call(main.children).filter(function (el) {
      return el.tagName === "SECTION";
    });
    return direct.length ? direct : Array.prototype.slice.call(main.querySelectorAll("section"));
  }

  function showOnly(section, sections) {
    if (!section || !sections.length) return;
    sections.forEach(function (item) {
      var visible = item === section;
      item.hidden = !visible;
      item.classList.toggle("gld-section-hidden", !visible);
      item.setAttribute("aria-hidden", visible ? "false" : "true");
    });
  }

  function activate(link) {
    var href = link.getAttribute("href") || "";
    var sections = getSections();
    if (!sections.length) return false;
    var target = null;

    if (href.charAt(0) === "#") {
      var id = decodeURIComponent(href.slice(1));
      target = document.getElementById(id);
      target = target && (target.closest("section") || target);
    } else {
      var url;
      try { url = new URL(href, window.location.href); } catch (_) { return false; }
      if (url.origin !== window.location.origin || url.pathname !== window.location.pathname) return false;
      if (url.hash) {
        target = document.getElementById(decodeURIComponent(url.hash.slice(1)));
        target = target && (target.closest("section") || target);
      } else if (url.pathname === window.location.pathname || url.pathname === "/") {
        target = sections[0];
      }
    }
    if (!target) return false;
    var selected = sections.indexOf(target);
    if (selected < 0) return false;
    showOnly(target, sections);
    if (target.id) history.replaceState(null, "", "#" + encodeURIComponent(target.id));
    window.scrollTo({top: 0, behavior: "smooth"});
    return true;
  }

  function initialize() {
    var sections = getSections();
    if (!sections.length) return;
    var initial = sections[0];
    if (window.location.hash) {
      var found = document.getElementById(decodeURIComponent(window.location.hash.slice(1)));
      if (found) {
        var parentSection = found.closest("section");
        if (parentSection && sections.indexOf(parentSection) >= 0) initial = parentSection;
      }
    }
    showOnly(initial, sections);

    document.addEventListener("click", function (event) {
      var link = event.target && event.target.closest ? event.target.closest("a") : null;
      if (!link) return;
      var href = link.getAttribute("href") || "";
      if (href.charAt(0) !== "#" && href !== "/" && href !== window.location.pathname) return;
      if (activate(link)) event.preventDefault();
    }, true);
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", initialize);
  else initialize();
})();
</script>
<!-- /GLD_SINGLE_SECTION_NAV_V1 -->
"""

if "</body>" in source.lower():
    import re
    match = re.search(r"</body\s*>", source, flags=re.I)
    source = source[:match.start()] + patch + "\n" + source[match.start():]
else:
    source += "\n" + patch

view.write_text(source, encoding="utf-8")
print("GLD mobile navigation and one-section-at-a-time homepage behavior installed.")
