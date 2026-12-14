# Running the Backend

The backend is a Django 5 + Django REST Framework API in `backend/`, with a Celery worker for background processing.

## Prerequisites

- Python 3.11
- PostgreSQL 16 with the pgvector extension. Django requires `DATABASE_URL`; there is no SQLite fallback.
- Redis (Celery broker and shared throttle cache)
- Optional: MinIO or S3-compatible storage. Without it, Django stores files in local media storage.
- The ML service for matching and embeddings (see [Running the ML Service](Running-the-ML-Service.md))

## 1. Start infrastructure

The simplest option is to start only the infrastructure from Compose:

```powershell
docker compose up -d postgres redis minio minio-init
```

Compose does not publish PostgreSQL or Redis to the host. For local development, run them as standalone containers with published ports instead:

```powershell
docker run -d --name goldsafe-postgres -e POSTGRES_DB=goldsafe -e POSTGRES_USER=goldsafe -e POSTGRES_PASSWORD=<password> -p 127.0.0.1:5432:5432 pgvector/pgvector:pg16
docker run -d --name goldsafe-redis -p 127.0.0.1:6379:6379 redis:7-alpine
```

## 2. Configure `.env`

Copy `.env.example` to `.env` in the repository root and replace the placeholder credentials. Django loads this file automatically; existing environment variables take precedence.

```dotenv
DATABASE_URL=postgresql://goldsafe:<password>@127.0.0.1:5432/goldsafe
DJANGO_DEBUG=true
```

URL-encode special characters in the username and password. See [Configuration](Configuration.md) for all variables.

## 3. Install dependencies

From the repository root:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
py -3.11 -m pip install -r requirements.txt
```

If PowerShell blocks the activation script, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` first.

## 4. Migrate and run

```powershell
py -3.11 backend/manage.py migrate
py -3.11 backend/manage.py runserver
```

The API is available at `http://127.0.0.1:8000/api/v1/`. Check `http://127.0.0.1:8000/api/v1/system/health/` for database, ML-service, and storage status.

Optionally create an admin user to view audit records in Django admin (`/admin/`):

```powershell
py -3.11 backend/manage.py createsuperuser
```

## 5. Start the Celery worker

In a second terminal, from `backend`:

```powershell
cd backend
py -3.11 -m celery -A config worker --loglevel=info
```

On Windows, the default prefork pool is unreliable; if tasks do not run, add `--pool=solo`. Restart the Django server and the worker after changing `.env`.

The worker validates uploaded images, creates thumbnails, and calls the ML service to embed each pledge image.

## 6. Run the tests

```powershell
py -3.11 backend/manage.py test apps.pledges
```

Tests need the configured PostgreSQL database to be reachable (Django creates a temporary test database).

## Management commands

| Command | Purpose |
|---|---|
| `python manage.py index_pledge_images` | Embed `PENDING` and `FAILED` images |
| `python manage.py index_pledge_images --all` | Re-embed all images (for example after changing `EMBEDDING_MODEL_VERSION`) |
| `python manage.py import_legacy_sqlite [--source PATH]` | Import records from the legacy Flask `customers.db`; skips pledge codes already imported |

`--source` must point to a database with the legacy Flask schema, not `backend/db.sqlite3`.

## Object storage

Set these to use a private S3-compatible bucket:

```dotenv
OBJECT_STORAGE_BUCKET=goldsafe-private
OBJECT_STORAGE_ENDPOINT_URL=http://127.0.0.1:9000
OBJECT_STORAGE_ACCESS_KEY=<minio user>
OBJECT_STORAGE_SECRET_KEY=<minio password>
OBJECT_STORAGE_REGION=us-east-1
OBJECT_STORAGE_ADDRESSING_STYLE=path
```

Keep anonymous bucket access disabled. For direct browser uploads, configure bucket CORS to allow the frontend origin and `POST`.

## Troubleshooting

| Symptom | Fix |
|---|---|
| Error about missing `DATABASE_URL` | Set it in the root `.env` or the environment |
| Images stay `PENDING` | Start the Celery worker and Redis |
| Images become `FAILED` | Check that the ML service is running, then run `index_pledge_images` |
| Matching returns an error | Verify `ML_SERVICE_URL` and `/api/v1/system/health/` |
| HTTP 429 | API throttle reached; adjust the `API_*_RATE` variables |
