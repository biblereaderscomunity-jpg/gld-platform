<?php

namespace Tests\Feature;

use App\Models\ContactRequest;
use App\Models\Country;
use App\Models\Permission;
use App\Models\Role;
use App\Models\SystemAuditEvent;
use App\Models\User;
use App\Models\UserAssignment;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Str;
use Laravel\Sanctum\Sanctum;
use Tests\TestCase;

class GLDContactManagementTest extends TestCase
{
    use RefreshDatabase;

    private function userWithPermissions(array $codes, ?Country $country = null, bool $global = false): User
    {
        $role = Role::create([
            'name' => 'GLD Contact Test ' . Str::random(6),
            'slug' => 'gld-contact-test-' . Str::lower(Str::random(10)),
        ]);

        foreach ($codes as $code) {
            $permission = Permission::create(['name' => $code, 'code' => $code]);
            $role->permissions()->attach($permission->id);
        }

        $user = User::factory()->create(['is_active' => true]);
        UserAssignment::create([
            'user_id' => $user->id,
            'role_id' => $role->id,
            'country_id' => $country?->id,
            'is_global_scope' => $global,
            'is_active' => true,
        ]);

        Sanctum::actingAs($user);
        return $user;
    }

    private function country(string $name, string $iso): Country
    {
        return Country::create(['name' => $name, 'iso_code' => $iso, 'status' => 'active']);
    }

    private function requestRecord(?Country $country, string $name, string $subject): ContactRequest
    {
        return ContactRequest::create([
            'country_id' => $country?->id,
            'country_name' => $country?->name,
            'request_type' => 'volunteer',
            'subject' => $subject,
            'message' => 'I would like to participate in the GLD mission.',
            'full_name' => $name,
            'email' => Str::lower(Str::slug($name, '.')) . '@example.test',
            'status' => 'new',
            'priority' => 'normal',
            'privacy_consent' => true,
        ]);
    }

    public function test_contact_search_returns_only_matching_requests(): void
    {
        $this->userWithPermissions(['contacts.manage'], global: true);
        $this->requestRecord(null, 'Alice Mission', 'Volunteer in Lilongwe');
        $this->requestRecord(null, 'Bruno Resource', 'Request for a resource');

        $this->getJson('/api/v1/admin/contact-requests?search=Alice')
            ->assertOk()
            ->assertJsonPath('total', 1)
            ->assertJsonPath('data.0.full_name', 'Alice Mission');
    }

    public function test_national_contact_manager_cannot_read_another_country_request(): void
    {
        $countryA = $this->country('Contact Country A', 'CA');
        $countryB = $this->country('Contact Country B', 'CB');
        $this->userWithPermissions(['contacts.manage'], $countryA);

        $request = $this->requestRecord($countryB, 'Country B Visitor', 'Private country B request');

        $this->getJson('/api/v1/admin/contact-requests/' . $request->id)
            ->assertForbidden();
    }

    public function test_request_cannot_be_assigned_to_a_manager_outside_its_country(): void
    {
        $countryA = $this->country('Assignment Country A', 'AA');
        $countryB = $this->country('Assignment Country B', 'AB');

        $this->userWithPermissions(['contacts.manage'], global: true);
        $assigneeRole = Role::create([
            'name' => 'Country A Contact Assignee',
            'slug' => 'country-a-contact-assignee',
        ]);
        $assignee = User::factory()->create(['is_active' => true]);
        UserAssignment::create([
            'user_id' => $assignee->id,
            'role_id' => $assigneeRole->id,
            'country_id' => $countryA->id,
            'is_global_scope' => false,
            'is_active' => true,
        ]);

        $request = $this->requestRecord($countryB, 'Country B Visitor', 'Country B assignment request');

        $this->patchJson('/api/v1/admin/contact-requests/' . $request->id, [
            'assigned_to' => $assignee->id,
        ])->assertStatus(422)
          ->assertJsonValidationErrors(['assigned_to']);

        $this->assertDatabaseHas('contact_requests', [
            'id' => $request->id,
            'assigned_to' => null,
        ]);
    }

    public function test_closing_a_contact_request_preserves_the_record_and_writes_audit_history(): void
    {
        $manager = $this->userWithPermissions(['contacts.manage'], global: true);
        $request = $this->requestRecord(null, 'Closing Test Visitor', 'Keep this conversation');

        $this->patchJson('/api/v1/admin/contact-requests/' . $request->id, [
            'status' => 'closed',
            'internal_notes' => 'Conversation completed and retained for audit.',
        ])->assertOk()
          ->assertJsonPath('status', 'closed');

        $this->assertDatabaseHas('contact_requests', [
            'id' => $request->id,
            'status' => 'closed',
            'handled_by' => $manager->id,
        ]);
        $this->assertNotNull($request->fresh()->closed_at);
        $this->assertDatabaseHas('system_audit_events', [
            'actor_user_id' => $manager->id,
            'event_key' => 'contact_request.updated',
            'subject_type' => ContactRequest::class,
            'subject_id' => (string) $request->id,
        ]);
    }
}
