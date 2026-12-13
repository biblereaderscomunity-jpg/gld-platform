from pathlib import Path
import json
import sys

try:
    import pycountry
except ImportError as exc:
    raise SystemExit("pycountry is required to generate the GLD ISO country catalogue") from exc

root = Path(sys.argv[1])
target = root / "database/seeders/CountryCatalogSeeder.php"
countries = sorted(pycountry.countries, key=lambda country: country.name)

rows = [
    {
        "name": country.name,
        "iso_code": country.alpha_2,
        "primary_currency": None,
        "status": "active",
    }
    for country in countries
]
payload = json.dumps(rows, ensure_ascii=False, separators=(",", ":"))

source = """<?php

namespace Database\\Seeders;

use Illuminate\\Database\\Seeder;
use Illuminate\\Support\\Facades\\DB;

/** Adds missing ISO 3166-1 countries without overwriting archived or existing records. */
class CountryCatalogSeeder extends Seeder
{
    public function run(): void
    {
        $countries = json_decode(<<<'GLD_COUNTRIES'
""" + payload + """
GLD_COUNTRIES
        , true, 512, JSON_THROW_ON_ERROR);

        // Check all rows, including soft-deleted ones, so archived countries stay archived.
        $existing = DB::table('countries')
            ->whereIn('iso_code', array_column($countries, 'iso_code'))
            ->pluck('iso_code')
            ->all();
        $existing = array_fill_keys($existing, true);
        $missing = array_values(array_filter(
            $countries,
            static fn (array $country): bool => ! isset($existing[$country['iso_code']])
        ));

        foreach (array_chunk($missing, 100) as $chunk) {
            DB::table('countries')->insertOrIgnore(array_map(
                static fn (array $country): array => $country + [
                    'created_at' => now(),
                    'updated_at' => now(),
                ],
                $chunk
            ));
        }
    }
}
"""
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(source, encoding="utf-8")
if len(countries) != 249:
    raise SystemExit(f"Expected 249 ISO countries, got {len(countries)}")
print(f"Generated idempotent GLD country seeder with {len(countries)} ISO entries.")
