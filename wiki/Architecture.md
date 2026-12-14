# Architecture

## System diagram

```mermaid
flowchart LR
    Browser["React SPA<br/>(Nginx / Vite)"] -->|"/api/v1 (REST)"| Django["Django + DRF<br/>(Gunicorn)"]
    Browser -->|"presigned upload"| MinIO[("MinIO / S3<br/>private bucket")]
    Django --> PG[("PostgreSQL 16<br/>+ pgvector")]
    Django --> MinIO
    Django -->|"enqueue"| Redis[("Redis<br/>broker + cache")]
    Redis --> Celery["Celery worker"]
    Celery --> MinIO
    Celery --> PG
    Celery -->|"POST /pledge-images/embed"| ML["FastAPI ML service<br/>(ResNet-50)"]
    Django -->|"POST /pledge-images/match"| ML
    ML --> PG
```

## Services

| Service | Path | Responsibility |
|---|---|---|
| Frontend | `frontend/` | Screens, form validation, webcam capture, image previews, API calls. Nginx serves the build and proxies `/api/` to Django. |
| Backend | `backend/` | Customers, pledges, jewellery items/images, upload handling, image access tokens, matching orchestration, audit log, throttling, health check. |
| Celery worker | `backend/config/celery.py`, `backend/apps/jewellery/tasks.py` | Image validation, thumbnail creation, embedding requests. |
| ML service | `ml_service/` | Image validation, ResNet-50 feature extraction, vector storage and cosine nearest-neighbour search. |
| PostgreSQL | `pgvector/pgvector:pg16` | Relational data and embeddings (shared by Django and the ML service). |
| Redis | `redis:7` | Celery broker/result backend and shared throttle cache. |
| MinIO | `minio/minio` | Private S3-compatible bucket for original images and thumbnails. |

## Backend structure

```text
backend/
├── config/            settings, urls, celery, wsgi
└── apps/
    ├── customers/     Customer model
    ├── pledges/       Pledge model, API views, serializers, services,
    │                  image_storage, management commands
    ├── jewellery/     JewelleryItem/JewelleryImage models, Celery tasks, indexing
    └── audit/         AuditLog model and service
```

All API routes live in `apps/pledges/urls.py` under `/api/v1/`.

Management commands:

- `import_legacy_sqlite` imports the legacy Flask `customers.db`.
- `index_pledge_images` embeds pending or failed images (`--all` re-embeds everything).

## Frontend structure

```text
frontend/src/
├── app/           App shell and router
├── pages/         Dashboard, RegisterCustomer, PledgeRecords, PledgeDetail,
│                  JewelleryIdentification, MatchResults, NotFound
├── components/    layout, dashboard, customers, jewellery, common
├── services/      apiClient plus customer, pledge, image, matching, catalogue requests
├── hooks/         useWebcam, useImageUpload, useDebounce
├── types/         API payload types
└── utils/         formatting and image helpers
```

In development Vite proxies `/api` to `http://127.0.0.1:8000`; in Docker, Nginx does the same to the `backend` service.

## ML service structure

```text
ml_service/app/
├── main.py         FastAPI endpoints
├── embeddings.py   ResNet-50 embedder (normalised 2048-d vectors)
├── storage.py      pgvector tables, upsert, cosine search
├── reembed.py      Dataset indexing command
└── settings.py     Model version, upload limit, dataset path
```

Embeddings are stored as pgvector `halfvec(2048)` with a cosine HNSW index. Rows are keyed by `EMBEDDING_MODEL_VERSION`, so changing the model keeps old rows and indexes the replacements separately.

## Key design decisions

- **Separate ML service.** Heavy PyTorch dependencies and model loading stay out of the Django process; the service scales independently.
- **Asynchronous indexing.** Registration returns quickly; thumbnails and embeddings are produced by Celery after the transaction commits. Failures are marked `FAILED` and retried with `index_pledge_images`.
- **Private images.** Objects are never public. The API hands out short-lived signed access URLs rather than object keys.
- **Soft delete.** Deleting a pledge sets its status to `DELETED`; deleted pledges are excluded from lists and match results.
- **Vector search in PostgreSQL.** One database holds relational data and embeddings, removing the in-memory NumPy file of the prototype.
- **Local fallback.** Without an object-storage bucket, Django uses local media storage and proxies uploads (development only).

## Matching pipeline

```mermaid
sequenceDiagram
    participant UI as React
    participant API as Django
    participant ML as ML service
    participant DB as PostgreSQL

    UI->>API: POST /matching/search/ (image, top_k)
    API->>ML: POST /pledge-images/match
    ML->>ML: ResNet-50 embedding
    ML->>DB: cosine nearest-neighbour query
    DB-->>ML: image ids + similarity
    ML-->>API: matches
    API->>DB: load pledges, customers, items (exclude deleted)
    API-->>UI: ranked pledge matches (masked Aadhaar)
```

Cosine similarity between query embedding $q$ and stored embedding $d$:

$$\text{similarity} = \frac{q \cdot d}{\lVert q \rVert \, \lVert d \rVert}$$

Django requests more candidates than `top_k`, groups images by pledge, keeps each pledge's best image, and returns the top `top_k` pledges.
