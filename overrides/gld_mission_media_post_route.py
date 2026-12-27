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

if not re.search(r"public\\s+function\\s+store\\s*\\(", php):
    raise SystemExit("MediaAssetController::store is missing; refusing to register an invalid upload route.")

pattern = re.compile(r"Route::get\\(\\s*(['\"])\\/media/\\{type\\}/\\{id\\}\\1\\s*,\\s*\\[[^\\]]*MediaAssetController::class[^\\]]*\\]\\s*\\)\\s*;")
matches = list(pattern.finditer(source))
if len(matches) != 1:
    raise SystemExit(f"Expected one authenticated GET media listing route; found {len(matches)}.")

addition = "\\n    Route::post('/media/{type}/{id}', [MediaAssetController::class, 'store']); // GLD_MISSION_MEDIA_POST_ROUTE_V1"
m = matches[0]
source = source[:m.end()] + addition + source[m.end():]
routes.write_text(source, encoding="utf-8")
print("Authenticated POST upload route added beside the existing GET media listing route.")
