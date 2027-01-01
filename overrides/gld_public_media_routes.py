from pathlib import Path
import re, sys

root = Path(sys.argv[1])
routes = root / "routes/api.php"
source = routes.read_text(encoding="utf-8")
marker = "GLD_PUBLIC_MEDIA_ROUTES_V4"

# Point any asset-ID delivery declaration to the single canonical controller.
line_pattern = re.compile(r"(?m)^(?P<indent>\\s*)Route::get\\((?P<quote>['\\"])(?P<path>[^'\\"]*/public/media/\\{(?:asset|assetId)\\})(?P=quote),\\s*\\[(?P<action>[^\\]]+)\\]\\)(?P<tail>[^;\\n]*;)")
matches = list(line_pattern.finditer(source))
if matches:
    for match in reversed(matches):
        action = r"[\\App\\Http\\Controllers\\Api\\V1\\Admin\\MediaUploadController::class, 'publicMediaAsset']"
        replacement = match.group("indent") + "Route::get(" + match.group("quote") + match.group("path") + match.group("quote") + ", " + action + ")" + match.group("tail")
        source = source[:match.start()] + replacement + source[match.end():]
    print(f"Repointed {len(matches)} existing asset-ID route(s) to MediaUploadController.")
else:
    fallback = r"\\Illuminate\\Support\\Facades\\Route::get('/v1/public/media/{assetId}', [\\App\\Http\\Controllers\\Api\\V1\\Admin\\MediaUploadController::class, 'publicMediaAsset'])->whereNumber('assetId');"
    if fallback not in source:
        source = source.rstrip() + "\\n\\n" + fallback + "\\n"
    print("Installed fallback public media delivery route.")

# The public-owner catalogue endpoint is shared by all sections, including youth.
if "publicOwnerMedia" not in source:
    source = source.rstrip() + r"""
\\Illuminate\\Support\\Facades\\Route::get('/v1/public/{ownerType}/{ownerId}/media', [\\App\\Http\\Controllers\\Api\\V1\\Admin\\MediaUploadController::class, 'publicOwnerMedia'])
    ->where('ownerType', 'mission|project|gallery|youth|youth-activities|course|event|news|testimony')
    ->whereNumber('ownerId');
"""

# Remove the legacy section/content/media delivery route completely.
legacy_pattern = re.compile(
    r"(?m)^[ \\t]*Route::get\\(\\s*['\\"][^'\\"]*/public/media/\\{section\\}/\\{contentId\\}/\\{mediaId\\}['\\"][^;]*;[ \\t]*(?:\\r?\\n)?"
)
source, legacy_removed = legacy_pattern.subn("", source)
print(f"Removed {legacy_removed} legacy section/content media delivery route(s).")

# Remove any other legacy direct-delivery variants; keep exactly one asset-ID URL.
duplicate_pattern = re.compile(
    r"(?m)^.*Route::get\\(\\s*['\\"][^'\\"]*/public/media/\\{(?:asset|mediaId|id)\\}['\\"].*?;\\s*\\n?"
)
source, removed = duplicate_pattern.subn("", source)
canonical_pattern = re.compile(
    r"(?m)^.*Route::get\\(\\s*['\\"][^'\\"]*/public/media/\\{assetId\\}['\\"]"
)
canonical = r"Route::get('/public/media/{assetId}', [\\App\\Http\\Controllers\\Api\\V1\\Admin\\MediaUploadController::class, 'publicMediaAsset'])->whereNumber('assetId');"
canonical_matches = list(canonical_pattern.finditer(source))
if not canonical_matches:
    source = source.rstrip() + "\\n" + canonical + "\\n"
elif len(canonical_matches) > 1:
    for match in reversed(canonical_matches[1:]):
        end = source.find("\\n", match.end())
        if end < 0:
            end = len(source)
        source = source[:match.start()] + source[end + 1:]
print(f"Removed {removed} duplicate asset-ID route(s); one canonical asset route retained.")

routes.write_text(source, encoding="utf-8")
print("Public media delivery now has one canonical route and one controller.")
