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

pattern = re.compile(r"Route::get\(\s*(['\"])\/media/\{type\}/\{id\}\1\s*,\s*\[[^\]]*MediaAssetController::class[^\]]*\]\s*\)\s*;")
matches = list(pattern.finditer(source))
if len(matches) != 1:
    raise SystemExit(f"Expected one authenticated GET media listing route; found {len(matches)}.")

addition = f"\n    Route::post('/media/{{type}}/{{id}}', [MediaAssetController::class, '{upload_method}']); // GLD_MISSION_MEDIA_POST_ROUTE_V1"
match = matches[0]
source = source[:match.end()] + addition + source[match.end():]
routes.write_text(source, encoding="utf-8")
print(f"Authenticated POST media upload route added using MediaAssetController::{upload_method}.")
