# Project Overview

## Purpose

Gold-loan branches accept jewellery as collateral. GoldSafe helps staff to:

- Register customers (KYC) together with photographs of the pledged ornament.
- Keep a searchable record of pledges.
- Identify whether a presented ornament has already been pledged, by comparing its photograph with all stored pledge images using deep-learning image similarity.

GoldSafe replaces an earlier Flask prototype (Jinja templates, SQLite, NumPy similarity search) with a modular service-based architecture.

## Features

| Area | Capability |
|---|---|
| Dashboard (`/`) | Total pledges, recent pledges, system status, search |
| Register Customer (`/register`) | Name, phone, Aadhaar, multi-angle ornament photos by webcam (with zoom) or file upload |
| Pledge Records (`/pledges`) | Paginated, searchable table (name, phone, Aadhaar, pledge code); soft delete with confirmation |
| Pledge Detail (`/pledges/:id`) | Customer details, masked Aadhaar, jewellery items and images |
| Vision Match Engine (`/identify`) | Upload or capture an image and find visually similar pledged items |
| Match Results (`/identify/results/:searchId`) | Ranked matches with similarity score, customer and pledge details |

## Core workflows

### Registration

1. Staff enters KYC details and adds photos.
2. The browser requests a presigned upload URL and uploads each image to object storage (or to the Django upload fallback in local development).
3. The browser submits one onboarding request; Django creates the customer, pledge (`GS-YYYY-NNNN`), jewellery item, and image records in a single transaction.
4. After commit, a Celery task validates the stored image, creates a 512 px WebP thumbnail, and asks the ML service to embed the image.
5. The image's `embedding_status` becomes `COMPLETED` or `FAILED`.

### Identification

1. Staff uploads or captures a query image.
2. Django forwards it to the ML service, which embeds it and returns the nearest stored pledge images by cosine similarity.
3. Django groups the images by pledge, drops deleted pledges, and returns ranked pledge matches with masked KYC data.

## Technology stack

| Layer | Technology |
|---|---|
| Frontend | React 18, TypeScript, Vite, React Router, lucide-react |
| Backend API | Django 5, Django REST Framework, Gunicorn |
| Background jobs | Celery with Redis |
| ML service | FastAPI, Uvicorn, PyTorch / torchvision ResNet-50 |
| Database | PostgreSQL 16 with pgvector |
| Object storage | MinIO (local) or S3-compatible storage (production) |
| Packaging | Docker Compose, Nginx |

## Status

- Implemented: onboarding, pledge records, soft delete, private image access, async thumbnails/embeddings, similarity search, audit log, API throttling, Docker deployment.
- Deferred: JWT authentication and role-based access. The API is currently anonymous; see [Security and Operations](Security-and-Operations.md).
