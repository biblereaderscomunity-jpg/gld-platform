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
navigation = """<nav aria-label="Navigation GLD">
<a href="/">Accueil principal GLD</a>
<a href="/portail">Portail des applications</a>
<a href="/info">GLD INFO</a>
<a href="/formation">GLD Formation</a>
<a href="/contribuer">Participer</a>
<a href="/transfer">GLD Transfer</a>
</nav>"""
required = ['href="/"', 'href="/portail"', 'href="/info"', 'href="/formation"', 'href="/contribuer"', 'href="/transfer"']
for relative in views:
    path = root / relative
    if not path.is_file():
        raise SystemExit(f"Navigation GLD: expected public page missing: {relative}")
    source = path.read_text(encoding="utf-8")
    source, count = re.subn(r"<nav\\b[^>]*>.*?</nav>", navigation, source, count=1, flags=re.I | re.S)
    if count != 1:
        raise SystemExit(f"Navigation GLD: expected exactly one navigation block in {relative}; found {count}")
    if not all(item in source for item in required):
        raise SystemExit(f"Navigation GLD: common links missing from {relative}")
    path.write_text(source, encoding="utf-8")
print("GLD unified navigation installed on all five public application pages.")
