from pathlib import Path
import re, sys

root = Path(sys.argv[1])
routes = root / "routes/api.php"
source = routes.read_text(encoding="utf-8")
marker = "GLD_PUBLIC_MEDIA_ROUTES_V4"

# The previous media overlay registered a second route using a different controller.
# Repoint the existing route itself so Laravel cannot dispatch to the legacy handler.
line_pattern = re.compile(r"(?m)^(?P<indent>\s*)Route::get\((?P<quote>['\"])(?P<path>[^'\"]*/public/media/\{(?:asset|assetId)\})(?P=quote),\s*\[(?P<action>[^\]]+)\]\)(?P<tail>[^;\n]*;)")
matches = list(line_pattern.finditer(source))
if matches:
    for match in reversed(matches):
        action = r"[\App\Http\Controllers\Api\V1\Admin\MediaUploadController::class, 'publicMediaAsset']"
        replacement = match.group("indent") + "Route::get(" + match.group("quote") + match.group("path") + match.group("quote") + ", " + action + ")" + match.group("tail")
        source = source[:match.start()] + replacement + source[match.end():]
    print(f"Repointed {len(matches)} existing public media route(s) to MediaUploadController.")
else:
    fallback = r"\Illuminate\Support\Facades\Route::get('/v1/public/media/{assetId}', [\App\Http\Controllers\Api\V1\Admin\MediaUploadController::class, 'publicMediaAsset'])->whereNumber('assetId');"
    if fallback not in source:
        source = source.rstrip() + "\n\n" + fallback + "\n"
    print("Installed fallback public media delivery route.")

# The public-owner catalogue endpoint is shared by all sections, including youth.
if "publicOwnerMedia" not in source:
    source = source.rstrip() + r"""

\Illuminate\Support\Facades\Route::get('/v1/public/{ownerType}/{ownerId}/media', [\App\Http\Controllers\Api\V1\Admin\MediaUploadController::class, 'publicOwnerMedia'])
    ->where('ownerType', 'mission|project|gallery|youth|youth-activities|course|event|news|testimony')
    ->whereNumber('ownerId');
"""
if marker not in source:
    source += "\n// " + marker + "\n"

# Remove the legacy duplicate asset route. Keep exactly one delivery URL:
# /api/v1/public/media/{assetId}. All media owners share that same handler.
duplicate_pattern = re.compile(
    r"(?m)^.*Route::get\\(\\s*['\"][^'\"]*/public/media/\\{asset\\}['\"].*?;\\s*\\n?"
)
source, removed = duplicate_pattern.subn("", source)
# Also remove any stale route using another parameter name, then ensure canonical exists.
stale_pattern = re.compile(
    r"(?m)^.*Route::get\\(\\s*['\"][^'\"]*/public/media/\\{(?!assetId\\})[^}]+\\}['\"].*?;\\s*\\n?"
)
source, stale_removed = stale_pattern.subn("", source)
canonical_pattern = re.compile(
    r"(?m)^.*Route::get\\(\\s*['\"][^'\"]*/public/media/\\{assetId\\}['\"].*?;.*$"
)
canonical = r"Route::get('/public/media/{assetId}', [\\App\\Http\\Controllers\\Api\\V1\\Admin\\MediaUploadController::class, 'publicMediaAsset'])->whereNumber('assetId');"
canonical_matches = list(canonical_pattern.finditer(source))
if not canonical_matches:
    source = source.rstrip() + "\\n" + canonical + "\\n"
elif len(canonical_matches) > 1:
    for match in reversed(canonical_matches[1:]):
        source = source[:match.start()] + source[match.end():]
print(f"Removed {removed + stale_removed} legacy duplicate media delivery route(s); retained one canonical asset route.")

routes.write_text(source, encoding="utf-8")
print("Public media routes now use one canonical controller.")
