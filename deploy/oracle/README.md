# GLD Oracle Cloud migration preparation

This branch is an isolated preparation track. It does not change `main`, `gld-consolidation`, Railway, the current production deployment, or any production data.

## Target

Evaluate Oracle Cloud Infrastructure (OCI) Always Free as a zero-recurring-cost host for the existing Laravel application, subject to account eligibility, regional capacity, and the free-tier limits.

Official limits currently documented by Oracle:
- Ampere A1: up to 2 OCPUs and 12 GB RAM total per tenancy.
- Block volumes: up to 200 GB total in the home region, including boot volumes.
- Always Free resources continue after the 30-day trial, if the resources created are actually Always Free eligible.
- Oracle requires a valid credit/debit card for identity verification for most sign-ups; a temporary authorization hold may occur.
- Idle Always Free compute may be reclaimed. Keep the instance active and monitor it.

Official references:
- https://www.oracle.com/cloud/free/
- https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm
- https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm

## Existing GLD deployment facts

- Source repository: `biblereaderscomunity-jpg/gld-platform`.
- Source branch to preserve: `gld-consolidation`.
- Existing Dockerfile builds the Laravel application from the committed Step 54 ZIP, overlays the reviewed lockfiles and seeders, builds frontend assets, installs Composer dependencies, and runs PHP lint / Artisan route checks.
- The runtime image uses PHP 8.4 FPM, nginx, supervisor, and PostgreSQL's `pdo_pgsql` extension.
- The existing Dockerfile was written for Railway. OCI migration must validate the build for ARM64 before it is used on an Ampere A1 VM.
- The production database and financial receipt files must be backed up and transferred separately. Never point the new host at production until a verified backup and restore test exist.

## Migration sequence

1. Confirm the OCI account, home region, and that an Ampere A1 VM is available as Always Free.
2. Provision only resources explicitly labelled Always Free. Do not enable Pay As You Go or create paid resources.
3. Prepare a hardened Ubuntu ARM64 host, Docker Engine, and Docker Compose.
4. Build and test the existing GLD image for ARM64. Resolve any architecture-specific build issue in this branch only.
5. Prepare persistent PostgreSQL and private file storage. Do not run production migrations or seeders during initial deployment.
6. Restore a verified database backup and receipt-file backup into the new environment.
7. Configure DNS and HTTPS, then test login, dashboard, APIs, uploads, and health checks.
8. Switch traffic only after acceptance. Keep Railway available for rollback until the new deployment is proven stable.

## Safety rules

- Do not delete Railway services, volumes, domains, PostgreSQL, or the existing deployment during preparation.
- Do not commit credentials, private keys, `.env` files, database dumps, or receipt files.
- Do not run `php artisan migrate --force`, `db:seed`, or the GLD admin seeder automatically.
- Do not expose PostgreSQL or private financial receipt storage to the public internet.
- Keep all Oracle resources within the Always Free allowance; check the OCI cost/usage page before creating resources.
