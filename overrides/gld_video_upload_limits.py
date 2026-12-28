from pathlib import Path
import re
import sys

root = Path(sys.argv[1])

# Permit practical video files without changing approval or ownership rules.
for rel in [
    "app/Http/Controllers/Api/V1/Admin/MediaUploadController.php",
    "app/Http/Controllers/Api/V1/Admin/MediaAssetController.php",
    "app/Http/Controllers/Api/V1/Admin/ContentMediaController.php",
]:
    path = root / rel
    if not path.exists():
        continue
    source = path.read_text(encoding="utf-8")
    source = source.replace("max:15360", "max:102400")
    path.write_text(source, encoding="utf-8")

view = root / "resources/views/dashboard.blade.php"
source = view.read_text(encoding="utf-8")
source = source.replace("15*1024*1024", "100*1024*1024")
source = source.replace("15 Mo maximum", "100 Mo maximum")
source = source.replace("15 Mo)", "100 Mo)")
source = source.replace("15 Mo ·", "100 Mo ·")
view.write_text(source, encoding="utf-8")

# PHP-FPM request limits: 100 MB media plus multipart overhead.
pool = root / "docker/php-fpm/zz-gld.conf"
p = pool.read_text(encoding="utf-8")
marker = "; GLD_VIDEO_UPLOAD_LIMITS_V1"
if marker not in p:
    p += "\n" + marker + "\n"
    p += "php_admin_value[upload_max_filesize] = 100M\n"
    p += "php_admin_value[post_max_size] = 105M\n"
    p += "php_admin_value[max_execution_time] = 300\n"
    p += "php_admin_value[max_input_time] = 300\n"
    p += "request_terminate_timeout = 300s\n"
pool.write_text(p, encoding="utf-8")

# Nginx must accept the same multipart body size.
nginx = root / "docker/nginx/default.conf.template"
n = nginx.read_text(encoding="utf-8")
if re.search(r"(?m)^\s*client_max_body_size\s+", n):
    n = re.sub(r"(?m)^\s*client_max_body_size\s+[^;]+;", "    client_max_body_size 105m;", n, count=1)
else:
    m = re.search(r"(?m)^(\s*server\s*\{)", n)
    if not m:
        raise SystemExit("Nginx server block not found; cannot safely raise media upload limit.")
    n = n[:m.end()] + "\n    client_max_body_size 105m;" + n[m.end():]
nginx.write_text(n, encoding="utf-8")

print("GLD media upload limit set to 100 MB across Laravel, PHP-FPM and Nginx.")
