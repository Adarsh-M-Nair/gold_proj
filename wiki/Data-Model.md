# Data Model

Primary keys are UUIDs. Django owns the relational tables; the ML service creates its embedding tables on startup.

```mermaid
erDiagram
    CUSTOMER ||--o{ PLEDGE : has
    PLEDGE ||--o{ JEWELLERY_ITEM : contains
    JEWELLERY_ITEM ||--o{ JEWELLERY_IMAGE : has
    PLEDGE ||--o{ JEWELLERY_IMAGE : "denormalised link"
    JEWELLERY_IMAGE ||--o| PLEDGE_IMAGE_EMBEDDING : embedded_as
```

## Customer

| Field | Notes |
|---|---|
| `full_name` | Required |
| `phone_number` | Indexed, max 15 chars |
| `aadhaar_number` | Searchable; returned masked (`XXXX XXXX 1234`) |
| `status` | `ACTIVE`, `INACTIVE`, `DELETED` |
| `created_at`, `updated_at` | Timestamps |

## Pledge

| Field | Notes |
|---|---|
| `pledge_code` | Unique, `GS-<YYYY>-<sequence>`, generated from `PledgeCodeSequence` per year |
| `customer` | FK, `PROTECT` |
| `branch_id` | Optional UUID |
| `pledge_date` | Defaults to today |
| `status` | `ACTIVE`, `CLOSED`, `RE_PLEDGED`, `DELETED`, `FLAGGED` |
| `total_weight_grams`, `estimated_value` | Optional |

## JewelleryItem

`pledge` (FK), `category`, `description`, `weight_grams`, `purity`, `status` (`ACTIVE`, `RETURNED`, `FLAGGED`).

## JewelleryImage

| Field | Notes |
|---|---|
| `jewellery_item`, `pledge` | FKs |
| `object_key` | Storage key of the original |
| `thumbnail_object_key` | 512 px WebP thumbnail |
| `content_type`, `file_size_bytes`, `checksum_sha256` | Verified at registration |
| `capture_source` | `WEBCAM`, `UPLOAD` |
| `image_type` | `FRONT`, `BACK`, `SIDE`, `CLOSEUP`, `OTHER` |
| `embedding_status` | `PENDING`, `PROCESSING`, `COMPLETED`, `FAILED` |

## AuditLog

`actor` (nullable user), `action`, `resource_type`, `resource_id`, `ip_address`, `metadata` (JSON), `created_at`. Metadata deliberately excludes search terms and KYC values. Records are read-only in Django admin.

## ML-service tables

| Table | Content |
|---|---|
| `jewellery_embeddings` | Reference catalogue items (from `Dataset/`) keyed by category, item id, and model version |
| `pledge_image_embeddings` | One embedding per `JewelleryImage` id and model version |

Both store `halfvec(2048)` values with a cosine HNSW index. The `vector` extension must be available in the database.
