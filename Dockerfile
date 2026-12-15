
# GLD Platform — Railway build from the consolidated Laravel source ZIP.
# Validation gate: selected dashboard subsections are lazy-loaded before JS syntax checks.

FROM node:22-bookworm-slim AS source

RUN apt-get update \
    && apt-get install -y --no-install-recommends unzip python3 python3-pip \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /src

COPY GLD-STEP54-LOT1-FUSION-RAILWAY-CORRIGE-FINAL.zip /tmp/gld.zip
COPY composer.lock /tmp/composer.lock
COPY package-lock.json /tmp/package-lock.json
COPY database/seeders/DatabaseSeeder.php /tmp/DatabaseSeeder.php
COPY database/seeders/GldInternationalAdminSeeder.php /tmp/GldInternationalAdminSeeder.php
COPY overrides/restore_archives.py /tmp/restore_archives.py
COPY overrides/lazy_module_tabs.py /tmp/lazy_module_tabs.py
COPY overrides/diagnose_dashboard_auth.py /tmp/diagnose_dashboard_auth.py
COPY overrides/focus_edit_form.py /tmp/focus_edit_form.py
COPY overrides/gld_persistent_media.py /tmp/gld_persistent_media.py
COPY overrides/resource_library_ui.py /tmp/resource_library_ui.py
COPY overrides/fix_country_and_testimonies.py /tmp/fix_country_and_testimonies.py
COPY overrides/add_events_and_international_reports.py /tmp/add_events_and_international_reports.py
COPY overrides/generate_country_catalog.py /tmp/generate_country_catalog.py
COPY overrides/secure_gallery_publication.py /tmp/secure_gallery_publication.py
COPY overrides/collaboration_chat_ui.py /tmp/collaboration_chat_ui.py
COPY overrides/livekit_collaboration.py /tmp/livekit_collaboration.py
COPY overrides/training_management_ui.py /tmp/training_management_ui.py

RUN set -eux; \
    test -s /tmp/composer.lock; \
    test -s /tmp/package-lock.json; \
    mkdir -p /src/app; \
    unzip -q /tmp/gld.zip -d /src/app; \
    python3 -m pip install --break-system-packages --no-cache-dir pycountry; \
    python3 /tmp/generate_country_catalog.py /src/app; \
    python3 /tmp/secure_gallery_publication.py /src/app; \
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
    cp /tmp/composer.lock /src/app/composer.lock; \
    cp /tmp/package-lock.json /src/app/package-lock.json; \
    cp /tmp/DatabaseSeeder.php /src/app/database/seeders/DatabaseSeeder.php; \
    cp /tmp/GldInternationalAdminSeeder.php /src/app/database/seeders/GldInternationalAdminSeeder.php; \
    python3 /tmp/restore_archives.py /src/app; \
    python3 /tmp/gld_persistent_media.py /src/app; \
    python3 /tmp/resource_library_ui.py /src/app; \
    python3 /tmp/lazy_module_tabs.py /src/app; \
    python3 /tmp/fix_country_and_testimonies.py /src/app; \
    python3 /tmp/add_events_and_international_reports.py /src/app; \
    python3 /tmp/diagnose_dashboard_auth.py /src/app; \
    python3 /tmp/focus_edit_form.py /src/app; \
    python3 /tmp/collaboration_chat_ui.py /src/app; \
    python3 /tmp/livekit_collaboration.py /src/app; \
    python3 /tmp/training_management_ui.py /src/app

# Repair the orphaned async token in the bundled dashboard JavaScript.
# Validate the complete inline script before the image can build.
RUN python3 - <<'PY'
from pathlib import Path
import re
import subprocess

view = Path("/src/app/resources/views/dashboard.blade.php")
source = view.read_text(encoding="utf-8")
source, replacements = re.subn(
    r"(?m)^async[ \t]*\r?\n(?=async function openContactsManagement\s*\()",
    "",
    source,
    count=1,
)
if replacements != 1:
    raise SystemExit("Expected exactly one orphaned async token before openContactsManagement; refusing an unsafe patch.")

scripts = re.findall(r"<script\b[^>]*>(.*?)</script>", source, flags=re.S | re.I)
if len(scripts) != 1:
    raise SystemExit(f"Expected one inline dashboard script, found {len(scripts)}.")
script_path = Path("/tmp/gld-dashboard-inline.js")
script_path.write_text(scripts[0], encoding="utf-8")
subprocess.run(["node", "--check", str(script_path)], check=True)
view.write_text(source, encoding="utf-8")
print("GLD dashboard JavaScript syntax repaired and verified.")
PY

FROM node:22-bookworm-slim AS assets

WORKDIR /app

COPY --from=source /src/app/ /app/

RUN npm ci --no-audit --no-fund && npm run build

FROM composer:2.8 AS vendor

WORKDIR /app

COPY --from=source /src/app/ /app/

RUN composer validate --strict --no-check-publish \
    && composer install --no-dev --no-interaction --prefer-dist --optimize-autoloader --no-progress

RUN set -eu; \
    echo "GLD_CHECK_1_PHP_LINT_START"; \
    find app bootstrap config database routes -type f -name '*.php' > /tmp/gld-php-files.txt; \
    while IFS= read -r file; do \
        echo "Checking PHP file: $file"; \
        php -l "$file" || exit 1; \
    done < /tmp/gld-php-files.txt; \
    echo "GLD_CHECK_1_PHP_LINT_OK"

RUN set -eux; \
    echo "GLD_CHECK_2_ARTISAN_VERSION_START"; \
    php artisan --version; \
    echo "GLD_CHECK_2_ARTISAN_VERSION_OK"

RUN set -eux; \
    echo "GLD_CHECK_3_ROUTE_LIST_START"; \
    php artisan route:list; \
    echo "GLD_CHECK_3_ROUTE_LIST_OK"

FROM php:8.4-fpm-bookworm AS runtime

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends nginx supervisor libpq-dev libonig-dev libzip-dev gettext-base curl \
    && docker-php-ext-install mbstring pdo_pgsql bcmath opcache \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /run/nginx /var/log/supervisor

ENV APP_ENV=production APP_DEBUG=false LOG_CHANNEL=stderr PORT=8080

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

HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=5 CMD curl --fail --silent http://127.0.0.1:${PORT:-8080}/up >/dev/null || exit 1

ENTRYPOINT ["/usr/local/bin/gld-entrypoint"]

CMD ["/usr/bin/supervisord", "-n", "-c", "/etc/supervisor/supervisord.conf"]
