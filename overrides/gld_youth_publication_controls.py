from pathlib import Path
import re, subprocess

root = Path("/src/app")
view = root / "resources/views/dashboard.blade.php"
routes = root / "routes/api.php"
candidates = [
    root / "app/Http/Controllers/Api/V1/Youth/YouthActivityController.php",
    root / "app/Http/Controllers/Api/V1/Admin/YouthActivityController.php",
]
controller = next((p for p in candidates if p.exists()), None)
if controller is None:
    raise SystemExit("GLD youth publication: existing YouthActivityController not found.")

php = controller.read_text(encoding="utf-8")
if "function publish(" not in php:
    method = r'''
    public function publish(Request $request, YouthActivity $activity)
    {
        $this->assertRecord($request, $activity);
        $activity->update([
            'status' => 'approved',
            'approved_by' => $request->user()->id,
            'approved_at' => now(),
        ]);
        return $activity->refresh();
    }

    public function unpublish(Request $request, YouthActivity $activity)
    {
        $this->assertRecord($request, $activity);
        abort_unless($activity->status === 'approved', 422, 'Seule une activité publiée peut être dépubliée.');
        $activity->update([
            'status' => 'submitted',
            'approved_by' => null,
            'approved_at' => null,
        ]);
        return response()->json([
            'message' => 'Activité dépubliée. La fiche et ses médias sont conservés.',
            'activity' => $activity->refresh(),
        ]);
    }
'''
    pos = php.rfind("}")
    if pos < 0:
        raise SystemExit("GLD youth publication: controller class end not found.")
    php = php[:pos] + method + php[pos:]
    controller.write_text(php, encoding="utf-8")

route_source = routes.read_text(encoding="utf-8")
if "YouthActivityController::class, 'publish'" not in route_source:
    lines = route_source.splitlines()
    starts = [i for i, value in enumerate(lines) if "Route::post" in value and "{activity}" in value and "approve" in value]
    if len(starts) != 1:
        raise SystemExit(f"GLD youth publication: expected one existing youth approve route, found {len(starts)}.")
    first = starts[0]
    last = first
    while last < len(lines) and ";" not in lines[last]:
        last += 1
    if last >= len(lines):
        raise SystemExit("GLD youth publication: existing approve route statement is incomplete.")
    statement = "\\n".join(lines[first:last + 1])
    class_start = statement.find("[") + 1
    class_end = statement.find(",", class_start)
    route_class = statement[class_start:class_end].strip()
    indent = lines[first][:len(lines[first]) - len(lines[first].lstrip())]
    extra = (
        "\\n" + indent + "Route::post('/{activity}/publish', [" + route_class + ", 'publish']);" +
        "\\n" + indent + "Route::post('/{activity}/unpublish', [" + route_class + ", 'unpublish']);"
    )
    insert_at = sum(len(value) + 1 for value in lines[:last + 1]) - 1
    route_source = route_source[:insert_at] + extra + route_source[insert_at:]
    routes.write_text(route_source, encoding="utf-8")



source = view.read_text(encoding="utf-8")
action_lines = [line for line in source.splitlines() if "const add=" in line and "actions.push" in line]
actions = """
 if(path==='/api/v1/admin/youth-activities'&&status!=='approved')add('Publier','publish');
 if(path==='/api/v1/admin/youth-activities'&&status==='approved')add('Dépublier','unpublish');"""
if "path==='/api/v1/admin/youth-activities'&&status!=='approved'" not in source:
    if len(action_lines) != 1:
        raise SystemExit(f"GLD youth publication: expected one dashboard action renderer, found {len(action_lines)}.")
    source = source.replace(action_lines[0], action_lines[0] + actions, 1)


route_anchor = " if(!url)return;"
dispatch = """
 if(path==='/api/v1/admin/youth-activities'&&['publish','unpublish'].includes(action)){url=path+'/'+id+'/'+action;}
"""
if "['publish','unpublish'].includes(action)" not in source:
    if source.count(route_anchor) != 1:
        raise SystemExit("GLD youth publication: dashboard action-dispatch anchor missing or ambiguous.")
    source = source.replace(route_anchor, dispatch + "\n" + route_anchor, 1)

scripts = re.findall(r"<script\b[^>]*>(.*?)</script>", source, re.S | re.I)
if len(scripts) != 1:
    raise SystemExit(f"GLD youth publication: expected one dashboard script, found {len(scripts)}.")
check = Path("/tmp/gld-youth-publication-controls.js")
check.write_text(scripts[0], encoding="utf-8")
subprocess.run(["node", "--check", str(check)], check=True)
view.write_text(source, encoding="utf-8")
print("GLD youth activity publication controls installed: direct publish/unpublish, reversible, media retained.")
print("Dashboard JavaScript syntax OK.")
