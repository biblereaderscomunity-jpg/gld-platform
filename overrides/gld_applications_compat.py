from pathlib import Path
import re

root = Path("/src/app")
p=Path("/tmp/gld_applications_module_upgrade.py")
source=p.read_text(encoding="utf-8")

start=source.find('old = """        Route::middleware')
end=source.find('public_anchor = ', start)
if start < 0 or end < 0:
    raise SystemExit("Cannot locate GLD applications API route patch block.")

replacement=r'''
routes = root / "routes/api.php"
s = routes.read_text(encoding="utf-8")
group = re.search(
    r"(Route::middleware\('can:manage-digital-applications'\)->prefix\('admin'\)->group\(function \(\) \{\s*\n)(.*?)(\n\s*\}\);)",
    s,
    flags=re.S,
)
if not group:
    raise SystemExit("GLD applications: permission-protected admin route group missing.")
body = group.group(2)
static_routes = [
    "            Route::get('/digital-applications/summary', [AdminDigitalApplicationController::class, 'summary']);",
    "            Route::get('/digital-applications/assignees', [AdminDigitalApplicationController::class, 'assignees']);",
    "            Route::get('/digital-applications/usage', [AdminDigitalApplicationController::class, 'usage']);",
]
for route in static_routes:
    if route not in body:
        marker = "            Route::get('/digital-applications',"
        if marker in body:
            body = body.replace(marker, route + "\n" + marker, 1)
        else:
            body = route + "\n" + body

release_routes = [
    "            Route::get('/digital-applications/{digitalApplication}/releases', [AdminDigitalApplicationController::class, 'releases']);",
    "            Route::post('/digital-applications/{digitalApplication}/releases', [AdminDigitalApplicationController::class, 'storeRelease']);",
]
for route in release_routes:
    if route not in body:
        marker = "            Route::patch('/digital-applications/{digitalApplication}',"
        if marker in body:
            body = body.replace(marker, route + "\n" + marker, 1)
        else:
            body += "\n" + route

base_routes = [
    "            Route::get('/digital-applications', [AdminDigitalApplicationController::class, 'index']);",
    "            Route::post('/digital-applications', [AdminDigitalApplicationController::class, 'store']);",
    "            Route::patch('/digital-applications/{digitalApplication}', [AdminDigitalApplicationController::class, 'update']);",
    "            Route::put('/digital-applications/{digitalApplication}/translations', [AdminDigitalApplicationController::class, 'saveTranslation']);",
]
for route in base_routes:
    if route not in body:
        body += "\n" + route

s = s[:group.start(2)] + body + s[group.end(2):]
routes.write_text(s, encoding="utf-8")
'''
source=source[:start]+replacement+source[end:]
p.write_text(source,encoding="utf-8")
view = root / "resources/views/dashboard.blade.php"
dashboard = view.read_text(encoding="utf-8")
if "async function openApplicationsManagement()" not in dashboard:
    open_module = "async function openModule(index){"
    if dashboard.count(open_module) != 1:
        raise SystemExit("GLD applications: dashboard openModule anchor missing.")
    placeholder = """async function openApplicationsManagement(){
 return openModule(window.gldModules.findIndex(m=>(m.key||'').toLowerCase()==='applications'));
}

"""
    dashboard = dashboard.replace(open_module, placeholder + open_module, 1)
dispatch = " if((m.key||'').toLowerCase()==='contacts') return openContactsManagement();"
if "toLowerCase()==='applications') return openApplicationsManagement();" not in dashboard:
    if dashboard.count(dispatch) != 1:
        raise SystemExit("GLD applications: dashboard module dispatch anchor missing.")
    dashboard = dashboard.replace(dispatch, dispatch + "\n if((m.key||'').toLowerCase()==='applications') return openApplicationsManagement();", 1)
view.write_text(dashboard, encoding="utf-8")
print("GLD applications admin routes now merge additively without replacing the existing group.")
