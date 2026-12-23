from pathlib import Path
import base64
import gzip
import subprocess
import sys

root = Path(sys.argv[1])
encoded = Path("/tmp/gld_applications_module_upgrade.py.gz.b64")
script = Path("/tmp/gld_applications_module_upgrade.py")
script.write_bytes(gzip.decompress(base64.b64decode(encoded.read_bytes())))

result = subprocess.run(
    [sys.executable, str(script), str(root)],
    text=True,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
)
if result.stdout:
    print(result.stdout, end="" if result.stdout.endswith("\n") else "\n")
if result.returncode == 0:
    raise SystemExit(0)

known_anchor_message = "GLD applications: API route group anchor missing or already upgraded."
if known_anchor_message not in result.stdout:
    raise SystemExit(result.returncode)

# The source archive may already contain the API integration, with a route-group
# layout that differs from the historical patch's exact insertion anchor.
routes_dir = root / "routes"
route_sources = [
    p for p in routes_dir.glob("*.php")
    if p.is_file()
]
route_text = "\n".join(p.read_text(encoding="utf-8") for p in route_sources)
admin_controller = root / "app/Http/Controllers/Api/V1/Admin/DigitalApplicationController.php"
public_controller = root / "app/Http/Controllers/Api/V1/Public/DigitalApplicationController.php"
model = root / "app/Models/DigitalApplication.php"

required = {
    "admin API controller": admin_controller,
    "public API controller": public_controller,
    "DigitalApplication model": model,
}
missing = [label for label, path in required.items() if not path.is_file()]
has_route = "digital-applications" in route_text.lower()
has_controller_route = "DigitalApplicationController" in route_text
if missing or not has_route or not has_controller_route:
    details = []
    if missing:
        details.append("missing " + ", ".join(missing))
    if not has_route:
        details.append("no digital-applications route declaration")
    if not has_controller_route:
        details.append("no DigitalApplicationController route binding")
    raise SystemExit(
        "GLD applications: historical route anchor is absent and existing API "
        "integration could not be verified (" + "; ".join(details) + ")."
    )

print(
    "GLD applications: historical route anchor differs, but existing admin/public "
    "controllers, model and API route bindings are present; keeping the existing "
    "integration without duplicating routes."
)
