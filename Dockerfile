# GLD Platform — Railway production image
# Compatible with this repository even when composer.lock/package-lock.json are absent.
FROM composer:2.8 AS vendor
WORKDIR /app
COPY composer.json ./
RUN composer install --no-dev --no-interaction --prefer-dist --optimize-autoloader --no-scripts
COPY . .
RUN php artisan package:discover --ansi

FROM node:22-bookworm-slim AS assets
WORKDIR /app
COPY package.json ./
RUN npm install --no-audit --no-fund
COPY . .
RUN npm run build

FROM php:8.4-fpm-bookworm AS runtime
WORKDIR /app
RUN apt-get update \
    && apt-get install -y --no-install-recommends nginx supervisor libpq-dev libonig-dev libzip-dev gettext-base curl \
    && docker-php-ext-install mbstring pdo_pgsql bcmath opcache \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /run/nginx /var/log/supervisor

ENV APP_ENV=production \
    APP_DEBUG=false \
    LOG_CHANNEL=stderr \
    PORT=8080

COPY --from=vendor /app /app
COPY --from=assets /app/public/build /app/public/build
COPY docker/nginx/default.conf.template /etc/nginx/templates/default.conf.template
COPY docker/php-fpm/zz-gld.conf /usr/local/etc/php-fpm.d/zz-gld.conf
COPY docker/supervisor/supervisord.conf /etc/supervisor/conf.d/gld.conf
COPY docker/entrypoint.sh /usr/local/bin/gld-entrypoint

RUN chmod +x /usr/local/bin/gld-entrypoint \
    && mkdir -p storage/framework/cache storage/framework/sessions storage/framework/views storage/logs bootstrap/cache \
    && chown -R www-data:www-data storage bootstrap/cache

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD curl --fail --silent http://127.0.0.1:${PORT:-8080}/up >/dev/null || exit 1

ENTRYPOINT ["/usr/local/bin/gld-entrypoint"]
CMD ["/usr/bin/supervisord", "-n", "-c", "/etc/supervisor/supervisord.conf"]
