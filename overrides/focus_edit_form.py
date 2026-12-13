from pathlib import Path
import re, sys

root = Path(sys.argv[1])
view = root / "resources/views/dashboard.blade.php"
source = view.read_text(encoding="utf-8")

needle = "  const form=panel.querySelector('form');"
replacement = """  panel.setAttribute('tabindex','-1');
  panel.style.scrollMarginTop='24px';
  panel.scrollIntoView({behavior:'smooth',block:'start'});
  const firstField=panel.querySelector('input:not([type=hidden]),select,textarea');
  if(firstField){setTimeout(()=>firstField.focus({preventScroll:true}),250);}
  const form=panel.querySelector('form');"""
count = source.count(needle)
if count != 1:
    raise SystemExit(f"Expected one record-editor form anchor, found {count}; refusing patch.")
source = source.replace(needle, replacement, 1)

# Ensure the form remains visible below sticky headers on small screens.
if "/* GLD edit-form focus */" not in source:
    style = """/* GLD edit-form focus */
.admin-form{scroll-margin-top:24px}
.admin-form:focus{outline:2px solid transparent}
"""
    match = re.search(r"</style>", source, re.I)
    if not match:
        raise SystemExit("Dashboard stylesheet closing tag not found.")
    source = source[:match.start()] + style + source[match.start():]

scripts = re.findall(r"<script\b[^>]*>(.*?)</script>", source, flags=re.S | re.I)
if len(scripts) != 1:
    raise SystemExit(f"Expected one inline dashboard script, found {len(scripts)}.")
tmp = Path("/tmp/gld-dashboard-inline.js")
tmp.write_text(scripts[0], encoding="utf-8")
import subprocess
subprocess.run(["node", "--check", str(tmp)], check=True)
view.write_text(source, encoding="utf-8")
print("GLD edit action now scrolls to and focuses the record editor; inline JavaScript syntax is valid.")
