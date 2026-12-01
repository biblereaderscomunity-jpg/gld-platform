# GLD — Railway production Dockerfile
# Source: GLD-FINAL-STEP42-CENTRAL-DASHBOARD-ORGANISATION-CORRIGE.zip

FROM node:22-bookworm-slim AS assets
WORKDIR /src

RUN apt-get update \
    && apt-get install -y --no-install-recommends unzip \
    && rm -rf /var/lib/apt/lists/*

COPY GLD-FINAL-STEP42-CENTRAL-DASHBOARD-ORGANISATION-CORRIGE.zip /tmp/gld.zip

RUN unzip -q /tmp/gld.zip -d /src/unpacked \
    && cp -a /src/unpacked/gld_platform_final/. /src/app/

WORKDIR /src/app

RUN npm install
RUN npm run build


FROM composer:2 AS vendor

WORKDIR /src

RUN apt-get update \
    && apt-get install -y --no-install-recommends unzip \
    && rm -rf /var/lib/apt/lists/*

COPY GLD-FINAL-STEP42-CENTRAL-DASHBOARD-ORGANISATION-CORRIGE.zip /tmp/gld.zip

RUN unzip -q /tmp/gld.zip -d /src/unpacked \
    && cp -a /src/unpacked/gld_platform_final/. /src/app/

WORKDIR /src/app

RUN composer install \
    --no-dev \
    --no-interaction \
    --prefer-dist \
    --optimize-autoloader \
    --no-scripts \
    && composer dump-autoload \
    --no-dev \
    --optimize \
    --no-scripts


FROM php:8.4-cli-bookworm AS runtime

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        libpq-dev \
        libzip-dev \
        unzip \
    && docker-php-ext-install \
        pdo_pgsql \
        opcache \
    && rm -rf /var/lib/apt/lists/*

ENV APP_ENV=production \
    APP_DEBUG=false \
    LOG_CHANNEL=stderr \
    PORT=8080

COPY --from=vendor /src/app /app
COPY --from=assets /src/app/public/build /app/public/build

RUN mkdir -p \
        storage/framework/cache \
        storage/framework/sessions \
        storage/framework/views \
        storage/logs \
        bootstrap/cache \
    && chown -R www-data:www-data storage bootstrap/cache

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD php artisan about >/dev/null 2>&1 || exit 1

CMD ["sh", "-c", "php artisan config:cache && php artisan route:cache && php artisan view:cache && php artisan migrate --force && php artisan serve --host=0.0.0.0 --port=${PORT:-8080}"]
