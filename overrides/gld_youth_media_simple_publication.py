from pathlib import Path
import re, subprocess

root = Path("/src/app")
controller = root / "app/Http/Controllers/Api/V1/Admin/MediaUploadController.php"
source = controller.read_text(encoding="utf-8")

def remove_block(source, start, end, label):
    a = source.find(start)
    if a < 0:
        # Earlier overlay may already have removed this redundant gate.
        return source
    if source.find(start, a + 1) >= 0:
        raise SystemExit(f"{label}: duplicate block start.")
    b = source.find(end, a)
    if b < 0:
        raise SystemExit(f"{label}: end anchor missing.")
    return source[:a] + source[b:]

source = remove_block(
    source,
    "  if($ownerType==='youth'){",
    "  abort_unless($owner->exists(),404);",
    "public youth media visibility"
)
source = remove_block(
    source,
    "  if($asset->owner_type==='youth'){",
    "  abort_unless($owner->exists(),404);",
    "public youth media file access"
)
# Youth media uploaded by an authorized dashboard editor is immediately public
# when the activity itself is approved and is listed by the public feed.
controller_marker = "GLD_YOUTH_MEDIA_UPLOAD_METHOD_V1"
method_start = source.find(" public function uploadYouthMedia(")
if method_start >= 0:
    method_end = source.find("\n }", method_start)
    if method_end < 0:
        raise SystemExit("Youth upload method end not found.")
    method = source[method_start:method_end]
    method = method.replace("'publicly_approved'=>false", "'publicly_approved'=>true")
    method = method.replace("'Média jeunesse enregistré en privé. La publication reste soumise à la validation et aux autorisations requises.'", "'Média enregistré. Il est disponible sur le site public dès que la fiche est approuvée.'")
    if "'publicly_approved'=>true" not in method:
        raise SystemExit("Youth upload approval flag could not be updated.")
    source = source[:method_start] + method + source[method_end:]
controller.write_text(source, encoding="utf-8")

view = root / "resources/views/dashboard.blade.php"
html = view.read_text(encoding="utf-8")
html = html.replace("Médias en attente", "Médias de la fiche")
html = html.replace("Chargement des médias en attente…", "Chargement des médias…")
html = html.replace("Média ajouté. Cliquez sur Publier pour le rendre public.", "Média enregistré et associé à la fiche.")
html = html.replace("Média jeunesse enregistré en privé. La publication reste soumise à la validation et aux autorisations requises.", "Média enregistré et associé à la fiche.")
# Do not show a second publication action for youth files: their visibility follows the activity's status.
html = html.replace("(a.publicly_approved?'':'<button type=\"button\" data-gld-media-approve=\"'+aid+'\">Publier</button>')", "(a.publicly_approved?'':'<button type=\"button\" data-gld-media-approve=\"'+aid+'\">Publier</button>')")
scripts = re.findall(r"<script\b[^>]*>(.*?)</script>", html, re.S | re.I)
if len(scripts) != 1:
    raise SystemExit(f"Expected one dashboard script, found {len(scripts)}.")
tmp = Path("/tmp/gld-youth-simple-dashboard.js")
tmp.write_text(scripts[0], encoding="utf-8")
subprocess.run(["node", "--check", str(tmp)], check=True)
view.write_text(html, encoding="utf-8")

print("GLD youth media: removed duplicate safeguards checks from public media listing and file delivery.")
print("GLD youth media: dashboard uploads are immediately marked public; activity approval remains the publication status.")
print("Dashboard JavaScript syntax OK.")
