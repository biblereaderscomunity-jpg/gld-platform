from pathlib import Path
import re

root = Path('/src/app')
routes = root / 'routes/web.php'
source = routes.read_text(encoding='utf-8')

# Public catalog: never publish an unreviewed third-party destination.
old = """->get(['slug', 'name', 'description', 'category', 'access_type', 'launch_mode', 'launch_url', 'is_featured']);
    return response()->json(['data' => $applications]);"""
new = """->get(['slug', 'name', 'description', 'category', 'access_type', 'launch_mode', 'launch_url', 'is_featured']);

    // Public launch links are same-origin paths only. External destinations
    // remain hidden until they have been independently reviewed and allowlisted.
    $applications->each(function ($application) {
        $url = trim((string) $application->launch_url);
        $safeInternalPath = $url !== ''
            && str_starts_with($url, '/')
            && ! str_starts_with($url, '//')
            && ! str_contains($url, chr(92))
            && ! preg_match('/[\\r\\n\\x00-\\x1F\\x7F]/', $url);
        $application->launch_url = $safeInternalPath ? $url : null;
    });

    return response()->json(['data' => $applications]);"""
if source.count(old) == 1:
    source = source.replace(old, new, 1)
    routes.write_text(source, encoding='utf-8')
elif "Route::get('/api/v1/public/digital-applications'" not in source:
    # The public catalogue endpoint is intentionally disabled while the portal
    # is withdrawn. Keep the browser-side safety check on the dormant view.
    pass
else:
    raise SystemExit("GLD portal security: public API route anchor missing or duplicated.")

view = root / 'resources/views/gld-portal.blade.php'
html = view.read_text(encoding='utf-8')
old_js = "function safe(x){let v=String(x.launch_url||'').trim();if(v.startsWith('/')&&!v.startsWith('//'))return v;try{let u=new URL(v);if(u.protocol==='https:'||u.protocol==='http:')return u.href}catch(e){}return '';}"
new_js = "function safe(x){let v=String(x.launch_url||'').trim();if(v.startsWith('/')&&!v.startsWith('//')&&!v.includes('\\\\')&&!/[\\r\\n\\x00-\\x1F\\x7F]/.test(v))return v;return '';}"
if html.count(old_js) != 1:
    raise SystemExit("GLD portal security: browser launch-link validator anchor missing or duplicated.")
html = html.replace(old_js, new_js, 1)
if "target=\"_blank\" rel=\"noopener noreferrer\"" not in html:
    raise SystemExit("GLD portal security: external-link isolation marker missing.")
view.write_text(html, encoding='utf-8')

# Fail the image build if active public launch paths lose their safeguards.
check = routes.read_text(encoding='utf-8')
check_view = view.read_text(encoding='utf-8')
if "Route::get('/api/v1/public/digital-applications'" in check:
    for required in ["$safeInternalPath", "! str_starts_with($url, '//')", "$application->launch_url = $safeInternalPath ? $url : null;"]:
        if required not in check:
            raise SystemExit("GLD portal security verification failed: " + required)
if "function safe(x){let v=String(x.launch_url||'').trim();if(v.startsWith('/')&&!v.startsWith('//')" not in check_view:
    raise SystemExit("GLD portal security verification failed: client-side URL filter missing.")
print("GLD portal: public API and browser now expose same-origin application links only.")
