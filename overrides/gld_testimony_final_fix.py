from pathlib import Path
import re, subprocess

root = Path("/src/app")
view = root / "resources/views/dashboard.blade.php"
source = view.read_text(encoding="utf-8")

# The testimony media endpoint validates a files[] array, not a singular file field.
old = "fd.append('file',file);"
new = "if(path==='/api/v1/admin/testimonies'){fd.append('files[]',file);}else{fd.append('file',file);}"
if source.count(old) == 1:
    source = source.replace(old, new, 1)
elif new not in source:
    raise SystemExit(f"GLD testimony upload: expected one upload payload field, found {source.count(old)}.")

# Treat public visibility as the authoritative state, even when legacy rows use another status label.
old_publish = "if(path==='/api/v1/admin/testimonies'&&status!=='published'&&status!=='withdrawn')add('Publier','publish');"
new_publish = "if(path==='/api/v1/admin/testimonies'&&status!=='withdrawn'&&record.visibility!=='public'&&status!=='published')add('Publier','publish');"
old_unpublish = "if(path==='/api/v1/admin/testimonies'&&status==='published')add('Dépublier','unpublish');"
new_unpublish = "if(path==='/api/v1/admin/testimonies'&&(status==='published'||record.visibility==='public'))add('Dépublier','unpublish');"
if old_publish in source: source = source.replace(old_publish, new_publish, 1)
elif new_publish not in source: raise SystemExit("GLD testimony publish button anchor missing.")
if old_unpublish in source: source = source.replace(old_unpublish, new_unpublish, 1)
elif new_unpublish not in source: raise SystemExit("GLD testimony unpublish button anchor missing.")

scripts = re.findall(r"<script\b[^>]*>(.*?)</script>", source, re.S | re.I)
if len(scripts) != 1: raise SystemExit(f"Expected one dashboard script, found {len(scripts)}.")
check = Path("/tmp/gld-testimony-final-fix.js")
check.write_text(scripts[0], encoding="utf-8")
subprocess.run(["node", "--check", str(check)], check=True)
view.write_text(source, encoding="utf-8")
print("GLD testimony media upload now sends files[]; publish/unpublish buttons follow public visibility.")
print("Dashboard JavaScript syntax OK.")
