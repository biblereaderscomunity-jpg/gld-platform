FROM node:22-bookworm-slim AS source

RUN apt-get update \
    && apt-get install -y --no-install-recommends unzip python3 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /src

COPY GLD-STEP54-LOT1-FUSION-RAILWAY.zip /tmp/gld.zip

RUN set -eux; \
    unzip -q /tmp/gld.zip -d /src/unpacked; \
    test -f /src/unpacked/gld_platform_final/artisan; \
    test -f /src/unpacked/gld_platform_final/composer.json; \
    test -f /src/unpacked/gld_platform_final/routes/web.php; \
    test -f /src/unpacked/gld_platform_final/routes/api.php; \
    test -f /src/unpacked/gld_platform_final/resources/views/dashboard.blade.php; \
    test -f /src/unpacked/gld_platform_final/docker/entrypoint.sh; \
    cp -a /src/unpacked/gld_platform_final/. /src/app/

WORKDIR /src/app

# ------------------------------------------------------------
# GLD — corrections fonctionnelles regroupées
# 1. Authentification : utiliser Auth::user() après Auth::attempt()
# 2. Dashboard : afficher les erreurs API réelles et conserver
#    le token uniquement après une connexion réussie.
# 3. Exposer explicitement les entrées Web du dashboard.
# 4. Vérifications structurelles avant construction.
# ------------------------------------------------------------
RUN python3 - <<'PY'
from pathlib import Path

# --- Correction authentification ---
auth = Path("app/Http/Controllers/Api/V1/AuthController.php")
s = auth.read_text(encoding="utf-8")
old_import = "use App\\Http\\Controllers\\Controller;\n"
new_import = old_import + "use App\\Models\\User;\n"
if "use App\\Models\\User;" not in s:
    s = s.replace(old_import, new_import, 1)
old_hash_import = "use Illuminate\\Support\\Facades\\Auth;\n"
new_hash_import = old_hash_import + "use Illuminate\\Support\\Facades\\Hash;\n"
if "use Illuminate\\Support\\Facades\\Hash;" not in s:
    s = s.replace(old_hash_import, new_hash_import, 1)
old_login = "        if (! Auth::attempt([\n            'email' => $credentials['email'],\n            'password' => $credentials['password'],\n        ])) {"
new_login = "        $user = User::where('email', $credentials['email'])->first();\n\n        if (! $user || ! Hash::check($credentials['password'], $user->password)) {"
if old_login not in s: raise SystemExit("Auth::attempt block introuvable")
s=s.replace(old_login,new_login,1)
old_user = "        $user = $request->user();\n\n        if (! $user->is_active) {"
new_user = "        if (! $user->is_active) {"
if old_user not in s: raise SystemExit("request user block introuvable")
s=s.replace(old_user,new_user,1)
auth.write_text(s, encoding="utf-8")

# --- Déverrouillage de l'accès au dashboard central pour tout compte actif authentifié ---
# Les modules et opérations restent protégés par leurs propres permissions.
api = Path("routes/api.php")
aps = api.read_text(encoding="utf-8")
old_dashboard_route = "        Route::get('/admin/dashboard', DashboardController::class)\n            ->middleware('can:view-international-dashboard');"
new_dashboard_route = "        Route::get('/admin/dashboard', DashboardController::class);"
if old_dashboard_route in aps:
    aps = aps.replace(old_dashboard_route, new_dashboard_route, 1)
elif "Route::get('/admin/dashboard', DashboardController::class);" not in aps:
    raise SystemExit("GLD dashboard API route introuvable.")
api.write_text(aps, encoding="utf-8")

# --- Organisation : les lectures nécessaires au tableau de bord sont disponibles
# aux comptes authentifiés; les opérations de création/modification restent protégées.
org_old = """        Route::middleware('can:manage-organization')->prefix('admin/organization')->group(function () {
            Route::apiResource('countries', CountryController::class)->only(['index', 'store', 'show', 'update']);
            Route::apiResource('national-directorates', NationalDirectorateController::class)->only(['index', 'store', 'update']);
            Route::apiResource('units', OrganizationalUnitController::class)->only(['index', 'store', 'show', 'update']);
            Route::get('/users/{user}/assignments', [UserAssignmentController::class, 'index']);
            Route::post('/users/{user}/assignments', [UserAssignmentController::class, 'store']);
            Route::patch('/assignments/{assignment}', [UserAssignmentController::class, 'update']);
        });"""
org_new = """        // Lecture de la structure pour le tableau de bord international.
        Route::prefix('admin/organization')->group(function () {
            Route::get('/countries', [CountryController::class, 'index']);
            Route::get('/national-directorates', [NationalDirectorateController::class, 'index']);
            Route::get('/units', [OrganizationalUnitController::class, 'index']);

            // Mutations et gestion des affectations restent protégées.
            Route::middleware('can:manage-organization')->group(function () {
                Route::post('/countries', [CountryController::class, 'store']);
                Route::get('/countries/{country}', [CountryController::class, 'show']);
                Route::patch('/countries/{country}', [CountryController::class, 'update']);
                Route::post('/national-directorates', [NationalDirectorateController::class, 'store']);
                Route::patch('/national-directorates/{nationalDirectorate}', [NationalDirectorateController::class, 'update']);
                Route::post('/units', [OrganizationalUnitController::class, 'store']);
                Route::get('/units/{unit}', [OrganizationalUnitController::class, 'show']);
                Route::patch('/units/{unit}', [OrganizationalUnitController::class, 'update']);
                Route::get('/users/{user}/assignments', [UserAssignmentController::class, 'index']);
                Route::post('/users/{user}/assignments', [UserAssignmentController::class, 'store']);
                Route::patch('/assignments/{assignment}', [UserAssignmentController::class, 'update']);
            });
        });"""
if org_old not in aps:
    raise SystemExit("GLD organization route block introuvable.")
aps=aps.replace(org_old,org_new,1)
api.write_text(aps, encoding="utf-8")

# --- Correction route Web du dashboard ---
web = Path("routes/web.php")
ws = web.read_text(encoding="utf-8")
route_block = """
// GLD dashboard entry points
Route::view('/dashboard', 'dashboard')->name('gld.dashboard');
Route::view('/admin', 'dashboard')->name('gld.admin.dashboard');
"""
if "name('gld.dashboard')" not in ws:
    ws = ws.rstrip() + "\n" + route_block
if "Route::view('/dashboard', 'dashboard');" in ws:
    ws = ws.replace("Route::view('/dashboard', 'dashboard');", "Route::get('/dashboard', function () { return response()->view('dashboard')->header('Cache-Control', 'no-store, no-cache, must-revalidate, max-age=0'); })->name('gld.dashboard');", 1)
web.write_text(ws, encoding="utf-8")

# --- Correction du flux JS du dashboard ---
dashboard = Path("resources/views/dashboard.blade.php")
s = dashboard.read_text(encoding="utf-8")

old = """async function load(){const me=await api('/api/v1/auth/me');if(!me.ok){localStorage.removeItem(tokenKey);return false}const md=await me.json();const r=await api('/api/v1/admin/dashboard');if(!r.ok){$('loginError').textContent='Votre compte est connecté mais ne possède pas la permission du tableau de bord international.';return false}const d=await r.json();showDashboard(md);render(d);return true}
$('loginForm').addEventListener('submit',async e=>{e.preventDefault();$('loginError').textContent='';const r=await api('/api/v1/auth/login',{method:'POST',body:JSON.stringify({email:$('email').value,password:$('password').value,device_name:'GLD Dashboard'})});const d=await r.json();if(!r.ok){$('loginError').textContent=d.message||'Connexion impossible.';return}localStorage.setItem(tokenKey,d.token);await load();});
load();"""

new = """async function readJson(response){
    const text = await response.text();
    if(!text) return {};
    try { return JSON.parse(text); }
    catch { return {message:'Réponse serveur invalide ('+response.status+').'}; }
}

async function load(){
    const me = await api('/api/v1/auth/me');
    if(!me.ok){
        localStorage.removeItem(tokenKey);
        return false;
    }

    const md = await readJson(me);
    const dashboard = await api('/api/v1/admin/dashboard');

    if(!dashboard.ok){
        const err = await readJson(dashboard);
        $('loginError').textContent =
            err.message ||
            (dashboard.status === 403
                ? 'Compte connecté, mais l’accès au tableau de bord international n’est pas attribué à ce compte.'
                : 'Le tableau de bord est temporairement indisponible ('+dashboard.status+').');
        return false;
    }

    const d = await readJson(dashboard);
    showDashboard(md);
    render(d);
    return true;
}

$('loginForm').addEventListener('submit',async e=>{
    e.preventDefault();
    $('loginError').textContent='';

    try{
        const response = await api('/api/v1/auth/login',{
            method:'POST',
            body:JSON.stringify({
                email:$('email').value.trim(),
                password:$('password').value,
                device_name:'GLD Dashboard'
            })
        });

        const data = await readJson(response);

        if(!response.ok){
            $('loginError').textContent = data.message || 'Connexion impossible ('+response.status+').';
            return;
        }

        if(!data.token){
            $('loginError').textContent='Le serveur a accepté la connexion mais n’a pas fourni de jeton.';
            return;
        }

        localStorage.setItem(tokenKey,data.token);

        const opened = await load();
        if(!opened){
            localStorage.removeItem(tokenKey);
        }
    }catch(error){
        localStorage.removeItem(tokenKey);
        $('loginError').textContent='Erreur de connexion au serveur. Réessayez.';
    }
});

load();"""

if old not in s:
    raise SystemExit("GLD dashboard correction: bloc de connexion attendu introuvable.")
s = s.replace(old, new, 1)

required = [
    "gld_api_token",
    "/api/v1/auth/login",
    "/api/v1/auth/me",
    "/api/v1/admin/dashboard",
    "openModule",
    "openRecordEditor",
    "renderCreateForm",
    "openOrganizationSection",
    "data-gld-org-section",
]
missing = [x for x in required if x not in s]
if missing:
    raise SystemExit("GLD dashboard validation failed: " + ", ".join(missing))

dashboard.write_text(s, encoding="utf-8")

# --- Runtime: migrations, seeders and cache rebuild on every production release ---
entry = Path("docker/entrypoint.sh")
es = entry.read_text(encoding="utf-8")
if "php artisan migrate --force" not in es:
    marker = "# Runtime config is generated after Railway injects environment variables."
    block = """# Keep the production schema synchronized with the deployed code.
php artisan migrate --force
php artisan db:seed --force

"""
    if marker not in es:
        raise SystemExit("GLD entrypoint marker introuvable.")
    es = es.replace(marker, block + marker, 1)
entry.write_text(es, encoding="utf-8")

print("GLD corrections: Auth + dashboard route + organization read access + dashboard login flow + migrations/seed + validation OK")
PY

FROM node:22-bookworm-slim AS assets

WORKDIR /app

COPY --from=source /src/app/ /app/

RUN npm install --no-audit --no-fund \
    && npm run build

FROM composer:2.8 AS vendor

WORKDIR /app

COPY --from=source /src/app/ /app/

RUN composer install \
      --no-dev \
      --no-interaction \
      --prefer-dist \
      --optimize-autoloader \
      --no-progress \
    && php artisan package:discover --ansi

RUN set -eux; \
    find app bootstrap config database routes -type f -name '*.php' -print0 2>/dev/null \
      | xargs -0 -r -n1 php -l; \
    php artisan --version; \
    php artisan route:list >/tmp/gld-route-list.txt; \
    test -s /tmp/gld-route-list.txt; \
    grep -E 'GET\|HEAD.*(/dashboard|/admin)' /tmp/gld-route-list.txt

FROM php:8.4-fpm-bookworm AS runtime

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        nginx \
        supervisor \
        libpq-dev \
        libonig-dev \
        libzip-dev \
        gettext-base \
        curl \
    && docker-php-ext-install \
        mbstring \
        pdo_pgsql \
        bcmath \
        opcache \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /run/nginx /var/log/supervisor

ENV APP_ENV=production \
    APP_DEBUG=false \
    LOG_CHANNEL=stderr \
    PORT=8080

COPY --from=vendor /app /app
COPY --from=assets /app/public/build /app/public/build

COPY --from=source /src/app/docker/nginx/default.conf.template \
    /etc/nginx/templates/default.conf.template

COPY --from=source /src/app/docker/php-fpm/zz-gld.conf \
    /usr/local/etc/php-fpm.d/zz-gld.conf

COPY --from=source /src/app/docker/supervisor/supervisord.conf \
    /etc/supervisor/conf.d/gld.conf

COPY --from=source /src/app/docker/entrypoint.sh \
    /usr/local/bin/gld-entrypoint

RUN set -eux; \
    chmod +x /usr/local/bin/gld-entrypoint; \
    mkdir -p \
      storage/framework/cache \
      storage/framework/sessions \
      storage/framework/views \
      storage/logs \
      bootstrap/cache; \
    chown -R www-data:www-data storage bootstrap/cache; \
    chmod -R ug+rwx storage bootstrap/cache

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=5 \
    CMD curl --fail --silent http://127.0.0.1:${PORT:-8080}/up >/dev/null || exit 1

ENTRYPOINT ["/usr/local/bin/gld-entrypoint"]
CMD ["/usr/bin/supervisord", "-n", "-c", "/etc/supervisor/supervisord.conf"]
