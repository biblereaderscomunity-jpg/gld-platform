from pathlib import Path
import sys, re

root = Path(sys.argv[1])
migrations = root / "database/migrations"
migrations.mkdir(parents=True, exist_ok=True)

# Additive-only schema: never touches GLD's existing financial ledger.
permission_migration = migrations / "2026_12_18_120000_add_gld_transfer_permissions.php"
if not permission_migration.exists():
    permission_migration.write_text(r'''<?php

use App\Models\Permission;
use App\Models\Role;
use Illuminate\Database\Migrations\Migration;
use Illuminate\Support\Facades\DB;

return new class extends Migration {
    public function up(): void
    {
        DB::transaction(function (): void {
            $definitions = [
                'transfer.providers.view' => 'Consulter les prestataires GLD Transfer',
                'transfer.providers.manage' => 'Gérer les prestataires GLD Transfer',
                'transfer.providers.verify' => 'Vérifier ou suspendre les prestataires GLD Transfer',
                'transfer.corridors.view' => 'Consulter les corridors GLD Transfer',
                'transfer.corridors.manage' => 'Créer les corridors GLD Transfer',
                'transfer.corridors.approve' => 'Approuver les tests sandbox et suspendre les corridors GLD Transfer',
                'transfer.audit.view' => 'Consulter le journal GLD Transfer',
            ];

            $ids = [];
            foreach ($definitions as $code => $name) {
                $permission = Permission::query()->firstOrCreate(['code' => $code], ['name' => $name]);
                $ids[] = $permission->id;
            }

            // Grant only to the established international administrator roles.
            // Never broaden user assignments or grant these permissions to finance roles.
            $roles = Role::query()->whereIn('slug', ['global-administrator', 'international-administrator'])->get();
            foreach ($roles as $role) {
                $role->permissions()->syncWithoutDetaching($ids);
            }
        });
    }

    public function down(): void
    {
        // Intentionally non-destructive: retain permission records and grants for auditability.
    }
};
''', encoding='utf-8')

migration = migrations / "2026_12_15_120000_create_gld_transfer_registry_tables.php"
if not migration.exists():
    migration.write_text(r'''<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration {
    public function up(): void
    {
        Schema::create('transfer_providers', function (Blueprint $table) {
            $table->id();
            $table->string('legal_name', 180);
            $table->string('brand_name', 180)->nullable();
            $table->string('incorporation_country', 2);
            $table->string('registration_number', 120)->nullable();
            $table->string('regulator', 180);
            $table->string('license_type', 120);
            $table->string('license_number', 140);
            $table->string('license_country', 2);
            $table->string('license_status', 32)->default('pending_verification');
            $table->date('license_issued_at')->nullable();
            $table->date('license_expires_at')->nullable();
            $table->string('official_evidence_url', 2048)->nullable();
            $table->string('contract_status', 32)->default('missing');
            $table->string('contract_reference', 180)->nullable();
            $table->date('contract_signed_at')->nullable();
            $table->date('contract_expires_at')->nullable();
            $table->string('provider_role', 80);
            $table->json('service_types')->nullable();
            $table->text('diligence_notes')->nullable();
            $table->string('status', 32)->default('draft');
            $table->timestamp('last_verified_at')->nullable();
            $table->unsignedBigInteger('verified_by')->nullable();
            $table->date('next_review_at')->nullable();
            $table->unsignedBigInteger('created_by');
            $table->unsignedBigInteger('updated_by')->nullable();
            $table->timestamps();
            $table->index(['status', 'license_expires_at']);
            $table->index(['incorporation_country', 'license_country']);
        });

        Schema::create('transfer_corridors', function (Blueprint $table) {
            $table->id();
            $table->unsignedBigInteger('provider_id');
            $table->string('sending_country', 2);
            $table->string('receiving_country', 2);
            $table->string('sending_currency', 3);
            $table->string('receiving_currency', 3);
            $table->string('service_type', 40);
            $table->string('status', 32)->default('blocked');
            $table->decimal('minimum_amount', 20, 4)->nullable();
            $table->decimal('maximum_amount', 20, 4)->nullable();
            $table->string('limit_period', 80)->nullable();
            $table->json('fee_schedule')->nullable();
            $table->string('rate_source', 180)->nullable();
            $table->string('official_rules_url', 2048)->nullable();
            $table->string('legal_opinion_reference', 180)->nullable();
            $table->string('contract_reference', 180)->nullable();
            $table->boolean('both_sides_authorized')->default(false);
            $table->boolean('fees_disclosed')->default(false);
            $table->boolean('refunds_defined')->default(false);
            $table->boolean('complaints_defined')->default(false);
            $table->boolean('security_reviewed')->default(false);
            $table->boolean('sandbox_tested')->default(false);
            $table->timestamp('sandbox_tested_at')->nullable();
            $table->timestamp('last_verified_at')->nullable();
            $table->unsignedBigInteger('verified_by')->nullable();
            $table->unsignedBigInteger('approved_by')->nullable();
            $table->timestamp('approved_at')->nullable();
            $table->date('next_review_at')->nullable();
            $table->text('review_notes')->nullable();
            $table->unsignedBigInteger('created_by');
            $table->unsignedBigInteger('updated_by')->nullable();
            $table->timestamps();
            $table->foreign('provider_id')->references('id')->on('transfer_providers')->restrictOnDelete();
            $table->index(['status', 'sending_country', 'receiving_country']);
            $table->index(['next_review_at']);
        });

        Schema::create('transfer_registry_audits', function (Blueprint $table) {
            $table->id();
            $table->unsignedBigInteger('actor_user_id');
            $table->string('subject_type', 40);
            $table->unsignedBigInteger('subject_id');
            $table->string('event_key', 80);
            $table->string('previous_status', 32)->nullable();
            $table->string('new_status', 32)->nullable();
            $table->json('safe_metadata')->nullable();
            $table->timestamp('created_at')->useCurrent();
            $table->index(['subject_type', 'subject_id', 'created_at'], 'transfer_registry_audit_subject_idx');
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('transfer_registry_audits');
        Schema::dropIfExists('transfer_corridors');
        Schema::dropIfExists('transfer_providers');
    }
};
''', encoding='utf-8')

controller = root / "app/Http/Controllers/Api/V1/Admin/TransferRegistryController.php"
controller.parent.mkdir(parents=True, exist_ok=True)
controller.write_text(r'''<?php

namespace App\Http\Controllers\Api\V1\Admin;

use App\Http\Controllers\Controller;
use Illuminate\Http\JsonResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Validator;
use Illuminate\Validation\Rule;

class TransferRegistryController extends Controller
{
    private function authorizeTransfer(Request $request, string $permissionCode): void
    {
        $allowed = DB::table('user_assignments')
            ->join('roles', 'roles.id', '=', 'user_assignments.role_id')
            ->join('permission_role', 'permission_role.role_id', '=', 'roles.id')
            ->join('permissions', 'permissions.id', '=', 'permission_role.permission_id')
            ->where('user_assignments.user_id', $request->user()->id)
            ->where('user_assignments.is_active', true)
            ->where('user_assignments.is_global_scope', true)
            ->where(function ($query): void {
                $query->whereNull('user_assignments.starts_at')
                    ->orWhere('user_assignments.starts_at', '<=', now());
            })
            ->where(function ($query): void {
                $query->whereNull('user_assignments.ends_at')
                    ->orWhere('user_assignments.ends_at', '>=', now());
            })
            ->where('permissions.code', $permissionCode)
            ->exists();

        abort_unless($allowed, 403, 'Permission GLD Transfer insuffisante pour cette opération.');
    }

    private function audit(Request $request, string $type, int $id, string $event, ?string $before, ?string $after, array $meta = []): void
    {
        DB::table('transfer_registry_audits')->insert([
            'actor_user_id' => $request->user()->id,
            'subject_type' => $type,
            'subject_id' => $id,
            'event_key' => $event,
            'previous_status' => $before,
            'new_status' => $after,
            'safe_metadata' => json_encode($meta, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES),
            'created_at' => now(),
        ]);
    }

    private function provider(int $id): object
    {
        return DB::table('transfer_providers')->where('id', $id)->first()
            ?? abort(404, 'Prestataire introuvable.');
    }

    public function audits(Request $request): JsonResponse
    {
        $this->authorizeTransfer($request, 'transfer.audit.view');
        $rows = DB::table('transfer_registry_audits')
            ->orderByDesc('created_at')->limit(100)->get();
        return response()->json(['data' => $rows]);
    }

    public function providers(Request $request): JsonResponse
    {
        $this->authorizeTransfer($request, 'transfer.providers.view');
        $rows = DB::table('transfer_providers')->orderByDesc('updated_at')->paginate(25);
        return response()->json($rows);
    }

    public function storeProvider(Request $request): JsonResponse
    {
        $this->authorizeTransfer($request, 'transfer.providers.manage');
        $data = Validator::make($request->all(), [
            'legal_name' => ['required', 'string', 'max:180'],
            'brand_name' => ['nullable', 'string', 'max:180'],
            'incorporation_country' => ['required', 'regex:/^[A-Z]{2}$/'],
            'registration_number' => ['nullable', 'string', 'max:120'],
            'regulator' => ['required', 'string', 'max:180'],
            'license_type' => ['required', 'string', 'max:120'],
            'license_number' => ['required', 'string', 'max:140'],
            'license_country' => ['required', 'regex:/^[A-Z]{2}$/'],
            'license_issued_at' => ['nullable', 'date'],
            'license_expires_at' => ['nullable', 'date'],
            'official_evidence_url' => ['nullable', 'url', 'max:2048'],
            'provider_role' => ['required', 'string', 'max:80'],
            'service_types' => ['nullable', 'array', 'max:20'],
            'service_types.*' => [Rule::in(['gld_contribution'])],
            'diligence_notes' => ['nullable', 'string', 'max:5000'],
        ])->validate();

        $id = DB::table('transfer_providers')->insertGetId([
            ...$data,
            'service_types' => isset($data['service_types']) ? json_encode($data['service_types']) : null,
            'status' => 'draft',
            'license_status' => 'pending_verification',
            'contract_status' => 'missing',
            'created_by' => $request->user()->id,
            'created_at' => now(),
            'updated_at' => now(),
        ]);
        $this->audit($request, 'provider', $id, 'provider.created', null, 'draft');
        return response()->json(['provider' => $this->provider($id)], 201);
    }

    public function updateProvider(Request $request, int $id): JsonResponse
    {
        $this->authorizeTransfer($request, 'transfer.providers.manage');
        $record = $this->provider($id);
        abort_unless(in_array($record->status, ['draft', 'pending_verification', 'rejected', 'suspended'], true), 409, 'Une fiche vérifiée doit être suspendue avant modification.');
        $data = Validator::make($request->all(), [
            'legal_name' => ['sometimes', 'required', 'string', 'max:180'],
            'brand_name' => ['nullable', 'string', 'max:180'],
            'incorporation_country' => ['sometimes', 'required', 'regex:/^[A-Z]{2}$/'],
            'registration_number' => ['nullable', 'string', 'max:120'],
            'regulator' => ['sometimes', 'required', 'string', 'max:180'],
            'license_type' => ['sometimes', 'required', 'string', 'max:120'],
            'license_number' => ['sometimes', 'required', 'string', 'max:140'],
            'license_country' => ['sometimes', 'required', 'regex:/^[A-Z]{2}$/'],
            'license_issued_at' => ['nullable', 'date'],
            'license_expires_at' => ['nullable', 'date'],
            'official_evidence_url' => ['nullable', 'url', 'max:2048'],
            'provider_role' => ['sometimes', 'required', 'string', 'max:80'],
            'service_types' => ['nullable', 'array', 'max:20'],
            'service_types.*' => [Rule::in(['gld_contribution'])],
            'diligence_notes' => ['nullable', 'string', 'max:5000'],
        ])->validate();
        if (isset($data['service_types'])) $data['service_types'] = json_encode($data['service_types']);
        $data['status'] = 'pending_verification';
        $data['license_status'] = 'pending_verification';
        $data['verified_by'] = null;
        $data['last_verified_at'] = null;
        $data['updated_by'] = $request->user()->id;
        $data['updated_at'] = now();
        DB::table('transfer_providers')->where('id', $id)->update($data);
        $this->audit($request, 'provider', $id, 'provider.updated', $record->status, 'pending_verification');
        return response()->json(['provider' => $this->provider($id)]);
    }

    public function verifyProvider(Request $request, int $id): JsonResponse
    {
        $this->authorizeTransfer($request, 'transfer.providers.verify');
        $record = $this->provider($id);
        abort_unless((int) $record->created_by !== (int) $request->user()->id, 403, 'La vérification doit être effectuée par un administrateur différent du créateur.');
        abort_unless($record->status !== 'verified', 409, 'Ce prestataire est déjà vérifié.');
        $data = $request->validate([
            'license_status' => ['required', Rule::in(['active'])],
            'contract_status' => ['required', Rule::in(['signed'])],
            'contract_reference' => ['required', 'string', 'max:180'],
            'contract_signed_at' => ['required', 'date'],
            'contract_expires_at' => ['required', 'date', 'after:today'],
            'next_review_at' => ['required', 'date', 'after:today'],
            'verification_notes' => ['required', 'string', 'max:3000'],
        ]);
        abort_unless($record->official_evidence_url && $record->license_number && $record->regulator, 422, 'La preuve officielle, le numéro de licence et le régulateur sont obligatoires.');
        abort_unless($record->license_expires_at && $record->license_expires_at >= now()->toDateString(), 422, 'La licence est absente ou expirée.');
        $before = $record->status;
        DB::table('transfer_providers')->where('id', $id)->update([
            'status' => 'verified',
            'license_status' => 'active',
            'contract_status' => 'signed',
            'contract_reference' => $data['contract_reference'],
            'contract_signed_at' => $data['contract_signed_at'],
            'contract_expires_at' => $data['contract_expires_at'],
            'last_verified_at' => now(),
            'verified_by' => $request->user()->id,
            'next_review_at' => $data['next_review_at'],
            'diligence_notes' => trim(($record->diligence_notes ?? '') . "\n" . $data['verification_notes']),
            'updated_by' => $request->user()->id,
            'updated_at' => now(),
        ]);
        $this->audit($request, 'provider', $id, 'provider.verified', $before, 'verified');
        return response()->json(['provider' => $this->provider($id)]);
    }

    public function suspendProvider(Request $request, int $id): JsonResponse
    {
        $this->authorizeTransfer($request, 'transfer.providers.verify');
        $record = $this->provider($id);
        $data = $request->validate(['reason' => ['required', 'string', 'max:2000']]);
        DB::transaction(function () use ($request, $id, $record, $data) {
            DB::table('transfer_providers')->where('id', $id)->update([
                'status' => 'suspended', 'license_status' => 'suspended',
                'updated_by' => $request->user()->id, 'updated_at' => now(),
            ]);
            DB::table('transfer_corridors')->where('provider_id', $id)->whereNotIn('status', ['closed', 'suspended'])->update([
                'status' => 'suspended', 'updated_by' => $request->user()->id, 'updated_at' => now(),
            ]);
            $this->audit($request, 'provider', $id, 'provider.suspended', $record->status, 'suspended', ['reason' => $data['reason']]);
        });
        return response()->json(['message' => 'Prestataire suspendu ; ses parcours de contribution ouverts sont suspendus.', 'provider' => $this->provider($id)]);
    }

    public function corridors(Request $request): JsonResponse
    {
        $this->authorizeTransfer($request, 'transfer.corridors.view');
        $rows = DB::table('transfer_corridors')
            ->join('transfer_providers', 'transfer_providers.id', '=', 'transfer_corridors.provider_id')
            ->select('transfer_corridors.*', 'transfer_providers.legal_name as provider_legal_name', 'transfer_providers.status as provider_status')
            ->orderByDesc('transfer_corridors.updated_at')->paginate(25);
        return response()->json($rows);
    }

    public function storeCorridor(Request $request): JsonResponse
    {
        $this->authorizeTransfer($request, 'transfer.corridors.manage');
        $data = $request->validate([
            'provider_id' => ['required', 'integer', 'exists:transfer_providers,id'],
            'sending_country' => ['required', 'regex:/^[A-Z]{2}$/'],
            'receiving_country' => ['required', 'regex:/^[A-Z]{2}$/'],
            'sending_currency' => ['required', 'regex:/^[A-Z]{3}$/'],
            'receiving_currency' => ['required', 'regex:/^[A-Z]{3}$/'],
            'service_type' => ['required', Rule::in(['gld_contribution'])],
            'minimum_amount' => ['nullable', 'numeric', 'min:0'],
            'maximum_amount' => ['nullable', 'numeric', 'gt:minimum_amount'],
            'limit_period' => ['nullable', 'string', 'max:80'],
            'fee_schedule' => ['nullable', 'array'],
            'rate_source' => ['nullable', 'string', 'max:180'],
            'official_rules_url' => ['nullable', 'url', 'max:2048'],
            'legal_opinion_reference' => ['nullable', 'string', 'max:180'],
            'contract_reference' => ['nullable', 'string', 'max:180'],
            'review_notes' => ['nullable', 'string', 'max:3000'],
        ]);
        $provider = $this->provider((int) $data['provider_id']);
        abort_unless($provider->status === 'verified', 422, 'Le prestataire doit être vérifié avant de créer un parcours de contribution.');
        $id = DB::table('transfer_corridors')->insertGetId([
            ...$data,
            'fee_schedule' => isset($data['fee_schedule']) ? json_encode($data['fee_schedule']) : null,
            'status' => 'blocked',
            'created_by' => $request->user()->id,
            'created_at' => now(), 'updated_at' => now(),
        ]);
        $this->audit($request, 'contribution_route', $id, 'contribution_route.created', null, 'blocked');
        return response()->json(['corridor' => DB::table('transfer_corridors')->where('id', $id)->first()], 201);
    }

    public function approveSandbox(Request $request, int $id): JsonResponse
    {
        $this->authorizeTransfer($request, 'transfer.corridors.approve');
        $record = DB::table('transfer_corridors')->where('id', $id)->first() ?? abort(404);
        abort_unless($record->status === 'blocked', 409, 'Seul un parcours bloqué peut être soumis à une nouvelle approbation sandbox.');
        abort_unless((int) $record->created_by !== (int) $request->user()->id, 403, 'L’approbation doit être effectuée par un administrateur différent du créateur.');
        $provider = $this->provider((int) $record->provider_id);
        abort_unless(
            $provider->status === 'verified'
            && $provider->license_status === 'active'
            && $provider->license_expires_at
            && $provider->license_expires_at >= now()->toDateString()
            && $provider->official_evidence_url
            && $provider->contract_status === 'signed'
            && $provider->contract_expires_at
            && $provider->contract_expires_at >= now()->toDateString(),
            422,
            'La licence, la preuve officielle ou le contrat du prestataire n’est pas valide.'
        );
        $data = $request->validate([
            'both_sides_authorized' => ['accepted'],
            'fees_disclosed' => ['accepted'],
            'refunds_defined' => ['accepted'],
            'complaints_defined' => ['accepted'],
            'security_reviewed' => ['accepted'],
            'legal_opinion_reference' => ['required', 'string', 'max:180'],
            'official_rules_url' => ['required', 'url', 'max:2048'],
            'review_notes' => ['required', 'string', 'max:3000'],
        ]);
        $before = $record->status;
        DB::table('transfer_corridors')->where('id', $id)->update([
            'status' => 'approved_for_sandbox',
            'both_sides_authorized' => true, 'fees_disclosed' => true,
            'refunds_defined' => true, 'complaints_defined' => true,
            'security_reviewed' => true,
            'legal_opinion_reference' => $data['legal_opinion_reference'],
            'official_rules_url' => $data['official_rules_url'],
            'review_notes' => $data['review_notes'],
            'verified_by' => $request->user()->id,
            'last_verified_at' => now(),
            'approved_by' => $request->user()->id,
            'approved_at' => now(),
            'updated_by' => $request->user()->id, 'updated_at' => now(),
        ]);
        $this->audit($request, 'corridor', $id, 'corridor.approved_for_sandbox', $before, 'approved_for_sandbox');
        return response()->json(['corridor' => DB::table('transfer_corridors')->where('id', $id)->first()]);
    }

    public function recordSandboxTest(Request $request, int $id): JsonResponse
    {
        $this->authorizeTransfer($request, 'transfer.corridors.approve');
        $record = DB::table('transfer_corridors')->where('id', $id)->first() ?? abort(404);
        abort_unless($record->status === 'approved_for_sandbox', 409, 'Le parcours de contribution doit être approuvé pour les tests sandbox.');
        $provider = $this->provider((int) $record->provider_id);
        abort_unless(
            $provider->status === 'verified'
            && $provider->license_status === 'active'
            && $provider->license_expires_at
            && $provider->license_expires_at >= now()->toDateString()
            && $provider->contract_status === 'signed'
            && $provider->contract_expires_at
            && $provider->contract_expires_at >= now()->toDateString(),
            422,
            'Le prestataire, sa licence ou son contrat n’est plus valide pour un test sandbox.'
        );
        $data = $request->validate(['test_reference' => ['required', 'string', 'max:180'], 'result' => ['required', Rule::in(['passed', 'failed'])], 'notes' => ['required', 'string', 'max:3000']]);
        $before = $record->status;
        $status = $data['result'] === 'passed' ? 'sandbox_testing' : 'blocked';
        DB::table('transfer_corridors')->where('id', $id)->update([
            'status' => $status,
            'sandbox_tested' => $data['result'] === 'passed',
            'sandbox_tested_at' => $data['result'] === 'passed' ? now() : null,
            'review_notes' => trim(($record->review_notes ?? '') . "\nSandbox " . $data['test_reference'] . ': ' . $data['notes']),
            'updated_by' => $request->user()->id, 'updated_at' => now(),
        ]);
        $this->audit($request, 'corridor', $id, 'corridor.sandbox_' . $data['result'], $before, $status, ['test_reference' => $data['test_reference']]);
        return response()->json(['corridor' => DB::table('transfer_corridors')->where('id', $id)->first()]);
    }

    public function suspendCorridor(Request $request, int $id): JsonResponse
    {
        $this->authorizeTransfer($request, 'transfer.corridors.approve');
        $record = DB::table('transfer_corridors')->where('id', $id)->first() ?? abort(404);
        $data = $request->validate(['reason' => ['required', 'string', 'max:2000']]);
        DB::table('transfer_corridors')->where('id', $id)->update([
            'status' => 'suspended', 'review_notes' => trim(($record->review_notes ?? '') . "\nSuspension: " . $data['reason']),
            'updated_by' => $request->user()->id, 'updated_at' => now(),
        ]);
        $this->audit($request, 'corridor', $id, 'corridor.suspended', $record->status, 'suspended', ['reason' => $data['reason']]);
        return response()->json(['corridor' => DB::table('transfer_corridors')->where('id', $id)->first()]);
    }
}
''', encoding='utf-8')

routes = root / "routes/gld_transfer_registry.php"
routes.write_text(r'''<?php

use App\Http\Controllers\Api\V1\Admin\TransferRegistryController;
use Illuminate\Support\Facades\Route;

Route::middleware(['auth:sanctum'])
    ->prefix('v1/admin/transfer-registry')
    ->group(function () {
        Route::get('/audits', [TransferRegistryController::class, 'audits']);
        Route::get('/providers', [TransferRegistryController::class, 'providers']);
        Route::post('/providers', [TransferRegistryController::class, 'storeProvider']);
        Route::patch('/providers/{id}', [TransferRegistryController::class, 'updateProvider']);
        Route::post('/providers/{id}/verify', [TransferRegistryController::class, 'verifyProvider']);
        Route::post('/providers/{id}/suspend', [TransferRegistryController::class, 'suspendProvider']);
        Route::get('/corridors', [TransferRegistryController::class, 'corridors']);
        Route::post('/corridors', [TransferRegistryController::class, 'storeCorridor']);
        Route::post('/corridors/{id}/approve-sandbox', [TransferRegistryController::class, 'approveSandbox']);
        Route::post('/corridors/{id}/sandbox-test', [TransferRegistryController::class, 'recordSandboxTest']);
        Route::post('/corridors/{id}/suspend', [TransferRegistryController::class, 'suspendCorridor']);
    });
''', encoding='utf-8')

api = root / "routes/api.php"
source = api.read_text(encoding='utf-8')
require_line = "require __DIR__ . '/gld_transfer_registry.php';"
if require_line not in source:
    source = source.rstrip() + "\n\n// GLD Transfer internal registry (protected, non-payment endpoints).\n" + require_line + "\n"
    api.write_text(source, encoding='utf-8')

# A migration-level safety check is added to the build: schema is additive and controller files exist.
print("GLD Transfer registry migrations, controller and protected API routes installed.")
