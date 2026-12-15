# Security and Operations

## Implemented controls

- **Masked KYC.** Aadhaar is returned only as `XXXX XXXX NNNN`. It is searchable server-side but never serialised in full.
- **Private images.** New pledge images live in a private bucket (or private local media). The API issues signed, short-lived access URLs (5 minutes) with `Cache-Control: private, no-store`.
- **Upload validation.** Registration verifies the stored bytes, size, real image type (JPG, PNG, WEBP), and SHA-256 checksum. Uploads are capped at 10 MB (Nginx allows 11 MB).
- **Soft delete.** Pledges are marked `DELETED`, hidden from lists, and excluded from match results.
- **Audit log.** Onboarding, pledge searches, soft deletes, and matching searches are recorded in `AuditLog`. Metadata excludes search terms and KYC values. View records read-only in Django admin.
- **Rate limiting.** Anonymous, user, upload, and matching scopes are throttled; set `CACHE_URL` to Redis so counters are shared.
- **Production settings.** With `DJANGO_DEBUG=false`, a strong secret key is required, and secure cookies, HTTPS redirect, and HSTS are enabled by default. Nginx adds `X-Content-Type-Options`, `X-Frame-Options`, and `Referrer-Policy` headers.

## Known gaps

JWT authentication and role-based permissions are deferred. Until they are added:

- The API allows anonymous access; do not expose it to the public internet.
- KYC fields are stored unencrypted in PostgreSQL; encrypt or hash them according to your compliance policy.
- Terminate TLS at an ingress or reverse proxy (see [DOCKER.md](../DOCKER.md)).
- Keep credentials in a secret manager rather than `.env`.

The planned role model (from `IMPLEMENTATION.md`) is Branch Staff, Branch Manager, Auditor, and System Admin.

## Monitoring

- `/api/v1/system/health/` reports database, ML service, and storage status; the Compose backend health check uses it.
- Watch for `FAILED` embedding statuses, search latency, upload failures, and Redis/Celery queue depth.
- Logs go to the console (`LOG_LEVEL`); use `docker compose logs` in Docker.

## Backups

Back up the PostgreSQL volume (`postgres_data`) and uploaded-media volume (`backend_media_data`) together; database records reference stored images. If using external object storage instead, back it up according to that provider's guidance. Embeddings can be regenerated with `index_pledge_images --all`.

## Legacy data

`customers.db` is the legacy Flask SQLite database. Import it with `import_legacy_sqlite`, verify the records, then archive or delete it, because it contains KYC data.
