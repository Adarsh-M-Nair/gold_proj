# Configuration

Django loads the repository-root `.env` automatically (`python-dotenv`); real environment variables take precedence. Docker Compose reads the same file. Never commit `.env`.

## Django

| Variable | Default | Description |
|---|---|---|
| `DJANGO_SECRET_KEY` | development-only value | Required in production; at least 50 characters when `DJANGO_DEBUG=false` |
| `DJANGO_DEBUG` | `true` | Use `false` outside local development |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1,testserver` | Comma-separated hostnames, no scheme or port |
| `DATABASE_URL` | none (required) | PostgreSQL URL |
| `DJANGO_SECURE_SSL_REDIRECT` | `true` when not debug | Set `true` behind a TLS-terminating proxy |
| `DJANGO_SECURE_HSTS_SECONDS` | `31536000` when not debug | HSTS lifetime |
| `DJANGO_SESSION_COOKIE_SECURE`, `DJANGO_CSRF_COOKIE_SECURE` | `true` when not debug | Secure cookies |
| `LOG_LEVEL` | `INFO` | Logging level |

## Throttling and cache

| Variable | Default |
|---|---|
| `API_ANON_RATE` | `120/hour` |
| `API_USER_RATE` | `1000/hour` |
| `API_UPLOAD_RATE` | `30/hour` |
| `API_MATCHING_RATE` | `20/hour` |
| `CACHE_URL` | unset; set to Redis in deployments so throttle counters are shared across processes |

## Celery and ML service

| Variable | Default | Description |
|---|---|---|
| `CELERY_BROKER_URL` | `redis://127.0.0.1:6379/0` | Redis broker |
| `CELERY_RESULT_BACKEND` | broker URL | Result backend |
| `ML_SERVICE_URL` | `http://127.0.0.1:8001` | ML service base URL |
| `EMBEDDING_MODEL_VERSION` | `resnet50-imagenet1k-v2` | ML service model version tag |

## Object storage

| Variable | Description |
|---|---|
| `OBJECT_STORAGE_BUCKET` | Private bucket name; empty means local media storage |
| `OBJECT_STORAGE_ENDPOINT_URL` | S3/MinIO endpoint used by the backend |
| `OBJECT_STORAGE_PUBLIC_ENDPOINT_URL` | Endpoint the browser uses for presigned uploads |
| `OBJECT_STORAGE_ACCESS_KEY`, `OBJECT_STORAGE_SECRET_KEY` | Credentials |
| `OBJECT_STORAGE_REGION` | Default `us-east-1` |
| `OBJECT_STORAGE_ADDRESSING_STYLE` | `path` for MinIO |

## Docker Compose only

| Variable | Description |
|---|---|
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | PostgreSQL container; password is required |
| `MINIO_ROOT_USER`, `MINIO_ROOT_PASSWORD` | MinIO credentials; password is required |
| `MINIO_PORT`, `MINIO_CONSOLE_PORT` | Host ports for MinIO (default 9000, 9001) |
| `MINIO_API_CORS_ALLOW_ORIGIN` | Allowed browser origin (default `http://localhost:8080`) |
| `FRONTEND_PORT` | Host port for the web app (default 8080) |

Compose assembles `DATABASE_URL` for containers from the `POSTGRES_*` variables, so use a URL-safe `POSTGRES_PASSWORD`.
