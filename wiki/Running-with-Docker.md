# Running with Docker

Docker Compose runs the full stack. This page summarises the steps; [DOCKER.md](../DOCKER.md) has the complete hosting guide, including LAN access and public HTTPS with Caddy.

## Services

| Service | Role | Published port |
|---|---|---|
| `postgres` | PostgreSQL 16 + pgvector | none |
| `redis` | Celery broker and cache | none |
| `minio` | Object storage | `127.0.0.1:9000` (API), `127.0.0.1:9001` (console) |
| `minio-init` | One-shot job creating the bucket | none |
| `backend` | Django via Gunicorn; runs migrations on start | none |
| `celery-worker` | Background image processing | none |
| `ml-service` | FastAPI embedding service | none |
| `frontend` | Nginx serving the SPA and proxying `/api/` | `8080` |

`Dataset/` is mounted read-only into the backend and worker.

## Steps

1. Install Docker Desktop (or Docker Engine with the Compose plugin).
2. Create `.env`:

   ```powershell
   Copy-Item .env.example .env
   ```

3. Replace the sample secrets. `DJANGO_SECRET_KEY` (at least 50 characters), `POSTGRES_PASSWORD`, and `MINIO_ROOT_PASSWORD` are mandatory. Use a URL-safe `POSTGRES_PASSWORD`.

   ```powershell
   py -c "import secrets; print(secrets.token_urlsafe(48))"
   ```

4. Validate and start:

   ```powershell
   docker compose config --quiet
   docker compose up --build -d
   docker compose ps
   ```

5. Open `http://localhost:8080`.

## Index the reference dataset

The reference catalogue is not indexed automatically. Run the re-embed command in the ML container after the stack is healthy:

```powershell
docker compose exec ml-service python -m ml_service.app.reembed --dataset /app/Dataset
```

The ML service does not mount `Dataset/` by default; add `- ./Dataset:/app/Dataset:ro` to its `volumes` in `compose.yaml` if you need this command.

## Common operations

```powershell
docker compose logs --follow backend
docker compose logs --follow ml-service
docker compose exec backend python manage.py createsuperuser
docker compose exec backend python manage.py index_pledge_images
docker compose down            # stop, keep data
docker compose down -v         # stop and delete all volumes (destroys data)
```

## Data persistence

PostgreSQL, Redis, and MinIO data live in the named volumes `postgres_data`, `redis_data`, and `minio_data`.

## LAN and public access

- LAN: set `DJANGO_ALLOWED_HOSTS` to include the host's IP and open TCP 8080 for the trusted network only.
- Public: terminate TLS at a reverse proxy, set `DJANGO_SECURE_SSL_REDIRECT=true`, `DJANGO_SECURE_HSTS_SECONDS=31536000`, `DJANGO_SESSION_COOKIE_SECURE=true`, and `DJANGO_CSRF_COOKIE_SECURE=true`. Do not expose the API publicly until authentication is added; see [Security and Operations](Security-and-Operations.md).
