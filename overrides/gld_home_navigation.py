from pathlib import Path
import re

root = Path("/src/app")
views_root = root / "resources/views"
routes = (root / "routes/web.php").read_text(encoding="utf-8")

# Prefer the Blade view explicitly assigned to the public root route.
match = re.search(r"Route::view\s*\(\s*['\"]\/['\"]\s*,\s*['\"]([^'\"]+)['\"]", routes)
candidates = []
if match:
    candidate = views_root / (match.group(1).replace(".", "/") + ".blade.php")
    if candidate.is_file():
        candidates = [candidate]

# If the root route uses a controller, identify its existing public landing page
# by the distinctive hero copy / participation call to action.
if not candidates:
    for path in views_root.rglob("*.blade.php"):
        try:
            source = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        normalized = source.lower()
        if "exprimer" in normalized and "intérêt" in normalized and "ensemble" in normalized and "mission" in normalized:
            candidates.append(path)

if len(candidates) != 1:
    raise SystemExit("GLD home navigation: expected one unambiguous main homepage Blade view; found " + str(len(candidates)))

path = candidates[0]
source = path.read_text(encoding="utf-8")
if "gld-home-spaces" in source:
    print("GLD home navigation already present; no duplicate inserted.")
    raise SystemExit(0)

panel = r"""
<section class="gld-home-spaces" aria-label="Accès direct aux espaces GLD">
  <div class="gld-home-spaces-inner">
    <div class="gld-home-spaces-title">ACCÈS DIRECT AUX ESPACES GLD</div>
    <nav class="gld-home-spaces-links" aria-label="Applications et espaces GLD">
      <a href="/portail">Portail GLD</a>
      <a href="/info">GLD INFO</a>
      <a href="/formation">GLD Formation</a>
      <a href="/contribuer">Participation</a>
      <a href="/transfer">GLD Transfer</a>
    </nav>
  </div>
</section>
<style>
.gld-home-spaces{position:relative;z-index:20;background:#f5f6f8;border-top:1px solid #e5e7eb;border-bottom:1px solid #d8dee8;padding:13px 18px}
.gld-home-spaces-inner{max-width:1200px;margin:0 auto;display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap}
.gld-home-spaces-title{font:800 11px/1.4 system-ui,sans-serif;letter-spacing:.12em;color:#7a6334}
.gld-home-spaces-links{display:flex;align-items:center;justify-content:flex-end;gap:9px;flex-wrap:wrap}
.gld-home-spaces-links a{display:inline-flex;align-items:center;justify-content:center;min-height:38px;padding:8px 13px;border:1px solid #d6dbe3;border-radius:5px;background:#fff;color:#102b45;text-decoration:none;font:700 13px/1.25 system-ui,sans-serif}
.gld-home-spaces-links a:hover,.gld-home-spaces-links a:focus{background:#102b45;color:#fff;border-color:#102b45}
@media(max-width:700px){.gld-home-spaces-inner{display:block}.gld-home-spaces-title{margin-bottom:9px}.gld-home-spaces-links{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7px}.gld-home-spaces-links a{width:100%;text-align:center;padding:9px 7px}.gld-home-spaces-links a:first-child{grid-column:1/-1}}
</style>
"""

# Place the quick-access bar directly after the site's main header so it is
# visible before the hero content, including on mobile.
header_end = re.search(r"</header\s*>", source, flags=re.I)
if header_end:
    insert_at = header_end.end()
else:
    body_start = re.search(r"<body\b[^>]*>", source, flags=re.I)
    if not body_start:
        raise SystemExit("GLD home navigation: homepage has no recognizable header or body insertion point.")
    insert_at = body_start.end()

source = source[:insert_at] + "\n" + panel + "\n" + source[insert_at:]
if not all(href in source for href in ['href="/portail"', 'href="/info"', 'href="/formation"', 'href="/contribuer"', 'href="/transfer"']):
    raise SystemExit("GLD home navigation: a required direct link is missing after insertion.")
path.write_text(source, encoding="utf-8")
print("GLD homepage quick-access navigation installed in " + str(path.relative_to(root)))
