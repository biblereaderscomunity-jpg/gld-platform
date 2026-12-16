from pathlib import Path
import re

root = Path("/src/app")
views = root / "resources/views"
candidates = list(views.rglob("*.blade.php"))
home = None
for path in candidates:
    try:
        source = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        continue
    if "Ensemble, faisons avancer la mission" in source or "ANNONCE" in source and "TRANSFORMATION" in source and "MISSION" in source:
        home = path
        break
if home is None:
    home = views / "welcome.blade.php"
    if not home.is_file():
        raise SystemExit("GLD homepage view not found; cannot safely restore direct-access spaces.")

source = home.read_text(encoding="utf-8")
marker = "GLD_DIRECT_SPACES_V2"
if marker in source:
    print("GLD direct-access section already restored.")
    raise SystemExit(0)

block = r"""
<!-- GLD_DIRECT_SPACES_V2 -->
<style>
.gld-direct-spaces{background:#f4f6f8;color:#142b43;padding:26px 0 30px;border-bottom:1px solid #e0e5eb}
.gld-direct-spaces .gld-space-wrap{width:min(1100px,calc(100% - 36px));margin:0 auto}
.gld-direct-spaces h2{margin:0 0 15px;color:#8b7443;font-size:.92rem;letter-spacing:.12em;text-transform:uppercase;font-weight:800}
.gld-direct-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}
.gld-direct-grid a{display:flex;align-items:center;justify-content:center;min-height:64px;padding:12px 14px;background:#fff;border:1px solid #d8dee6;border-radius:10px;color:#183149;text-decoration:none;font-weight:750;text-align:center;box-shadow:0 1px 2px rgba(16,35,55,.04);transition:border-color .18s,background .18s,transform .18s}
.gld-direct-grid a:hover,.gld-direct-grid a:focus-visible{border-color:#b69a58;background:#fffaf0;outline:0}
.gld-direct-grid a:active{transform:translateY(1px)}
@media(max-width:760px){.gld-direct-spaces{padding:18px 0 20px}.gld-direct-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:9px}.gld-direct-grid a{min-height:58px;padding:10px 8px;font-size:15px}}
@media(max-width:360px){.gld-direct-spaces .gld-space-wrap{width:calc(100% - 24px)}.gld-direct-grid a{font-size:14px}}
</style>
<section class="gld-direct-spaces" aria-labelledby="gld-direct-title">
<div class="gld-space-wrap">
<h2 id="gld-direct-title">Accès direct aux espaces GLD</h2>
<div class="gld-direct-grid">
<a href="/portail">Portail GLD</a>
<a href="/info">GLD INFO</a>
<a href="/formation">GLD Formation</a>
<a href="/contribuer">Participation</a>
<a href="/transfer">GLD Transfer</a>
<a href="/ressources">GLD Ressources</a>
<a href="/missions">GLD Missions</a>
<a href="/projets">GLD Projets</a>
</div>
</div>
</section>
<!-- /GLD_DIRECT_SPACES_V2 -->
"""
body = re.search(r"<body\b[^>]*>", source, flags=re.I)
if body:
    source = source[:body.end()] + "\n" + block + "\n" + source[body.end():]
else:
    source = block + "\n" + source
home.write_text(source, encoding="utf-8")
print(f"Restored eight public GLD direct-access spaces in {home}.")
