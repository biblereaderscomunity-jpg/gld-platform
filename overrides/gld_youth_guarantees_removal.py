from pathlib import Path
import re

ROOT = Path("/src/app")
VIEW = ROOT / "resources/views/dashboard.blade.php"
CONTROLLER = ROOT / "app/Http/Controllers/Api/V1/Youth/YouthActivityController.php"
ROUTES = ROOT / "routes/api.php"

def replace_once(source, old, new, label):
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"GLD youth cleanup: expected exactly one {label}, found {count}; no partial patch accepted.")
    return source.replace(old, new, 1)

view = VIEW.read_text(encoding="utf-8")
view = replace_once(view,
    " if(path==='/api/v1/admin/youth-activities'&&['draft','submitted'].includes(status))add('Configurer les garanties','safeguards');\n",
    "", "youth guarantee button")
view = replace_once(view,
    " if(path==='/api/v1/admin/youth-activities'&&status==='draft')add('Soumettre après garanties','submit');",
    " if(path==='/api/v1/admin/youth-activities'&&status==='draft')add('Soumettre','submit');",
    "youth submit button")
view = replace_once(view,
    " if(path==='/api/v1/admin/youth-activities'&&action==='safeguards'){openSafeguardsForm(button,id);return;}\n",
    "", "youth safeguards action handler")
start = view.find("function openSafeguardsForm(button,id){")
end = view.find("function renderRecords(target,records,path){", start)
if start < 0 or end < 0 or view.count("function openSafeguardsForm(button,id){") != 1:
    raise SystemExit("GLD youth cleanup: safeguards form boundaries not found uniquely; no partial patch accepted.")
view = view[:start] + view[end:]
if re.search(r"garanties|safeguards|openSafeguardsForm", view, re.I):
    raise SystemExit("GLD youth cleanup: guarantee UI references remain in dashboard.")
VIEW.write_text(view, encoding="utf-8")

controller = CONTROLLER.read_text(encoding="utf-8")
controller = replace_once(controller, "use Illuminate\\Support\\Facades\\DB;\n", "", "DB import")
controller = replace_once(controller, "YouthActivity::query()->with('safeguards')", "YouthActivity::query()", "safeguards eager loading")
old_store = """        $activity = DB::transaction(function () use ($request, $data) {
            $activity = YouthActivity::create($data + [
                'created_by' => $request->user()->id,
                'status' => 'draft',
            ]);
            $activity->safeguards()->create([]);
            return $activity->load('safeguards');
        });

        return response()->json($activity, 201);"""
new_store = """        $activity = YouthActivity::create($data + [
            'created_by' => $request->user()->id,
            'status' => 'draft',
        ]);

        return response()->json($activity, 201);"""
controller = replace_once(controller, old_store, new_store, "youth activity creation")
start = controller.find("    public function updateSafeguards(Request $request, YouthActivity $activity)\n")
end = controller.find("    public function recordAttendance(Request $request, YouthActivity $activity)\n", start)
if start < 0 or end < 0 or controller.count("public function updateSafeguards") != 1:
    raise SystemExit("GLD youth cleanup: safeguards API method boundaries not found uniquely.")
controller = controller[:start] + controller[end:]
old_submit = """        $s = $activity->safeguards;
        abort_unless($s && $s->responsible_adult && $s->safeguarding_lead, 422, 'Un adulte responsable et un référent de protection doivent être désignés.');
        abort_unless($s->risk_assessment_completed && $s->supervision_plan_confirmed, 422, 'L’évaluation des risques et le plan de supervision doivent être confirmés.');
        abort_unless($s->school_authorization !== 'pending' && $s->school_authorization !== 'refused', 422, 'L’autorisation scolaire doit être obtenue ou déclarée non applicable.');

        if ($activity->activity_type === 'school_visit') {
            abort_unless($s->school_authorization === 'obtained', 422, 'Une intervention scolaire exige une autorisation scolaire obtenue.');
        }
        if ($activity->minors_expected) {
            abort_unless($s->guardian_consent_process === 'completed', 422, 'Le consentement des parents ou tuteurs doit être confirmé pour les mineurs.');
        } else {
            abort_unless($s->guardian_consent_process === 'not_applicable', 422, 'Le consentement parental ne peut être déclaré non applicable que si aucun mineur n’est attendu.');
        }

        $activity->update(['status' => 'submitted', 'submitted_at' => now()]);
        return $activity->refresh()->load('safeguards');"""
new_submit = """        $activity->update(['status' => 'submitted', 'submitted_at' => now()]);
        return $activity->refresh();"""
controller = replace_once(controller, old_submit, new_submit, "submission safeguards gate")
old_approve = """        $s = $activity->safeguards;
        abort_unless($s && $s->photo_video_consent !== 'partial' && $s->photo_video_consent !== 'not_collected', 422, 'Le statut du consentement photo/vidéo doit être réglé avant approbation.');
        $activity->update(['status' => 'approved', 'approved_by' => $request->user()->id, 'approved_at' => now()]);
        $s->update(['reviewed_by' => $request->user()->id, 'reviewed_at' => now()]);

        return $activity->refresh()->load('safeguards');"""
new_approve = """        $activity->update(['status' => 'approved', 'approved_by' => $request->user()->id, 'approved_at' => now()]);
        return $activity->refresh();"""
controller = replace_once(controller, old_approve, new_approve, "approval safeguards gate")
old_relation = "return $activity->refresh()->load('safeguards');"
if controller.count(old_relation) != 1:
    raise SystemExit(f"GLD youth cleanup: expected 1 remaining safeguards response relation, found {controller.count(old_relation)}.")
controller = controller.replace(old_relation, "return $activity->refresh();")
if re.search(r"updateSafeguards|safeguards|responsible_adult|guardian_consent_process|photo_video_consent|risk_assessment_completed", controller, re.I):
    raise SystemExit("GLD youth cleanup: guarantee workflow references remain in controller.")
CONTROLLER.write_text(controller, encoding="utf-8")

routes = ROUTES.read_text(encoding="utf-8")
routes = replace_once(routes,
    "            Route::patch('/{activity}/safeguards', [AdminYouthActivityController::class, 'updateSafeguards']);\n",
    "", "youth safeguards API route")
ROUTES.write_text(routes, encoding="utf-8")

print("GLD youth guarantee configuration and submission/approval gates removed.")
