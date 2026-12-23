from pathlib import Path
import re, sys

root = Path(sys.argv[1])
filesystems = root / "config/filesystems.php"
source = filesystems.read_text(encoding="utf-8")

def remove_disk(text, name):
    marker = "'" + name + "' =>"
    start = text.find(marker)
    if start < 0:
        return text
    line_start = text.rfind("\n", 0, start) + 1
    array_start = text.find("[", start + len(marker))
    if array_start < 0:
        raise SystemExit(f"Malformed {name} disk configuration.")
    depth = 0
    quote = None
    escaped = False
    end = None
    for i in range(array_start, len(text)):
        ch = text[i]
        if quote:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == quote:
                quote = None
            continue
        if ch in ("'", '"'):
            quote = ch
        elif ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
            if depth == 0:
                end = i + 1
                break
    if end is None:
        raise SystemExit(f"Unclosed {name} disk configuration.")
    if end < len(text) and text[end] == ",":
        end += 1
    if end < len(text) and text[end] == "\n":
        end += 1
    return text[:line_start] + text[end:]

# Replace any previous local-disk or malformed S3 definitions with known private S3 disks.
source = remove_disk(source, "financial_private")
source = remove_disk(source, "gld_media")

anchor = re.search(r"(?m)^(\s*)'disks'\s*=>\s*\[\s*$", source)
if not anchor:
    raise SystemExit("Cannot locate filesystems.disks array; refusing unsafe configuration edit.")
indent = anchor.group(1) + "    "
entries = f"""
{indent}'financial_private' => [
{indent}    'driver' => 's3',
{indent}    'key' => env('AWS_ACCESS_KEY_ID'),
{indent}    'secret' => env('AWS_SECRET_ACCESS_KEY'),
{indent}    'region' => env('AWS_REGION', env('AWS_DEFAULT_REGION', 'us-east-2')),
{indent}    'bucket' => env('AWS_BUCKET'),
{indent}    'endpoint' => env('AWS_ENDPOINT_URL_S3'),
{indent}    'use_path_style_endpoint' => env('AWS_USE_PATH_STYLE_ENDPOINT', true),
{indent}    'root' => env('GLD_FINANCIAL_ROOT', 'financial-private'),
{indent}    'visibility' => 'private',
{indent}    'throw' => true,
{indent}    'report' => true,
{indent}],
{indent}'gld_media' => [
{indent}    'driver' => 's3',
{indent}    'key' => env('AWS_ACCESS_KEY_ID'),
{indent}    'secret' => env('AWS_SECRET_ACCESS_KEY'),
{indent}    'region' => env('AWS_REGION', env('AWS_DEFAULT_REGION', 'us-east-2')),
{indent}    'bucket' => env('AWS_BUCKET'),
{indent}    'endpoint' => env('AWS_ENDPOINT_URL_S3'),
{indent}    'use_path_style_endpoint' => env('AWS_USE_PATH_STYLE_ENDPOINT', true),
{indent}    'root' => env('GLD_MEDIA_ROOT', 'gld-media'),
{indent}    'visibility' => 'private',
{indent}    'throw' => true,
{indent}    'report' => true,
{indent}],
"""
source = source[:anchor.end()] + entries + source[anchor.end():]

receipt_setting = re.search(r"(?m)^(\s*)'financial_receipts_disk'\s*=>.*$", source)
if receipt_setting:
    source = source[:receipt_setting.start()] + "    'financial_receipts_disk' => env('FINANCIAL_RECEIPTS_DISK', 'financial_private')," + source[receipt_setting.end():]
else:
    links = re.search(r"(?m)^(\s*)'links'\s*=>\s*\[", source)
    if not links:
        raise SystemExit("Cannot locate filesystems.links; cannot safely set financial receipt disk.")
    source = source[:links.start()] + "    'financial_receipts_disk' => env('FINANCIAL_RECEIPTS_DISK', 'financial_private'),\n" + source[links.start():]

filesystems.write_text(source, encoding="utf-8")

entrypoint = root / "docker/entrypoint.sh"
boot = entrypoint.read_text(encoding="utf-8")
start = boot.find("# Production must never fall back to the container's ephemeral filesystem")
end = boot.find("# Publish the public disk", start)
if start < 0 or end < 0:
    raise SystemExit("Cannot locate the Railway /data guard block in docker/entrypoint.sh.")

replacement = """# Production files and financial receipts must use the private Neon S3-compatible bucket.
if [ "__DOLLAR__{APP_ENV:-production}" = "production" ]; then
    test "__DOLLAR__{FINANCIAL_RECEIPTS_DISK:-financial_private}" = "financial_private" || { echo 'FATAL: FINANCIAL_RECEIPTS_DISK must be financial_private.' >&2; exit 1; }
    test -n "__DOLLAR__{AWS_ACCESS_KEY_ID:-}" || { echo 'FATAL: AWS_ACCESS_KEY_ID is not configured.' >&2; exit 1; }
    test -n "__DOLLAR__{AWS_SECRET_ACCESS_KEY:-}" || { echo 'FATAL: AWS_SECRET_ACCESS_KEY is not configured.' >&2; exit 1; }
    test -n "__DOLLAR__{AWS_BUCKET:-}" || { echo 'FATAL: AWS_BUCKET is not configured.' >&2; exit 1; }
    test -n "__DOLLAR__{AWS_ENDPOINT_URL_S3:-}" || { echo 'FATAL: AWS_ENDPOINT_URL_S3 is not configured.' >&2; exit 1; }
    test -n "__DOLLAR__{AWS_REGION:-}" || { echo 'FATAL: AWS_REGION is not configured.' >&2; exit 1; }
fi

""".replace("__DOLLAR__", chr(36))
boot = boot[:start] + replacement + boot[end:]
boot = re.sub(r"(?m)^# GLD persistent media volume permissions\nmkdir -p /data/gld-media\nchown -R www-data:www-data /data/gld-media\n", "", boot)
boot = boot.replace(
    "php artisan config:cache\nphp artisan route:cache",
    "export APP_URL=\"${RENDER_EXTERNAL_URL:-${APP_URL:-}}\"\nphp artisan config:cache\nphp artisan migrate --force\nphp artisan db:seed --class=CountryCatalogSeeder --force\nphp artisan db:seed --class=GldDigitalApplicationCatalogSeeder --force\nif [ -n \"${GLD_ADMIN_PASSWORD:-}\" ]; then\n    php artisan db:seed --class=GldInternationalAdminSeeder --force\nfi\nphp artisan route:cache",
    1,
)
entrypoint.write_text(boot, encoding="utf-8")

print("Neon S3 disks configured; Railway /data mount requirement removed.")
