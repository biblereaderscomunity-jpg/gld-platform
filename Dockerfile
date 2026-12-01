# GLD — Railway Dockerfile for the GitHub repository root.
# Expected sibling archive: GLD-FINAL-CORRIGE-GENERAL-REVIEW-ORGANISATION-INTERACTIVE(1).zip

FROM node:22-bookworm-slim AS source

RUN apt-get update && apt-get install -y --no-install-recommends unzip \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /src

COPY GLD-FINAL-CORRIGE-GENERAL-REVIEW-ORGANISATION-INTERACTIVE(1).zip /tmp/gld.zip

RUN mkdir -p /src/unpacked /src/app \
    && unzip -q /tmp/gld.zip -d /src/unpacked \
    && test -f /src/unpacked/gld_platform_final/artisan \
    && cp -a /src/unpacked/gld_platform_final/. /src/app/


FROM node:22-bookworm-slim AS assets

WORKDIR /app

COPY --from=source /src/app/ /app/

RUN npm install --no-audit --no-fund \
    && npm run build


FROM composer:2.8 AS vendor

WORKDIR /app

COPY --from=source /src/app/ /app/

RUN composer install --no-dev --no-interaction --prefer-dist --optimize-autoloader --no-scripts \
    && php artisan package:discover --ansi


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
    && docker-php-ext-install mbstring pdo_pgsql bcmath opcache \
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

RUN chmod +x /usr/local/bin/gld-entrypoint \
    && mkdir -p \
        storage/framework/cache \
        storage/framework/sessions \
        storage/framework/views \
        storage/logs \
        bootstrap/cache \
    && chown -R www-data:www-data storage bootstrap/cache

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD curl --fail --silent http://127.0.0.1:${PORT:-8080}/up >/dev/null || exit 1

ENTRYPOINT ["/usr/local/bin/gld-entrypoint"]

CMD ["/usr/bin/supervisord", "-n", "-c", "/etc/supervisor/supervisord.conf"]
