<?php

namespace Database\Seeders;

use Illuminate\Database\Seeder;

class DatabaseSeeder extends Seeder
{
    public function run(): void
    {
        $this->call([
            DepartmentSeeder::class,
            CorePermissionSeeder::class,
            Step18To23PermissionSeeder::class,
            GldInternationalAdminSeeder::class,
            GldDigitalApplicationCatalogSeeder::class,
        ]);
    }
}
