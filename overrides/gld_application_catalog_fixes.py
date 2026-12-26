from pathlib import Path
import re
import sys

root = Path(sys.argv[1])

# The catalogue uses both same-origin routes (/info, /formation, /dashboard)
# and external HTTP(S) links. Laravel's "url" rule rejects the internal routes.
controller = root / "app/Http/Controllers/Api/V1/Admin/DigitalApplicationController.php"
if not controller.is_file():
    raise SystemExit("GLD applications: administrative controller is missing.")

source = controller.read_text(encoding="utf-8")
old_rule = "'launch_url' => ['nullable', 'url', 'max:2048'],"
new_rule = """'launch_url' => ['nullable', 'string', 'max:2048', function ($attribute, $value, $fail) {
                $this->validateLaunchUrl($attribute, $value, $fail);
            }],"""
if source.count(old_rule) != 2:
    if source.count(new_rule) != 2:
        raise SystemExit("GLD applications: expected the two launch URL validation rules.")
else:
    source = source.replace(old_rule, new_rule)
    helper = r'''
    private function validateLaunchUrl($attribute, $value, $fail): void
    {
        if ($value === null || $value === '') {
            return;
        }

        // Accept safe same-origin application paths, but not protocol-relative URLs.
        if (is_string($value)
            && str_starts_with($value, '/')
            && ! str_starts_with($value, '//')
            && ! str_contains($value, '\\')
            && ! preg_match('/[\r\n]/', $value)) {
            return;
        }

        $scheme = parse_url((string) $value, PHP_URL_SCHEME);
        if (! filter_var($value, FILTER_VALIDATE_URL)
            || ! in_array(strtolower((string) $scheme), ['http', 'https'], true)) {
            $fail('Le lien doit être un chemin interne commençant par / ou une URL HTTP(S) valide.');
        }
    }
'''
    source = source.rstrip()
    if not source.endswith("}"):
        raise SystemExit("GLD applications: controller class closing brace not found.")
    source = source[:-1].rstrip() + "\n" + helper + "}\n"
    controller.write_text(source, encoding="utf-8")

# The public portal should be able to explain that staff tools exist without
# exposing account-only entries or any private application data.
public_controller = root / "app/Http/Controllers/Api/V1/Public/DigitalApplicationController.php"
if not public_controller.is_file():
    raise SystemExit("GLD applications: public controller is missing.")
source = public_controller.read_text(encoding="utf-8")
public_filter = "->where('access_type', 'public')"
staff_filter = "->whereIn('access_type', ['public', 'staff'])"
# Both public catalogue and public detail endpoints must exclude staff-only tools.
# Repair the earlier widening regression if it is present in the source archive.
if source.count(public_filter) == 2 and staff_filter not in source:
    pass
elif source.count(public_filter) == 1 and source.count(staff_filter) == 1:
    source = source.replace(staff_filter, public_filter, 1)
else:
    raise SystemExit("GLD applications: expected two public-only access filters; refusing an unsafe patch.")
access_field = "'access_type' => $app->access_type,"
if access_field not in source:
    anchor = "'launch_mode' => $app->launch_mode,"
    if source.count(anchor) < 1:
        raise SystemExit("GLD applications: public catalogue response anchor not found.")
    source = source.replace(anchor, anchor + "\n                    " + access_field, 1)
public_controller.write_text(source, encoding="utf-8")

# Relative paths are valid internal links; a browser type=url field rejects them
# before the request reaches the validated API.
view = root / "resources/views/dashboard.blade.php"
if not view.is_file():
    raise SystemExit("GLD applications: dashboard view is missing.")
source = view.read_text(encoding="utf-8")
old_field = re.compile(r'name=\\?"launch_url\\?"\s+type=\\?"url\\?"\s+maxlength=\\?"2048\\?"')
new_field = re.compile(r'name=\\?"launch_url\\?"\s+type=\\?"text\\?"\s+inputmode=\\?"url\\?"')
source, changed = old_field.subn('name="launch_url" type="text" inputmode="url" placeholder="/info ou https://exemple.org" maxlength="2048"', source, count=1)
if changed:
    view.write_text(source, encoding="utf-8")
elif not new_field.search(source):
    raise SystemExit("GLD applications: expected exactly one catalogue launch URL field.")

print("GLD application catalogue: internal routes and public/staff visibility corrected.")
