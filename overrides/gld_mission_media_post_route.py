from pathlib import Path
import re
import sys

root = Path(sys.argv[1])
routes = root / "routes/api.php"
controller = root / "app/Http/Controllers/Api/V1/Admin/MediaAssetController.php"
source = routes.read_text(encoding="utf-8")
php = controller.read_text(encoding="utf-8")

marker = "GLD_MISSION_MEDIA_POST_ROUTE_V1"
if marker in source:
    print("Mission media POST route already installed.")
    raise SystemExit(0)

upload_marker = php.find("$file=$request->file('file');")
if upload_marker < 0:
    raise SystemExit("The media upload handler could not be identified safely.")
methods = list(re.finditer(r"public\s+function\s+([A-Za-z_]\w*)\s*\(", php))
candidates = [m for m in methods if m.start() < upload_marker]
if not candidates:
    raise SystemExit("No public controller method owns the media upload handler.")
upload_method = candidates[-1].group(1)

# Add the write route at the API v1 root, with an explicit admin path.
# The GET listing route is registered inside a different route group, so
# inserting beside a similarly named public route would target the wrong URI.
anchor = "    Route::get('/resources/{slug}', [PublicResourceController::class, 'show']);"
if source.count(anchor) != 1:
    raise SystemExit("Could not locate the API v1 public resource route anchor.")
addition = f"\n    Route::post('/admin/media/{{type}}/{{id}}', [MediaAssetController::class, '{upload_method}'])->middleware('auth:sanctum'); // {marker}"
source = source.replace(anchor, anchor + addition, 1)
routes.write_text(source, encoding="utf-8")
print(f"Authenticated POST /api/v1/admin/media/{{type}}/{{id}} registered with MediaAssetController::{upload_method}.")
