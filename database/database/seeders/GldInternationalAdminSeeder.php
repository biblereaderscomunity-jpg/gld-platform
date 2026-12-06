
<?php

namespace Database\Seeders;

use App\Models\Permission;
use App\Models\Role;
use App\Models\User;
use App\Models\UserAssignment;
use Illuminate\Database\Seeder;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Hash;
use RuntimeException;

class GldInternationalAdminSeeder extends Seeder
{
    public function run(): void
    {
        $email = strtolower(trim((string) env('GLD_ADMIN_EMAIL', 'Biblereaders@school.org')));

        if ($email === '' || filter_var($email, FILTER_VALIDATE_EMAIL) === false) {
            throw new RuntimeException('GLD_ADMIN_EMAIL must be a valid email address.');
        }

        DB::transaction(function () use ($email): void {
            app(CorePermissionSeeder::class)->run();
            app(Step18To23PermissionSeeder::class)->run();

            $role = Role::query()->firstOrCreate(
                ['slug' => 'international-administrator'],
                [
                    'name' => 'Administrateur international GLD',
                    'description' => 'Accès global à l’administration internationale GLD.',
                ]
            );

            // Grant the current permission set only when bootstrapping this role for the first time.
            // Existing grants are deliberately preserved on subsequent seeder runs.
            if ($role->wasRecentlyCreated) {
                $role->permissions()->sync(Permission::query()->pluck('id')->all());
            }

            $user = User::query()->whereRaw('LOWER(email) = ?', [$email])->first();
            $newUser = false;

            if (! $user) {
                $password = (string) env('GLD_ADMIN_PASSWORD', '');
                if (strlen($password) < 16) {
                    throw new RuntimeException('For the initial GLD administrator only, GLD_ADMIN_PASSWORD must contain at least 16 characters.');
                }

                $user = new User();
                $user->name = 'GLD International Administrator';
                $user->email = $email;
                $user->password = Hash::make($password);
                $user->is_active = true;
                $user->save();
                $newUser = true;
            } elseif (! $user->is_active) {
                throw new RuntimeException('The existing GLD administrator account is inactive; manual review is required. The seeder will not reactivate it.');
            }

            $assignment = UserAssignment::query()->firstOrNew([
                'user_id' => $user->id,
                'role_id' => $role->id,
            ]);

            if ($assignment->exists) {
                if (! $assignment->is_active || ! $assignment->is_global_scope
                    || $assignment->country_id !== null
                    || $assignment->organizational_unit_id !== null
                    || $assignment->department_id !== null) {
                    throw new RuntimeException('The existing international administrator assignment requires manual review; the seeder will not reactivate or broaden it.');
                }
            } else {
                if (! $newUser) {
                    throw new RuntimeException('The existing user has no international administrator assignment; manual review is required. The seeder will not grant global access automatically.');
                }
                $assignment->fill([
                    'country_id' => null,
                    'organizational_unit_id' => null,
                    'department_id' => null,
                    'is_global_scope' => true,
                    'starts_at' => null,
                    'ends_at' => null,
                    'is_active' => true,
                ]);
                $assignment->save();
            }
        });
    }
}
