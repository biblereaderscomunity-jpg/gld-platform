from pathlib import Path
import re, sys

root = Path(sys.argv[1])
routes = (root / "routes/api.php").read_text(encoding="utf-8")
dash = root / "app/Http/Controllers/Api/V1/Admin/DashboardController.php"
view = root / "resources/views/dashboard.blade.php"

checks = {
    "events": ("GldEventController.php", r"events"),
    "international_reports": ("InternationalReportController.php", r"international[-_]reports"),
}
controller_dir = root / "app/Http/Controllers/Api/V1/Admin"
for key, (filename, route_pattern) in checks.items():
    if not (controller_dir / filename).is_file() or not re.search(route_pattern, routes, re.I):
        raise SystemExit(f"Existing controller or route missing for {key}; refusing to expose a dead dashboard module.")

s = dash.read_text(encoding="utf-8")
anchor = "['key' => 'communication', 'label' => 'Communication / actualités', 'permission' => 'communication.manage', 'endpoint' => '/api/v1/admin/news'],"
if anchor not in s:
    raise SystemExit("Dashboard module registry anchor not found.")
additions = []
if "'key' => 'events'" not in s:
    additions.append("            ['key' => 'events', 'label' => 'Événements', 'permission' => 'communication.manage', 'endpoint' => '/api/v1/admin/events'],")
if "'key' => 'international_reports'" not in s:
    additions.append("            ['key' => 'international_reports', 'label' => 'Rapports internationaux', 'permission' => 'communication.manage', 'endpoint' => '/api/v1/admin/international-reports'],")
if additions:
    s = s.replace(anchor, anchor + "\n" + "\n".join(additions), 1)
    dash.write_text(s, encoding="utf-8")

v = view.read_text(encoding="utf-8")
# Add the exact GET collection endpoints to the lazy subsection map.
if "international_reports:" not in v or "events:" not in v:
    m = re.search(r"(const\s+moduleViews\s*=\s*\{)", v)
    if not m:
        raise SystemExit("Lazy moduleViews map not found; refusing to guess its structure.")
    start = m.end()
    depth = 1
    i = start
    quote = None
    escaped = False
    while i < len(v) and depth:
        ch = v[i]
        if quote:
            if escaped: escaped = False
            elif ch == "\\": escaped = True
            elif ch == quote: quote = None
        else:
            if ch in ("'", '"', "`"): quote = ch
            elif ch == "{": depth += 1
            elif ch == "}": depth -= 1
        i += 1
    if depth:
        raise SystemExit("Could not safely locate end of moduleViews map.")
    entries = []
    if "events:" not in v:
        entries.append(" events:[['Événements','/api/v1/admin/events']],")
    if "international_reports:" not in v:
        entries.append(" international_reports:[['Rapports internationaux','/api/v1/admin/international-reports']],")
    separator = "" if v[:i-1].rstrip().endswith(",") else ","\n    v = v[:i-1] + separator + "".join(entries) + v[i-1:]
    view.write_text(v, encoding="utf-8")

print("GLD events and international reports modules wired to their existing GET endpoints.")
