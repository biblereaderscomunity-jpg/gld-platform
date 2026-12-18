<?php

namespace Tests\Feature;

use App\Models\Country;
use App\Models\Mission;
use App\Models\Permission;
use App\Models\Project;
use App\Models\Role;
use App\Models\SystemAuditEvent;
use App\Models\User;
use App\Models\UserAssignment;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Laravel\Sanctum\Sanctum;
use Tests\TestCase;

class GLDLifecycleRestoreTest extends TestCase
{
    use RefreshDatabase;

    private function globalManager(array $codes): User
    {
        $role = Role::create([
            'name' => 'GLD Lifecycle Test Administrator',
            'slug' => 'gld-lifecycle-test-administrator',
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

    public function test_archived_mission_is_listed_and_restored_to_its_previous_status(): void
    {
        $this->globalManager(['missions.manage']);

        $country = Country::create([
            'name' => 'Lifecycle Test Country',
            'iso_code' => 'LT',
            'status' => 'active',
        ]);

        $mission = Mission::create([
            'reference' => 'GLD-MISSION-LIFECYCLE-001',
            'title' => 'Mission lifecycle test',
            'mission_type' => 'training',
            'status' => 'in_progress',
            'country_id' => $country->id,
        ]);

        $this->postJson('/api/v1/admin/missions/' . $mission->id . '/archive')
            ->assertOk();

        $this->getJson('/api/v1/admin/missions/archived')
            ->assertOk()
            ->assertJsonFragment(['reference' => $mission->reference]);

        $this->postJson('/api/v1/admin/missions/' . $mission->id . '/restore')
            ->assertOk()
            ->assertJsonPath('mission.status', 'in_progress');

        $this->assertDatabaseHas('missions', [
            'id' => $mission->id,
            'status' => 'in_progress',
            'deleted_at' => null,
        ]);

        $this->assertDatabaseHas('system_audit_events', [
            'event_key' => 'mission.restored',
            'subject_type' => Mission::class,
            'subject_id' => (string) $mission->id,
        ]);

        $archive = SystemAuditEvent::where('event_key', 'mission.archived')
            ->where('subject_id', (string) $mission->id)
            ->latest('id')
            ->first();

        $this->assertSame('in_progress', data_get($archive?->safe_metadata, 'previous_status'));
    }

    public function test_archived_project_is_restored_as_private_and_never_republished_automatically(): void
    {
        $this->globalManager(['projects.manage']);

        $country = Country::create([
            'name' => 'Project Lifecycle Test Country',
            'iso_code' => 'PT',
            'status' => 'active',
        ]);

        $project = Project::create([
            'reference' => 'GLD-PROJECT-LIFECYCLE-001',
            'title' => 'Project lifecycle test',
            'project_type' => 'digital',
            'status' => 'approved',
            'country_id' => $country->id,
            'is_public' => true,
        ]);

        $this->postJson('/api/v1/admin/projects/' . $project->id . '/archive')
            ->assertOk();

        $this->getJson('/api/v1/admin/projects/archived')
            ->assertOk()
            ->assertJsonFragment(['reference' => $project->reference]);

        $this->postJson('/api/v1/admin/projects/' . $project->id . '/restore')
            ->assertOk()
            ->assertJsonPath('project.status', 'approved')
            ->assertJsonPath('project.is_public', false);

        $this->assertDatabaseHas('projects', [
            'id' => $project->id,
            'status' => 'approved',
            'is_public' => false,
            'deleted_at' => null,
        ]);

        $this->assertDatabaseHas('system_audit_events', [
            'event_key' => 'project.restored',
            'subject_type' => Project::class,
            'subject_id' => (string) $project->id,
        ]);
    }
}
