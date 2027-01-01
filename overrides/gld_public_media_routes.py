from pathlib import Path
import re, sys

root = Path(sys.argv[1])
routes = root / "routes/api.php"
source = routes.read_text(encoding="utf-8")
marker = "GLD_PUBLIC_MEDIA_ROUTES_V2"
if marker not in source:
    import_line = "use App\\Http\\Controllers\\Api\\V1\\Admin\\MediaUploadController;"
    if import_line not in source:
        # Use a fully-qualified class name in route declarations; no import required.
        controller = r"\\App\\Http\\Controllers\\Api\\V1\\Admin\\MediaUploadController"
    else:
        controller = r"\\App\\Http\\Controllers\\Api\\V1\\Admin\\MediaUploadController"
    additions = r"""
// GLD_PUBLIC_MEDIA_ROUTES_V2 — one public delivery route for all published media.
\\Illuminate\\Support\\Facades\\Route::get('/v1/public/media/{assetId}', [\\App\\Http\\Controllers\\Api\\V1\\Admin\\MediaUploadController::class, 'publicMediaAsset'])->whereNumber('assetId');
\\Illuminate\\Support\\Facades\\Route::get('/v1/public/{ownerType}/{ownerId}/media', [\\App\\Http\\Controllers\\Api\\V1\\Admin\\MediaUploadController::class, 'publicOwnerMedia'])
    ->where('ownerType', 'mission|project|gallery|youth|youth-activities|course|event|news|testimony')
    ->whereNumber('ownerId');
\\Illuminate\\Support\\Facades\\Route::get('/v1/public/resources/{resourceId}/media', [\\App\\Http\\Controllers\\Api\\V1\\Admin\\MediaUploadController::class, 'publicResourceMedia'])->whereNumber('resourceId');
\\Illuminate\\Support\\Facades\\Route::get('/v1/public/resource-files/{file}', [\\App\\Http\\Controllers\\Api\\V1\\Admin\\MediaUploadController::class, 'resourceFile'])->whereNumber('file');
\\Illuminate\\Support\\Facades\\Route::get('/v1/public/gallery-media/{itemId}/{index}', [\\App\\Http\\Controllers\\Api\\V1\\Admin\\MediaUploadController::class, 'galleryFile'])->whereNumber('itemId')->whereNumber('index');
"""
    source = source.rstrip() + "\n\n" + additions + "\n// " + marker + "\n"
    routes.write_text(source, encoding="utf-8")
    print("Installed canonical public media routes after the existing API groups.")
else:
    print("Canonical public media routes already installed.")
