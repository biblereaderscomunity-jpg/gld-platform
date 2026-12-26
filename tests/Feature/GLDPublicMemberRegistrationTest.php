<?php

namespace Tests\Feature;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

class GLDPublicMemberRegistrationTest extends TestCase
{
    use RefreshDatabase;

    public function test_public_visitor_can_register_and_receive_a_member_session_without_admin_permissions(): void
    {
        $response = $this->postJson('/api/v1/auth/register', [
            'name' => 'Public GLD Member',
            'email' => 'member@example.test',
            'password' => 'A-Strong-Member-Password-2026',
            'password_confirmation' => 'A-Strong-Member-Password-2026',
            'phone' => '+265 999 000 000',
            'country_of_service' => 'Malawi',
            'preferred_language' => 'fr',
            'privacy_consent' => '1',
        ]);

        $response->assertCreated()
            ->assertJsonPath('token_type', 'Bearer')
            ->assertJsonPath('user.email', 'member@example.test');

        $user = User::query()->where('email', 'member@example.test')->firstOrFail();

        $this->assertTrue($user->is_active);
        $this->assertDatabaseHas('user_profiles', [
            'user_id' => $user->id,
            'display_name' => 'Public GLD Member',
            'country_of_service' => 'Malawi',
        ]);
        $this->assertDatabaseMissing('user_assignments', ['user_id' => $user->id]);

        $this->withToken($response->json('token'))
            ->getJson('/api/v1/auth/me')
            ->assertOk()
            ->assertJsonPath('user.id', $user->id)
            ->assertJsonCount(0, 'user.assignments');
    }

    public function test_public_registration_rejects_duplicate_email_even_with_different_case(): void
    {
        User::query()->create([
            'name' => 'Existing Member',
            'email' => 'existing@example.test',
            'password' => 'Existing-Member-Password-2026',
            'is_active' => true,
        ]);

        $this->postJson('/api/v1/auth/register', [
            'name' => 'Duplicate Member',
            'email' => 'EXISTING@example.test',
            'password' => 'A-Strong-Member-Password-2026',
            'password_confirmation' => 'A-Strong-Member-Password-2026',
            'privacy_consent' => '1',
        ])->assertUnprocessable()
            ->assertJsonValidationErrors('email');

        $this->assertDatabaseCount('users', 1);
    }

    public function test_public_registration_requires_password_confirmation_and_privacy_consent(): void
    {
        $this->postJson('/api/v1/auth/register', [
            'name' => 'Incomplete Member',
            'email' => 'incomplete@example.test',
            'password' => 'A-Strong-Member-Password-2026',
            'password_confirmation' => 'Different-Password-2026',
        ])->assertUnprocessable()
            ->assertJsonValidationErrors(['password', 'privacy_consent']);

        $this->assertDatabaseMissing('users', ['email' => 'incomplete@example.test']);
    }
}
