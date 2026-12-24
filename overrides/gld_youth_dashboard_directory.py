from pathlib import Path
import re
import subprocess
import sys

root = Path(sys.argv[1])
view = root / "resources/views/dashboard.blade.php"
source = view.read_text(encoding="utf-8")

# The youth module already has a protected admin endpoint and a create-form
# definition. It was missing from the lazy dashboard's consultation tabs.
anchors = [
    "const configs=(m.key==='testimonies'?[['Témoignages','/api/v1/admin/testimonies']]:(moduleViews[m.key]||[]));",
    "const configs=moduleViews[m.key]||[];",
]
replacement = None
for anchor in anchors:
    if anchor in source:
        replacement = anchor + """
 if(/jeunesse|youth/i.test(String(m.key||'')+' '+String(m.label||''))){
   configs.splice(0,configs.length,['Répertoire des activités','/api/v1/admin/youth-activities']);
 }
"""
        source = source.replace(anchor, replacement, 1)
        break

if replacement is None:
    if "Répertoire des activités" not in source:
        raise SystemExit("Dashboard module configuration anchor missing; no change applied.")

if "/api/v1/admin/youth-activities" not in source:
    raise SystemExit("The existing youth activities admin endpoint is not present; refusing to add a dead directory.")

# Ensure the directory tab is visibly named and only the authenticated admin
# endpoint is used. Existing generic list/create/edit actions and permissions
# remain responsible for access control and record validation.
scripts = re.findall(r"<script\\b[^>]*>(.*?)</script>", source, re.S | re.I)
if len(scripts) != 1:
    raise SystemExit(f"Expected one dashboard script, found {len(scripts)}.")
check = Path("/tmp/gld-youth-directory-dashboard.js")
check.write_text(scripts[0], encoding="utf-8")
subprocess.run(["node", "--check", str(check)], check=True)

view.write_text(source, encoding="utf-8")
print("GLD Youth Activities directory tab installed; dashboard JavaScript syntax OK.")
