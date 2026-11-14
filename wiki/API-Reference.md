# API Reference

Base URL: `/api/v1/` (Django). All endpoints currently allow anonymous access.

## Django API

### System

| Method | Path | Description |
|---|---|---|
| GET | `/system/health/` | Returns `status`, `database`, `ml_service` (`ONLINE`/`OFFLINE`) and `object_storage` (`CONFIGURED`/`LOCAL`). HTTP 503 if the database is offline. |

### Pledges

| Method | Path | Description |
|---|---|---|
| GET | `/pledges/` | List pledges, newest first. Deleted pledges are hidden unless `status=DELETED`. |
| GET | `/pledges/<uuid>/` | Pledge detail with customer summary, items and images. |
| DELETE | `/pledges/<uuid>/` | Soft delete (sets status `DELETED`); returns 204. |

Query parameters for the list:

| Parameter | Description |
|---|---|
| `search` | Matches customer name, phone, Aadhaar digits, or pledge code (case-insensitive substring) |
| `status` | `ACTIVE`, `CLOSED`, `RE_PLEDGED`, `DELETED`, `FLAGGED` |
| `page`, `page_size` | Pagination; default size 10, maximum 100 |

Aadhaar numbers are searchable but only ever returned masked.

### Uploads and images

| Method | Path | Description |
|---|---|---|
| POST | `/uploads/presign/` | JSON `filename`, `content_type`, `file_size_bytes`; returns a presigned upload request. Throttled by `API_UPLOAD_RATE`. |
| POST | `/uploads/` | Multipart field `image` (up to 10 MB). Development fallback that stores the file through Django and returns `object_key`, `url`, `content_type`, `file_size_bytes`, `checksum_sha256`. Throttled by `API_UPLOAD_RATE`. |
| GET | `/images/access/<signed-token>/` | Streams a private image. Tokens expire after 5 minutes. |

### Onboarding

`POST /onboarding/register-customer/` creates the customer, pledge, jewellery item, and image records in one transaction and returns the pledge detail (201).

```json
{
  "customer": {
    "full_name": "Asha Nair",
    "phone_number": "9876543210",
    "aadhaar_number": "123456789012"
  },
  "pledge": { "total_weight_grams": 12.45, "estimated_value": 85000 },
  "jewellery_item": { "category": "CHAIN", "description": "Gold chain", "purity": "22K" },
  "images": [
    {
      "object_key": "<key returned by the upload step>",
      "content_type": "image/jpeg",
      "file_size_bytes": 842133,
      "checksum_sha256": "<sha256 hex>",
      "capture_source": "WEBCAM",
      "image_type": "FRONT"
    }
  ]
}
```

The server verifies the uploaded bytes, size, actual image type, and SHA-256 checksum before creating records. See `OnboardingSerializer` in `backend/apps/pledges/serializers.py` for exact validation rules.

### Matching

`POST /matching/search/` (multipart): `image` (required, up to 10 MB) and optional `top_k` (1 to 50, default 5). Throttled by `API_MATCHING_RATE`.

Response:

```json
{
  "model_version": "resnet50-imagenet1k-v2",
  "search_id": "<uuid>",
  "status": "COMPLETED",
  "matches": [
    {
      "result_id": "<uuid>",
      "rank": 1,
      "similarity_score": 0.93,
      "pledge_uuid": "<uuid>",
      "pledge_id": "GS-2026-0008",
      "pledge_status": "ACTIVE",
      "registered_at": "2026-10-22T21:54:28+00:00",
      "customer_name": "Asha Nair",
      "phone_number": "9876543210",
      "masked_aadhaar": "XXXX XXXX 9012",
      "jewellery_category": "CHAIN",
      "jewellery_description": "Gold chain",
      "purity": "22K",
      "stored_image_url": "<short-lived URL>",
      "images": [{ "id": "<uuid>", "url": "<short-lived URL>" }]
    }
  ]
}
```

Each pledge appears at most once, ranked by its best-matching image. Searches are not stored; `search_id` identifies the response only. Errors: 400 invalid input, 503 ML service unreachable, 502 invalid ML response.

### Reference catalogue

| Method | Path | Description |
|---|---|---|
| GET | `/catalogue/<category>/<item_id>/` | Reference item details and image gallery from `Dataset/` |
| GET | `/catalogue/<category>/<item_id>/images/<filename>` | A reference image |

## ML service (port 8001)

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Readiness and active `model_version` |
| POST | `/embed` | Multipart `image`; returns the normalised embedding. With both `category` and `item_id` it also upserts the catalogue embedding. |
| POST | `/match?top_k=5` | Nearest reference catalogue items (`top_k` 1 to 50) |
| POST | `/pledge-images/embed` | Multipart `image` and `image_id` (a `JewelleryImage` id); upserts the pledge-image embedding |
| POST | `/pledge-images/match?top_k=20` | Nearest pledge images as `image_id` and `similarity_score` pairs (`top_k` up to 200) |

Image uploads to the ML service are limited to 10 MB. Invalid images return 400; oversized images return 413.

## Error handling and throttling

DRF returns validation errors as JSON field messages. Exceeded rate limits return HTTP 429. Default rates: anonymous 120/hour, uploads 30/hour, matching 20/hour; see [Configuration](Configuration.md).
