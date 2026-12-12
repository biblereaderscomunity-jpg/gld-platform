
# GLD Platform — Railway build using verified dependency lockfiles
# Original project ZIP is preserved; approved seeders are overlaid.

FROM node:22-bookworm-slim AS source

RUN apt-get update \
    && apt-get install -y --no-install-recommends unzip python3 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /src

COPY GLD-STEP54-LOT1-FUSION-RAILWAY-CORRIGE-FINAL.zip /tmp/gld.zip
COPY composer.lock /tmp/composer.lock
COPY package-lock.json /tmp/package-lock.json
COPY database/seeders/DatabaseSeeder.php /tmp/DatabaseSeeder.php
COPY database/seeders/GldInternationalAdminSeeder.php /tmp/GldInternationalAdminSeeder.php

RUN set -eux; \
    mkdir -p /src/app; \
    unzip -q /tmp/gld.zip -d /src/app; \
    test -f /src/app/artisan; \
    test -f /src/app/composer.json; \
    test -f /src/app/package.json; \
    test -f /src/app/routes/web.php; \
    test -f /src/app/routes/api.php; \
    test -f /src/app/resources/views/dashboard.blade.php; \
    test -f /src/app/docker/entrypoint.sh; \
    test -f /src/app/docker/nginx/default.conf.template; \
    test -f /src/app/docker/php-fpm/zz-gld.conf; \
    test -f /src/app/docker/supervisor/supervisord.conf; \
    test -f /src/app/database/seeders/DatabaseSeeder.php; \
    test -s /tmp/composer.lock; \
    test -s /tmp/package-lock.json; \
    test -s /tmp/DatabaseSeeder.php; \
    test -s /tmp/GldInternationalAdminSeeder.php; \
    cp /tmp/composer.lock /src/app/composer.lock; \
    cp /tmp/package-lock.json /src/app/package-lock.json; \
    cp /tmp/DatabaseSeeder.php /src/app/database/seeders/DatabaseSeeder.php; \
    cp /tmp/GldInternationalAdminSeeder.php /src/app/database/seeders/GldInternationalAdminSeeder.php



# Restore the previously working GLD dashboard entry and resilient login handling.
# The original ZIP remains unchanged; only extracted application files are overlaid.
RUN python3 - <<'PY'
from pathlib import Path
import re

root = Path("/src/app")

# The API dashboard is still protected by Sanctum authentication.
# Its dashboard-level permission gate is removed as in the earlier working build;
# individual module read/write endpoints retain their own authorization.
api = root / "routes/api.php"
a = api.read_text(encoding="utf-8")
a = re.sub(
    r"(Route::get\('/admin/dashboard',\s*DashboardController::class\))\s*->middleware\('can:view-international-dashboard'\);",
    r"\1;",
    a,
    count=1
)
api.write_text(a, encoding="utf-8")

# Keep the known public dashboard URL and restore the admin alias without caching.
web = root / "routes/web.php"
w = web.read_text(encoding="utf-8")
if "name('gld.dashboard')" not in w:
    w += """
// GLD dashboard entry points
Route::get('/dashboard', function () {
    return response()->view('dashboard')->header('Cache-Control', 'no-store, no-cache, must-revalidate, max-age=0');
})->name('gld.dashboard');
Route::view('/admin', 'dashboard')->name('gld.admin.dashboard');
"""
else:
    w = w.replace(
        "Route::view('/dashboard', 'dashboard');",
        "Route::get('/dashboard', function () { return response()->view('dashboard')->header('Cache-Control', 'no-store, no-cache, must-revalidate, max-age=0'); })->name('gld.dashboard');",
        1
    )
web.write_text(w, encoding="utf-8")

# Ensure a failed fetch is shown in the form instead of silently returning to it.
view = root / "resources/views/dashboard.blade.php"
v = view.read_text(encoding="utf-8")
start = v.find("$('loginForm').addEventListener('submit'")
if start < 0:
    raise SystemExit("GLD login submit handler not found")
end = v.find("\nload();", start)
if end < 0:
    end = v.find("load();", start)
if end < 0:
    raise SystemExit("GLD initial load call not found")
end += len("load();")
replacement = r"""
async function readLoginResponse(response) {
    const raw = await response.text();
    if (!raw) return {};
    try { return JSON.parse(raw); }
    catch (_) { return {message: 'Réponse serveur invalide (' + response.status + ').'}; }
}

$('loginForm').addEventListener('submit', async e => {
    e.preventDefault();
    $('loginError').textContent = 'Connexion en cours…';
    try {
        const response = await api('/api/v1/auth/login', {
            method: 'POST',
            body: JSON.stringify({
                email: $('email').value.trim(),
                password: $('password').value,
                device_name: 'GLD Dashboard'
            })
        });
        const data = await readLoginResponse(response);
        if (!response.ok) {
            $('loginError').textContent = data.message || 'Connexion impossible (' + response.status + ').';
            return;
        }
        if (!data.token) {
            $('loginError').textContent = 'Le serveur n’a pas fourni le jeton de connexion.';
            return;
        }
        localStorage.setItem(tokenKey, data.token);
        const opened = await load();
        if (!opened) {
            $('loginError').textContent = $('loginError').textContent || 'Connexion établie, mais le tableau de bord n’a pas pu être chargé.';
        }
    } catch (error) {
        $('loginError').textContent = 'Erreur réseau pendant la connexion. Vérifiez la connexion puis réessayez.';
    }
});

load();"""
v = v[:start] + replacement + v[end:]
view.write_text(v, encoding="utf-8")

print("GLD dashboard compatibility overlay restored; no database migrations or seeders executed.")
PY

FROM node:22-bookworm-slim AS assets

WORKDIR /app
COPY --from=source /src/app/ /app/

RUN npm ci --no-audit --no-fund \
    && npm run build

FROM composer:2.8 AS vendor

WORKDIR /app
COPY --from=source /src/app/ /app/

RUN set -eux; \
    test -s composer.lock; \
    composer install \
      --no-dev \
      --no-interaction \
      --prefer-dist \
      --optimize-autoloader \
      --no-progress

RUN set -eux; \
    find app bootstrap config database routes -type f -name '*.php' -print0 \
      | xargs -0 -r -n1 php -l; \
    php artisan --version; \
    php artisan route:list >/tmp/gld-route-list.txt; \
    test -s /tmp/gld-route-list.txt

FROM php:8.4-fpm-bookworm AS runtime

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        nginx supervisor libpq-dev libonig-dev libzip-dev gettext-base curl \
    && docker-php-ext-install mbstring pdo_pgsql bcmath opcache \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /run/nginx /var/log/supervisor

ENV APP_ENV=production \
    APP_DEBUG=false \
    LOG_CHANNEL=stderr \
    PORT=8080

COPY --from=vendor /app /app
COPY --from=assets /app/public/build /app/public/build
COPY --from=source /src/app/docker/nginx/default.conf.template /etc/nginx/templates/default.conf.template
COPY --from=source /src/app/docker/php-fpm/zz-gld.conf /usr/local/etc/php-fpm.d/zz-gld.conf
COPY --from=source /src/app/docker/supervisor/supervisord.conf /etc/supervisor/conf.d/gld.conf
COPY --from=source /src/app/docker/entrypoint.sh /usr/local/bin/gld-entrypoint

RUN set -eux; \
    chmod +x /usr/local/bin/gld-entrypoint; \
    mkdir -p storage/framework/cache storage/framework/sessions storage/framework/views storage/logs bootstrap/cache; \
    chown -R www-data:www-data storage bootstrap/cache; \
    chmod -R ug+rwx storage bootstrap/cache

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=5 \
    CMD curl --fail --silent http://127.0.0.1:${PORT:-8080}/up >/dev/null || exit 1

ENTRYPOINT ["/usr/local/bin/gld-entrypoint"]
CMD ["/usr/bin/supervisord", "-n", "-c", "/etc/supervisor/supervisord.conf"]
