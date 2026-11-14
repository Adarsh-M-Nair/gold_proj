# Running the ML Service

The ML service (`ml_service/`) is a FastAPI application that creates normalised 2048-dimensional ResNet-50 embeddings and performs cosine nearest-neighbour search in PostgreSQL/pgvector. It runs independently of Django.

## Prerequisites

- Python 3.11 with the root `requirements.txt` installed (includes PyTorch and torchvision)
- PostgreSQL with the pgvector extension, using the same database as Django
- Network access on the first request, to download the pretrained ResNet-50 ImageNet V2 weights through torchvision

## Start

From the repository root:

```powershell
$env:DATABASE_URL = "postgresql://goldsafe:<password>@127.0.0.1:5432/goldsafe"
uvicorn ml_service.app.main:app --host 127.0.0.1 --port 8001
```

On startup the service creates its embedding tables and the cosine HNSW index. The database user must be allowed to create the `vector` extension, or an administrator must install it beforehand.

Verify:

```powershell
Invoke-RestMethod http://127.0.0.1:8001/health
```

Django reaches the service through `ML_SERVICE_URL` (default `http://127.0.0.1:8001`).

## Index the reference dataset

`Dataset/` contains reference images for rings, bangles, earrings, and necklaces. Index them once, and again after changing the model version:

```powershell
python -m ml_service.app.reembed
python -m ml_service.app.reembed --dataset "C:\path\to\Dataset"
```

Each dataset item is stored as the normalised mean of the embeddings of its valid JPG, PNG, and WEBP images.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `DATABASE_URL` | none (required) | PostgreSQL connection |
| `EMBEDDING_MODEL_VERSION` | `resnet50-imagenet1k-v2` | Versions embeddings; a change retains old rows and indexes new ones separately |

Uploads are limited to 10 MB.

## Endpoints

See [API Reference](API-Reference.md#ml-service-port-8001).

## Tests

```powershell
python -m unittest ml_service.tests
```

## Troubleshooting

| Symptom | Fix |
|---|---|
| Startup fails creating the `vector` extension | Use the `pgvector/pgvector:pg16` image or have an administrator run `CREATE EXTENSION vector` |
| First request is slow | The model weights are downloaded and loaded on first use |
| 400 response from `/embed` | The file is empty or not a valid image |
| 413 response | The image exceeds 10 MB |
