from pathlib import Path
import re, sys

root = Path(sys.argv[1])
filesystems = root / "config/filesystems.php"
source = filesystems.read_text(encoding="utf-8")

# Remove the earlier malformed/local-only gld_media line, if present.
lines = source.splitlines()
lines = [line for line in lines if "'gld_media' =>" not in line]
source = "\n".join(lines) + ("\n" if source.endswith("\n") else "")

disk_anchor = re.search(r"(?m)^(\s*)'disks'\s*=>\s*\[\s*$", source)
if not disk_anchor:
    raise SystemExit("Cannot locate filesystems.disks array; refusing unsafe configuration edit.")
indent = disk_anchor.group(1) + "    "
if "'financial_private' =>" not in source:
    disks = f""" 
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
    pos = disk_anchor.end()
    source = source[:pos] + disks + source[pos:]
elif "'gld_media' =>" not in source:
    raise SystemExit("financial_private exists but gld_media is missing; refusing a partial repair.")

if "'financial_receipts_disk' =>" not in source:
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
if [ "\${APP_ENV:-production}" = "production" ]; then
    test "\${FINANCIAL_RECEIPTS_DISK:-financial_private}" = "financial_private" || { echo 'FATAL: FINANCIAL_RECEIPTS_DISK must be financial_private.' >&2; exit 1; }
    test -n "\${AWS_ACCESS_KEY_ID:-}" || { echo 'FATAL: AWS_ACCESS_KEY_ID is not configured.' >&2; exit 1; }
    test -n "\${AWS_SECRET_ACCESS_KEY:-}" || { echo 'FATAL: AWS_SECRET_ACCESS_KEY is not configured.' >&2; exit 1; }
    test -n "\${AWS_BUCKET:-}" || { echo 'FATAL: AWS_BUCKET is not configured.' >&2; exit 1; }
    test -n "\${AWS_ENDPOINT_URL_S3:-}" || { echo 'FATAL: AWS_ENDPOINT_URL_S3 is not configured.' >&2; exit 1; }
    test -n "\${AWS_REGION:-}" || { echo 'FATAL: AWS_REGION is not configured.' >&2; exit 1; }
fi

"""
boot = boot[:start] + replacement + boot[end:]
boot = boot.replace("# GLD persistent media volume permissions\nmkdir -p /data/gld-media\nchown -R www-data:www-data /data/gld-media\n", "")
entrypoint.write_text(boot, encoding="utf-8")

print("Neon S3 disks configured; Railway /data mount requirement removed.")
