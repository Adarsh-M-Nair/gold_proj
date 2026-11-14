# GoldSafe Wiki

GoldSafe (Mythic Finance AI) is a pledge-management and jewellery-identification system for gold-loan branches. This wiki is the reference for developers and operators.

## Contents

| Page | Description |
|---|---|
| [Project Overview](Project-Overview.md) | Purpose, features, user flows, and technology stack |
| [Architecture](Architecture.md) | Services, data flow, storage, and design decisions |
| [Data Model](Data-Model.md) | Database tables, relationships, and vector storage |
| [Running the Frontend](Running-the-Frontend.md) | Install, develop, test, and build the React app |
| [Running the Backend](Running-the-Backend.md) | Django API, Celery worker, PostgreSQL, Redis, and MinIO |
| [Running the ML Service](Running-the-ML-Service.md) | FastAPI embedding service and dataset indexing |
| [Running with Docker](Running-with-Docker.md) | Full stack with Docker Compose |
| [API Reference](API-Reference.md) | Django and ML-service endpoints |
| [Configuration](Configuration.md) | Environment variables |
| [Security and Operations](Security-and-Operations.md) | Data protection, auditing, throttling, and known gaps |

## Repository layout

```text
gold_proj/
├── backend/        Django + DRF API, Celery tasks, audit log
├── frontend/       React 18 + TypeScript SPA (Vite), served by Nginx in Docker
├── ml_service/     FastAPI service: ResNet-50 embeddings + pgvector search
├── Dataset/        Reference jewellery images (Bangle, Earing, Necklace, Ring)
├── compose.yaml    Full-stack Docker Compose definition
├── .env.example    Environment template
├── DOCKER.md       Detailed Docker hosting guide
├── IMPLEMENTATION.md  Original architecture/implementation plan
├── customers.db    Legacy Flask SQLite data (migration source only)
└── requirements.txt   Python dependencies for backend and ML service
```

## Quick start

1. Copy `.env.example` to `.env` and replace the credentials.
2. Run `docker compose up --build` from the repository root.
3. Open `http://localhost:8080`.

For local development without Docker, see the frontend, backend, and ML service pages.
