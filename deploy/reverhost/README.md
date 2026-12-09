# GLD — Reverhost pilot deployment

This folder is an **isolated pilot path** for evaluating Reverhost. It does not
replace the existing Railway Dockerfile, Railway service, production database,
or the `gld-consolidation` branch.

## Important suitability warning

Reverhost's free tier has a very small app container (256 MB RAM / 0.5 CPU),
a small PostgreSQL allocation (128 MB per database), and a small S3-compatible
bucket (256 MB). Apps may sleep after inactivity. These limits are suitable
only for a controlled proof-of-deployment or low-volume staging test until
measured. Do not put live donations, financial records, identity documents,
or irreplaceable uploads here.

The Dockerfile uses Laravel's built-in PHP server with one worker to fit the
small pilot container. It is not a hardened, high-concurrency production
server. The application filesystem is ephemeral: uploaded files must be
moved to external S3-compatible object storage before testing uploads. Confirm
the Laravel filesystem configuration and private-file authorization before
enabling any financial-document workflow.

## What this branch changes

- Adds `Dockerfile.reverhost`, a separate Docker build using the existing
  consolidated ZIP and lockfiles.
- Keeps the existing `Dockerfile` and Railway setup unchanged.
- Does not run database migrations, seeders, or create an administrator.
- Does not copy credentials or environment values into the repository.

## Reverhost setup (after account/GitHub authorization)

1. Create a separate Reverhost app from repository
   `biblereaderscomunity-jpg/gld-platform`, branch
   `gld-reverhost-migration`.
2. In the app's **Build** tab, upload or set the Dockerfile from `Dockerfile.reverhost`. Important: Reverhost does not automatically use a Dockerfile merely because it is in GitHub; the Dockerfile must be stored on the Reverhost app. The app must listen on `0.0.0.0:$PORT` (Reverhost defaults to port 3000).
3. Add secrets in the Reverhost dashboard only: `APP_KEY`,
   `DATABASE_URL` (or the provider's documented database URL variable),
   `GLD_ADMIN_EMAIL`, and `GLD_ADMIN_PASSWORD`. Also set
   `APP_ENV=production`, `APP_DEBUG=false`, and `LOG_CHANNEL=stderr`.
   Never commit real values.
4. Check the provider's required port setting. The container listens on
   `PORT` (default 3000) and exposes Laravel's `/up` health endpoint.
5. Use a disposable/test database first. Verify login, dashboard, API,
   queue/background needs, and resource usage before considering any data move.
6. Configure and verify external S3-compatible storage for private uploads
   before enabling receipts or other financial documents.
7. Back up and test restoration before any production migration. Do not run
   `php artisan migrate`, `db:seed`, or the GLD admin seeder automatically.

## Current status

Prepared in GitHub only. No Reverhost account has been connected and no app
has been deployed. A successful image build is still required before this
pilot can be considered validated.
