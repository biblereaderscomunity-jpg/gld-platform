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
old = "$user = $request->user();"
new = "$user = Auth::user();"
if old in s:
    s = s.replace(old, new, 1)
elif new not in s:
    raise SystemExit("GLD auth correction: cible introuvable.")
auth.write_text(s, encoding="utf-8")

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
print("GLD corrections: Auth + dashboard route + dashboard login flow + validation OK")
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
