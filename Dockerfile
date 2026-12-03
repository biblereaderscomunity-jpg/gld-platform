FROM node:22-bookworm-slim AS source
RUN apt-get update && apt-get install -y --no-install-recommends unzip python3 && rm -rf /var/lib/apt/lists/*
WORKDIR /src
COPY GLD-STEP54-LOT1-FUSION-RAILWAY.zip /tmp/gld.zip
RUN set -eux; unzip -q /tmp/gld.zip -d /src/unpacked; test -f /src/unpacked/gld_platform_final/artisan; test -f /src/unpacked/gld_platform_final/composer.json; test -f /src/unpacked/gld_platform_final/routes/web.php; test -f /src/unpacked/gld_platform_final/routes/api.php; test -f /src/unpacked/gld_platform_final/resources/views/dashboard.blade.php; test -f /src/unpacked/gld_platform_final/docker/entrypoint.sh; cp -a /src/unpacked/gld_platform_final/. /src/app/
WORKDIR /src/app
RUN python3 - <<'PY2'
from pathlib import Path
p=Path('app/Http/Controllers/Api/V1/AuthController.php')
s=p.read_text(encoding='utf-8')
old='$user = $request->user();'
new='$user = Auth::user();'
if old not in s: raise SystemExit('GLD auth patch target not found')
p.write_text(s.replace(old,new,1),encoding='utf-8')
print('GLD auth login fix: Auth::user() used after Auth::attempt().')
PY2
RUN python3 - <<'PY'
from pathlib import Path
p=Path('resources/views/dashboard.blade.php'); s=p.read_text(encoding='utf-8')
required=['gld_api_token','/api/v1/auth/login','openModule','openRecordEditor','renderCreateForm','openOrganizationSection','data-gld-org-section']
missing=[x for x in required if x not in s]
if missing: raise SystemExit('GLD dashboard validation failed: '+', '.join(missing))
print('GLD dashboard validation: OK')
PY
FROM node:22-bookworm-slim AS assets
WORKDIR /app
COPY --from=source /src/app/ /app/
RUN npm install --no-audit --no-fund && npm run build
FROM composer:2.8 AS vendor
WORKDIR /app
COPY --from=source /src/app/ /app/
RUN composer install --no-dev --no-interaction --prefer-dist --optimize-autoloader --no-progress && php artisan package:discover --ansi
RUN set -eux; find app bootstrap config database routes -type f -name '*.php' -print0 2>/dev/null | xargs -0 -r -n1 php -l; php artisan --version; php artisan route:list >/tmp/gld-route-list.txt; test -s /tmp/gld-route-list.txt
FROM php:8.4-fpm-bookworm AS runtime
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends nginx supervisor libpq-dev libonig-dev libzip-dev gettext-base curl && docker-php-ext-install mbstring pdo_pgsql bcmath opcache && rm -rf /var/lib/apt/lists/* && mkdir -p /run/nginx /var/log/supervisor
ENV APP_ENV=production APP_DEBUG=false LOG_CHANNEL=stderr PORT=8080
COPY --from=vendor /app /app
COPY --from=assets /app/public/build /app/public/build
COPY --from=source /src/app/docker/nginx/default.conf.template /etc/nginx/templates/default.conf.template
COPY --from=source /src/app/docker/php-fpm/zz-gld.conf /usr/local/etc/php-fpm.d/zz-gld.conf
COPY --from=source /src/app/docker/supervisor/supervisord.conf /etc/supervisor/conf.d/gld.conf
COPY --from=source /src/app/docker/entrypoint.sh /usr/local/bin/gld-entrypoint
RUN set -eux; chmod +x /usr/local/bin/gld-entrypoint; mkdir -p storage/framework/cache storage/framework/sessions storage/framework/views storage/logs bootstrap/cache; chown -R www-data:www-data storage bootstrap/cache; chmod -R ug+rwx storage bootstrap/cache
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=5 CMD curl --fail --silent http://127.0.0.1:${PORT:-8080}/up >/dev/null || exit 1
ENTRYPOINT ["/usr/local/bin/gld-entrypoint"]
CMD ["/usr/bin/supervisord", "-n", "-c", "/etc/supervisor/supervisord.conf"]
