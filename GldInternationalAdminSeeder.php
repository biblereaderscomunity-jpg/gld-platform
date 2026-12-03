<?php

namespace Database\\Seeders;

use App\\Models\\Permission;
use App\\Models\\Role;
use App\\Models\\User;
use App\\Models\\UserAssignment;
use Illuminate\\Database\\Seeder;
use Illuminate\\Support\\Facades\\DB;
use Illuminate\\Support\\Facades\\Hash;
use RuntimeException;

class GldInternationalAdminSeeder extends Seeder
{
    public function run(): void
    {
        $email = strtolower(trim((string) env('GLD_ADMIN_EMAIL', 'Biblereaders@school.org')));
        $password = (string) env('GLD_ADMIN_PASSWORD', '');

        if ($email === '' || $password === '') {
            throw new RuntimeException(
                'GLD admin bootstrap incomplete: set GLD_ADMIN_EMAIL and GLD_ADMIN_PASSWORD in Railway Variables before seeding.'
            );
        }

        if (strlen($password) < 16) {
            throw new RuntimeException('GLD_ADMIN_PASSWORD must contain at least 16 characters.');
        }

        DB::transaction(function () use ($email, $password): void {
            app(CorePermissionSeeder::class)->run();
            app(Step18To23PermissionSeeder::class)->run();

            $role = Role::query()->updateOrCreate(
                ['slug' => 'international-administrator'],
                [
                    'name' => 'Administrateur international GLD',
                    'description' => 'Accès global à l’administration internationale GLD.',
                ]
            );

            $role->permissions()->sync(Permission::query()->pluck('id')->all());

            $user = User::query()
                ->whereRaw('LOWER(email) = ?', [$email])
                ->first();

            if (! $user) {
                $user = new User();
            }

            $user->name = 'GLD International Administrator';
            $user->email = $email;
            $user->password = Hash::make($password);
            $user->is_active = true;
            $user->save();

            UserAssignment::query()->updateOrCreate(
                [
                    'user_id' => $user->id,
                    'role_id' => $role->id,
                ],
                [
                    'country_id' => null,
                    'organizational_unit_id' => null,
                    'department_id' => null,
                    'is_global_scope' => true,
                    'starts_at' => null,
                    'ends_at' => null,
                    'is_active' => true,
                ]
            );
        });
    }
}
