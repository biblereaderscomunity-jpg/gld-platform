<?php

namespace Tests\Feature;

use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Carbon;
use Illuminate\Support\Facades\Hash;
use Tests\TestCase;

class GLDAuthTokenLifecycleTest extends TestCase
{
    use RefreshDatabase;

    protected function tearDown(): void
    {
        Carbon::setTestNow();
        parent::tearDown();
    }

    public function test_active_user_can_log_in_and_use_the_returned_bearer_token(): void
    {
        $user = $this->makeUser();

        $response = $this->postJson('/api/v1/auth/login', [
            'email' => strtoupper($user->email),
            'password' => 'Correct-Horse-42!',
            'device_name' => 'GLD test browser',
        ]);

        $response->assertOk()
            ->assertJsonPath('token_type', 'Bearer')
            ->assertJsonPath('user.id', $user->id)
            ->assertJsonPath('user.email', $user->email);

        $token = $response->json('token');
        $this->assertIsString($token);
        $this->assertNotSame('', $token);

        $this->withToken($token)
            ->getJson('/api/v1/auth/me')
            ->assertOk()
            ->assertJsonPath('user.id', $user->id);
    }

    public function test_invalid_credentials_do_not_create_an_access_token(): void
    {
        $user = $this->makeUser();

        $this->postJson('/api/v1/auth/login', [
            'email' => $user->email,
            'password' => 'Wrong-password-42!',
        ])->assertUnprocessable()
            ->assertJsonValidationErrors('email');

        $this->assertDatabaseCount('personal_access_tokens', 0);
    }

    public function test_disabled_user_cannot_log_in(): void
    {
        $user = $this->makeUser(['is_active' => false]);

        $this->postJson('/api/v1/auth/login', [
            'email' => $user->email,
            'password' => 'Correct-Horse-42!',
        ])->assertForbidden()
            ->assertJsonPath('message', 'Ce compte est désactivé. Contactez l’administration.');

        $this->assertDatabaseCount('personal_access_tokens', 0);
    }

    public function test_expired_bearer_token_is_rejected(): void
    {
        config(['sanctum.expiration' => 1]);
        Carbon::setTestNow(Carbon::parse('2026-12-18 10:00:00'));

        $user = $this->makeUser();
        $response = $this->postJson('/api/v1/auth/login', [
            'email' => $user->email,
            'password' => 'Correct-Horse-42!',
        ])->assertOk();

        $token = $response->json('token');
        Carbon::setTestNow(Carbon::parse('2026-12-18 10:02:00'));

        $this->withToken($token)
            ->getJson('/api/v1/auth/me')
            ->assertUnauthorized();
    }

    public function test_logout_revokes_only_the_current_access_token(): void
    {
        $user = $this->makeUser();
        $firstToken = $user->createToken('GLD browser A')->plainTextToken;
        $secondToken = $user->createToken('GLD browser B')->plainTextToken;

        $this->withToken($firstToken)
            ->postJson('/api/v1/auth/logout')
            ->assertOk()
            ->assertJsonPath('message', 'Déconnexion effectuée.');

        $this->assertDatabaseCount('personal_access_tokens', 1);

        $this->withToken($secondToken)
            ->getJson('/api/v1/auth/me')
            ->assertOk();
    }

    private function makeUser(array $overrides = []): User
    {
        return User::create(array_merge([
            'name' => 'GLD Auth Test',
            'email' => 'gld-auth-test@example.test',
            'password' => Hash::make('Correct-Horse-42!'),
            'is_active' => true,
        ], $overrides));
    }
}
