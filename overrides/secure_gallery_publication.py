from pathlib import Path
import sys

root = Path(sys.argv[1])
routes = root / "routes/api.php"
source = routes.read_text(encoding="utf-8")

old = "Route::post('/gallery/{item}/publish', [GalleryManagementController::class, 'publish']);"
new = old[:-1] + "->middleware('can:review-communication');"

if new in source:
    print("Gallery publication review permission already enforced.")
elif source.count(old) == 1:
    if "'review-communication' => 'communication.review'" not in (root / "app/Providers/AppServiceProvider.php").read_text(encoding="utf-8"):
        raise SystemExit("The review-communication gate is missing; refusing to apply the route restriction.")
    source = source.replace(old, new, 1)
    routes.write_text(source, encoding="utf-8")
    print("Gallery publication now requires communication.review in addition to communication.manage.")
else:
    raise SystemExit(f"Expected exactly one gallery publish route; found {source.count(old)}. Refusing an unsafe patch.")
