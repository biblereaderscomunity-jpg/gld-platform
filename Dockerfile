# GLD Platform — Railway Dockerfile

FROM node:22-bookworm AS frontend

WORKDIR /build

COPY GLD-FINAL-STEP42-CENTRAL-DASHBOARD.zip /tmp/gld.zip

RUN apt-get update \
    && apt-get install -y --no-install-recommends unzip \
    && rm -rf /var/lib/apt/lists/* \
    && unzip -q /tmp/gld.zip -d /tmp/gld \
    && mkdir -p /build/app \
    && cp -a /tmp/gld/gld_platform_final/. /build/app/

WORKDIR /build/app

RUN npm install && npm run build


FROM composer:2.8 AS vendor

WORKDIR /build

COPY GLD-FINAL-STEP42-CENTRAL-DASHBOARD.zip /tmp/gld.zip

RUN apk add --no-cache unzip \
    && unzip -q /tmp/gld.zip -d /tmp/gld \
    && mkdir -p /build/app \
    && cp -a /tmp/gld/gld_platform_final/. /build/app/

WORKDIR /build/app

RUN composer install \
    --no-dev \
    --prefer-dist \
    --no-interaction \
    --optimize-autoloader \
    --no-progress


FROM php:8.4-cli-bookworm

WORKDIR /var/www/html

ENV APP_ENV=production \
    APP_DEBUG=false \
    LOG_CHANNEL=stderr \
    PORT=8080

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        libpq-dev \
        libzip-dev \
        libicu-dev \
        unzip \
    && docker-php-ext-install \
        bcmath \
        intl \
        opcache \
        pdo_pgsql \
        zip \
    && rm -rf /var/lib/apt/lists/*

COPY --from=vendor /build/app /var/www/html
COPY --from=frontend /build/app/public/build /var/www/html/public/build

RUN mkdir -p \
        storage/framework/cache \
        storage/framework/sessions \
        storage/framework/views \
        storage/logs \
    && chown -R www-data:www-data storage bootstrap/cache \
    && chmod -R ug+rwx storage bootstrap/cache

RUN php artisan storage:link || true

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=5 \
    CMD php artisan about >/dev/null 2>&1 || exit 1

CMD ["sh", "-c", "php artisan config:cache && php artisan route:cache && php artisan view:cache && php artisan migrate --force && php artisan serve --host=0.0.0.0 --port=${PORT:-8080}"]
