from pathlib import Path
import sys

root = Path(sys.argv[1])
routes = root / "routes/api.php"

def patch(path, replacements):
    text = path.read_text(encoding="utf-8")
    for old, new in replacements:
        if new in text:
            continue
        if old not in text:
            raise SystemExit(f"Archive recovery patch anchor not found in {path}: {old[:90]!r}")
        text = text.replace(old, new, 1)
    path.write_text(text, encoding="utf-8")

mission = root / "app/Http/Controllers/Api/V1/MissionController.php"
project = root / "app/Http/Controllers/Api/V1/ProjectController.php"

patch(mission, [
    ("        if ($request->filled('country_id')) {",
     "        if ($request->boolean('archived')) {\n            $query->onlyTrashed();\n        }\n\n        if ($request->filled('country_id')) {"),
    ("        $mission->update(['status' => 'archived']);",
     "        $previousStatus = $mission->status;\n        $mission->update(['status' => 'archived']);"),
    ("            'safe_metadata' => ['reference' => $mission->reference],",
     "            'safe_metadata' => ['reference' => $mission->reference, 'previous_status' => $previousStatus],"),
    ("    private function rules(bool $creating = true): array",
     "    public function archived(Request $request): JsonResponse\n    {\n        $request->merge(['archived' => true]);\n        return $this->index($request);\n    }\n\n    public function restore(Request $request, int $id): JsonResponse\n    {\n        $record = Mission::withTrashed()->findOrFail($id);\n        $this->assertRecord($request, $record);\n        if (! $record->trashed()) {\n            return response()->json(['message' => 'Ce dossier est déjà actif.'], 409);\n        }\n        $archiveEvent = SystemAuditEvent::where('event_key', 'mission.archived')\n            ->where('subject_type', Mission::class)\n            ->where('subject_id', (string) $record->id)\n            ->latest('id')->first();\n        $previousStatus = data_get($archiveEvent?->safe_metadata, 'previous_status', 'planned');\n        $record->restore();\n        $record->update(['status' => $previousStatus]);\n        SystemAuditEvent::create([\n            'actor_user_id' => $request->user()->id,\n            'event_key' => 'mission.restored',\n            'subject_type' => Mission::class,\n            'subject_id' => (string) $record->id,\n            'safe_metadata' => ['reference' => $record->reference],\n            'created_at' => now(),\n        ]);\n        return response()->json(['message' => 'Dossier restauré.', 'mission' => $record->fresh()]);\n    }\n\n    private function rules(bool $creating = true): array")
]);

patch(project, [
    ("        if ($request->filled('status')) {",
     "        if ($request->boolean('archived')) {\n            $query->onlyTrashed();\n        }\n\n        if ($request->filled('status')) {"),
    ("    private function rules(bool $creating = true): array",
     "    public function archived(Request $request): JsonResponse\n    {\n        $request->merge(['archived' => true]);\n        return $this->index($request);\n    }\n\n    public function restore(Request $request, int $id): JsonResponse\n    {\n        $record = Project::withTrashed()->findOrFail($id);\n        $this->assertRecord($request, $record);\n        if (! $record->trashed()) {\n            return response()->json(['message' => 'Ce dossier est déjà actif.'], 409);\n        }\n        $record->restore();\n        $record->update(['is_public' => false]);\n        SystemAuditEvent::create([\n            'actor_user_id' => $request->user()->id,\n            'event_key' => 'project.restored',\n            'subject_type' => Project::class,\n            'subject_id' => (string) $record->id,\n            'safe_metadata' => ['reference' => $record->reference],\n            'created_at' => now(),\n        ]);\n        return response()->json(['message' => 'Dossier restauré.', 'project' => $record->fresh()]);\n    }\n\n    private function rules(bool $creating = true): array")
]);

patch(routes, [
    ("            Route::get('/', [MissionController::class, 'index']);",
     "            Route::get('/archived', [MissionController::class, 'archived']);\n            Route::post('/{id}/restore', [MissionController::class, 'restore'])->whereNumber('id');\n            Route::get('/', [MissionController::class, 'index']);"),
    ("            Route::get('/', [ProjectController::class, 'index']);",
     "            Route::get('/archived', [ProjectController::class, 'archived']);\n            Route::post('/{id}/restore', [ProjectController::class, 'restore'])->whereNumber('id');\n            Route::get('/', [ProjectController::class, 'index']);")
])

print("GLD archive listing and restore API routes installed.")
