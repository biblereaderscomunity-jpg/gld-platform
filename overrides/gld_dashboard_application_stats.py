from pathlib import Path
import sys

root = Path(sys.argv[1])
controller = root / "app/Http/Controllers/Api/V1/Admin/DashboardController.php"
view = root / "resources/views/dashboard.blade.php"
if not controller.is_file() or not view.is_file():
    raise SystemExit("GLD application statistics: required dashboard source is missing.")

source = controller.read_text(encoding="utf-8")
old = "'digital_applications_active' => DB::table('digital_applications')->where('status', 'active')->count(),"
new = "'digital_applications_active' => DB::table('digital_applications')->where('status', 'published')->count(),"
if new not in source:
    if source.count(old) != 1:
        raise SystemExit("GLD application statistics: expected exactly one legacy status query.")
    source = source.replace(old, new, 1)
    controller.write_text(source, encoding="utf-8")

source = view.read_text(encoding="utf-8")
old_label = "['Applications actives',s.resources.digital_applications_active]"
new_label = "['Applications publiées',s.resources.digital_applications_active]"
if new_label not in source:
    if source.count(old_label) != 1:
        raise SystemExit("GLD application statistics: expected exactly one dashboard label.")
    source = source.replace(old_label, new_label, 1)
    view.write_text(source, encoding="utf-8")

print("GLD dashboard application KPI now counts published catalogue entries.")
