<?php

namespace Tests\Feature;

use App\Models\FinancialFund;
use App\Models\FinancialReceipt;
use App\Models\FinancialTransaction;
use App\Models\Permission;
use App\Models\Role;
use App\Models\User;
use App\Models\UserAssignment;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Http\UploadedFile;
use Illuminate\Support\Facades\Storage;
use Illuminate\Support\Str;
use Laravel\Sanctum\Sanctum;
use Tests\TestCase;

class GLDFinancialSafeguardsTest extends TestCase
{
    use RefreshDatabase;

    private function financeUser(array $codes): User
    {
        $role = Role::create([
            'name' => 'GLD Finance Test ' . Str::random(6),
            'slug' => 'gld-finance-test-' . Str::lower(Str::random(10)),
        ]);

        foreach ($codes as $code) {
            $permission = Permission::create([
                'name' => $code,
                'code' => $code,
            ]);
            $role->permissions()->attach($permission->id);
        }

        $user = User::factory()->create(['is_active' => true]);

        UserAssignment::create([
            'user_id' => $user->id,
            'role_id' => $role->id,
            'country_id' => null,
            'is_global_scope' => true,
            'is_active' => true,
        ]);

        Sanctum::actingAs($user);

        return $user;
    }

    private function submittedContribution(User $creator): FinancialTransaction
    {
        $fund = FinancialFund::create([
            'code' => 'GLD-FIN-TEST-' . Str::upper(Str::random(8)),
            'name' => 'Test mission activities fund',
            'fund_type' => 'general',
            'budget_category' => 'mission_activities',
            'default_currency' => 'USD',
            'is_active' => true,
        ]);

        return FinancialTransaction::create([
            'reference' => 'GLD-CONTRIBUTION-TEST-' . Str::upper(Str::random(8)),
            'fund_id' => $fund->id,
            'transaction_type' => 'contribution',
            'status' => 'submitted',
            'amount' => 125.00,
            'currency' => 'USD',
            'transaction_date' => today(),
            'description' => 'Test contribution awaiting independent reconciliation.',
            'recorded_by' => $creator->id,
        ]);
    }

    private function uploadPrivateReceipt(FinancialTransaction $transaction): FinancialReceipt
    {
        Storage::fake('financial_private');
        config(['filesystems.financial_receipts_disk' => 'financial_private']);

        $response = $this->postJson(
            '/api/v1/admin/finance/transactions/' . $transaction->id . '/receipts',
            ['file' => UploadedFile::fake()->create('contribution-proof.pdf', 24, 'application/pdf')]
        );

        $response->assertCreated();

        $receipt = FinancialReceipt::where('transaction_id', $transaction->id)->firstOrFail();
        $this->assertTrue(Storage::disk('financial_private')->exists($receipt->file_path));

        return $receipt;
    }

    public function test_contribution_cannot_be_approved_without_a_private_receipt(): void
    {
        $creator = $this->financeUser(['finance.manage']);
        $transaction = $this->submittedContribution($creator);

        $this->financeUser(['finance.approve']);

        $this->postJson('/api/v1/admin/finance/transactions/' . $transaction->id . '/approve', [
            'decision' => 'approved',
            'notes' => 'Reconciliation checked against the ledger.',
        ])->assertStatus(422)
          ->assertJsonFragment(['message' => 'Ajoutez et vérifiez au moins un justificatif privé avant d’approuver cette contribution.']);

        $this->assertDatabaseHas('financial_transactions', [
            'id' => $transaction->id,
            'status' => 'submitted',
            'approved_by' => null,
        ]);
    }

    public function test_contribution_cannot_be_approved_without_an_independent_reconciliation_note(): void
    {
        $creator = $this->financeUser(['finance.manage']);
        $transaction = $this->submittedContribution($creator);
        $this->uploadPrivateReceipt($transaction);

        $this->financeUser(['finance.approve']);

        $this->postJson('/api/v1/admin/finance/transactions/' . $transaction->id . '/approve', [
            'decision' => 'approved',
            'notes' => 'OK',
        ])->assertStatus(422)
          ->assertJsonFragment(['message' => 'Une note de rapprochement indépendante (10 caractères minimum) est obligatoire.']);

        $this->assertDatabaseHas('financial_transactions', [
            'id' => $transaction->id,
            'status' => 'submitted',
            'approved_by' => null,
        ]);
    }

    public function test_contribution_is_approved_only_after_receipt_and_reconciliation_note_are_present(): void
    {
        $creator = $this->financeUser(['finance.manage']);
        $transaction = $this->submittedContribution($creator);
        $receipt = $this->uploadPrivateReceipt($transaction);

        $reviewer = $this->financeUser(['finance.approve']);

        $this->postJson('/api/v1/admin/finance/transactions/' . $transaction->id . '/approve', [
            'decision' => 'approved',
            'notes' => 'Bank statement reconciled independently.',
        ])->assertOk()
          ->assertJsonPath('transaction.status', 'approved')
          ->assertJsonPath('transaction.approved_by', $reviewer->id);

        $this->assertDatabaseHas('financial_transactions', [
            'id' => $transaction->id,
            'status' => 'approved',
            'approved_by' => $reviewer->id,
        ]);
        $this->assertDatabaseHas('financial_approvals', [
            'transaction_id' => $transaction->id,
            'reviewer_user_id' => $reviewer->id,
            'decision' => 'approved',
        ]);
        $this->assertDatabaseHas('financial_receipts', [
            'id' => $receipt->id,
            'transaction_id' => $transaction->id,
        ]);
    }

    public function test_transaction_creator_cannot_approve_their_own_contribution(): void
    {
        $creator = $this->financeUser(['finance.manage', 'finance.approve']);
        $transaction = $this->submittedContribution($creator);
        $this->uploadPrivateReceipt($transaction);

        $this->postJson('/api/v1/admin/finance/transactions/' . $transaction->id . '/approve', [
            'decision' => 'approved',
            'notes' => 'Independent bank reconciliation complete.',
        ])->assertForbidden();

        $this->assertDatabaseHas('financial_transactions', [
            'id' => $transaction->id,
            'status' => 'submitted',
            'approved_by' => null,
        ]);
    }
}
