# Policy Management API

## Purpose

Manage the full lifecycle of airline policy documents — upload, list, retrieve metadata, update, delete, activate, and archive. Each policy has a unique `policy_code + version` constraint, a category, and a lifecycle status (active / inactive / archived).

## Endpoints

| Method | Path | Summary |
|--------|------|---------|
| `POST` | `/api/v1/policies` | Upload a new policy document |
| `GET` | `/api/v1/policies` | List all policies |
| `GET` | `/api/v1/policies/{policy_id}` | Get policy metadata |
| `PUT` | `/api/v1/policies/{policy_id}` | Update policy metadata |
| `DELETE` | `/api/v1/policies/{policy_id}` | Delete a policy |
| `PATCH` | `/api/v1/policies/{policy_id}/activate` | Activate a policy |
| `PATCH` | `/api/v1/policies/{policy_id}/archive` | Archive a policy |

---

## POST /api/v1/policies

Upload a new policy document via multipart/form-data. The maximum allowed file size is configured via `policy_max_upload_mb` (default: 25 MB).

**Request (`multipart/form-data`):**

| Field | Type | Description |
|-------|------|-------------|
| `file` | `file` | The policy document file (PDF, DOCX, etc.) |
| `policy_code` | `string` | Unique policy identifier (e.g. `REF-FLEX-2026`) |
| `title` | `string` | Policy title |
| `category` | `string` | One of: `refund`, `cancellation`, `baggage`, `travel`, `general`, `other` |
| `version` | `string` | Version string (e.g. `2.1`) |
| `effective_date` | `string` | ISO 8601 datetime when the policy takes effect |
| `uploaded_by` | `string` | Name or ID of the uploader |
| `description` | `string?` | Optional description |
| `notes` | `string?` | Optional notes |

```
Content-Type: multipart/form-data; boundary=----WebKitFormBoundary

------WebKitFormBoundary
Content-Disposition: form-data; name="file"; filename="refund_policy_v2.pdf"
Content-Type: application/pdf

[ binary file data ]
------WebKitFormBoundary
Content-Disposition: form-data; name="policy_code"

REF-FLEX-2026
------WebKitFormBoundary
Content-Disposition: form-data; name="title"

Flexible Refund Policy 2026
------WebKitFormBoundary
Content-Disposition: form-data; name="category"

refund
------WebKitFormBoundary
Content-Disposition: form-data; name="version"

2.1
------WebKitFormBoundary
Content-Disposition: form-data; name="effective_date"

2026-01-01T00:00:00Z
------WebKitFormBoundary
Content-Disposition: form-data; name="uploaded_by"

admin@aeroassist.com
------WebKitFormBoundary
Content-Disposition: form-data; name="description"

Revised refund policy applicable to all economy flexible fare bookings
------WebKitFormBoundary
Content-Disposition: form-data; name="notes"

Supersedes version 2.0 effective from Jan 1, 2026
------WebKitFormBoundary--
```

**Response `201 Created`:**

```json
{
  "success": true,
  "message": "Policy uploaded successfully.",
  "data": {
    "id": 5,
    "policy_code": "REF-FLEX-2026",
    "title": "Flexible Refund Policy 2026",
    "category": "refund",
    "version": "2.1",
    "description": "Revised refund policy applicable to all economy flexible fare bookings",
    "effective_date": "2026-01-01T00:00:00Z",
    "uploaded_at": "2026-07-10T10:00:00Z",
    "uploaded_by": "admin@aeroassist.com",
    "original_filename": "refund_policy_v2.pdf",
    "stored_filename": "f6e5d4c3b2a1_refund_policy_v2.pdf",
    "mime_type": "application/pdf",
    "file_size": 524288,
    "sha256_hash": "a7ffc6f8bf1ed76651c14756a061d662f580ff4de43b49fa82d80a4b80f8434a",
    "status": "active",
    "notes": "Supersedes version 2.0 effective from Jan 1, 2026"
  }
}
```

**Response `413 Payload Too Large`:**

```json
{
  "success": false,
  "error_code": "HTTP_ERROR",
  "message": "File exceeds 25 MB limit.",
  "details": {
    "status_code": 413
  }
}
```

---

## GET /api/v1/policies

Lists all policies with full metadata including knowledge base and embedding status.

**Response `200 OK`:**

```json
{
  "success": true,
  "message": "Policies retrieved successfully.",
  "data": {
    "items": [
      {
        "id": 5,
        "policy_code": "REF-FLEX-2026",
        "title": "Flexible Refund Policy 2026",
        "category": "refund",
        "version": "2.1",
        "description": "Revised refund policy applicable to all economy flexible fare bookings",
        "effective_date": "2026-01-01T00:00:00Z",
        "uploaded_at": "2026-07-10T10:00:00Z",
        "uploaded_by": "admin@aeroassist.com",
        "original_filename": "refund_policy_v2.pdf",
        "stored_filename": "f6e5d4c3b2a1_refund_policy_v2.pdf",
        "storage_path": "uploads/policies/f6e5d4c3b2a1_refund_policy_v2.pdf",
        "mime_type": "application/pdf",
        "file_size": 524288,
        "sha256_hash": "a7ffc6f8bf1ed76651c14756a061d662f580ff4de43b49fa82d80a4b80f8434a",
        "status": "active",
        "notes": "Supersedes version 2.0 effective from Jan 1, 2026",
        "knowledge_base_status": "indexed",
        "chunk_count": 24,
        "embedding_status": "completed",
        "last_indexed_at": "2026-07-10T10:05:00Z"
      }
    ],
    "total": 1
  }
}
```

---

## GET /api/v1/policies/{policy_id}

Returns metadata for a single policy document.

**Response `200 OK`:**

```json
{
  "success": true,
  "message": "Policy metadata retrieved successfully.",
  "data": {
    "id": 5,
    "policy_code": "REF-FLEX-2026",
    "title": "Flexible Refund Policy 2026",
    "category": "refund",
    "version": "2.1",
    "description": "Revised refund policy applicable to all economy flexible fare bookings",
    "effective_date": "2026-01-01T00:00:00Z",
    "uploaded_at": "2026-07-10T10:00:00Z",
    "uploaded_by": "admin@aeroassist.com",
    "original_filename": "refund_policy_v2.pdf",
    "stored_filename": "f6e5d4c3b2a1_refund_policy_v2.pdf",
    "storage_path": "uploads/policies/f6e5d4c3b2a1_refund_policy_v2.pdf",
    "mime_type": "application/pdf",
    "file_size": 524288,
    "sha256_hash": "a7ffc6f8bf1ed76651c14756a061d662f580ff4de43b49fa82d80a4b80f8434a",
    "status": "active",
    "notes": "Supersedes version 2.0 effective from Jan 1, 2026",
    "knowledge_base_status": "indexed",
    "chunk_count": 24,
    "embedding_status": "completed",
    "last_indexed_at": "2026-07-10T10:05:00Z"
  }
}
```

**Response `404 Not Found`:**

```json
{
  "success": false,
  "error_code": "APPLICATION_ERROR",
  "message": "Policy with ID 999 not found.",
  "details": {}
}
```

---

## PUT /api/v1/policies/{policy_id}

Updates policy metadata (title, description, category, notes). Only provided fields are updated.

**Request body (`application/json`):**

```json
{
  "title": "Flexible Refund Policy 2026 (Updated)",
  "description": "Revised refund policy with updated cancellation timelines",
  "category": "cancellation",
  "notes": "Updated description to reflect new cancellation rules"
}
```

**Response `200 OK`:**

```json
{
  "success": true,
  "message": "Policy metadata updated successfully.",
  "data": {
    "id": 5,
    "policy_code": "REF-FLEX-2026",
    "title": "Flexible Refund Policy 2026 (Updated)",
    "category": "cancellation",
    "version": "2.1",
    "description": "Revised refund policy with updated cancellation timelines",
    "effective_date": "2026-01-01T00:00:00Z",
    "uploaded_at": "2026-07-10T10:00:00Z",
    "uploaded_by": "admin@aeroassist.com",
    "original_filename": "refund_policy_v2.pdf",
    "stored_filename": "f6e5d4c3b2a1_refund_policy_v2.pdf",
    "storage_path": "uploads/policies/f6e5d4c3b2a1_refund_policy_v2.pdf",
    "mime_type": "application/pdf",
    "file_size": 524288,
    "sha256_hash": "a7ffc6f8bf1ed76651c14756a061d662f580ff4de43b49fa82d80a4b80f8434a",
    "status": "active",
    "notes": "Updated description to reflect new cancellation rules",
    "knowledge_base_status": "indexed",
    "chunk_count": 24,
    "embedding_status": "completed",
    "last_indexed_at": "2026-07-10T10:05:00Z"
  }
}
```

---

## DELETE /api/v1/policies/{policy_id}

Deletes a policy document and all associated chunks and embeddings.

**Response `200 OK`:**

```json
{
  "success": true,
  "message": "Policy deleted successfully.",
  "data": null
}
```

---

## PATCH /api/v1/policies/{policy_id}/activate

Sets a policy's status to `active`.

**Response `200 OK`:**

```json
{
  "success": true,
  "message": "Policy activated successfully.",
  "data": {
    "id": 5,
    "policy_code": "REF-FLEX-2026",
    "title": "Flexible Refund Policy 2026",
    "category": "refund",
    "version": "2.1",
    "description": "Revised refund policy applicable to all economy flexible fare bookings",
    "effective_date": "2026-01-01T00:00:00Z",
    "uploaded_at": "2026-07-10T10:00:00Z",
    "uploaded_by": "admin@aeroassist.com",
    "original_filename": "refund_policy_v2.pdf",
    "stored_filename": "f6e5d4c3b2a1_refund_policy_v2.pdf",
    "storage_path": "uploads/policies/f6e5d4c3b2a1_refund_policy_v2.pdf",
    "mime_type": "application/pdf",
    "file_size": 524288,
    "sha256_hash": "a7ffc6f8bf1ed76651c14756a061d662f580ff4de43b49fa82d80a4b80f8434a",
    "status": "active",
    "notes": "Supersedes version 2.0 effective from Jan 1, 2026",
    "knowledge_base_status": "indexed",
    "chunk_count": 24,
    "embedding_status": "completed",
    "last_indexed_at": "2026-07-10T10:05:00Z"
  }
}
```

---

## PATCH /api/v1/policies/{policy_id}/archive

Sets a policy's status to `archived`.

**Response `200 OK`:**

```json
{
  "success": true,
  "message": "Policy archived successfully.",
  "data": {
    "id": 5,
    "policy_code": "REF-FLEX-2026",
    "title": "Flexible Refund Policy 2026",
    "category": "refund",
    "version": "2.1",
    "description": "Revised refund policy applicable to all economy flexible fare bookings",
    "effective_date": "2026-01-01T00:00:00Z",
    "uploaded_at": "2026-07-10T10:00:00Z",
    "uploaded_by": "admin@aeroassist.com",
    "original_filename": "refund_policy_v2.pdf",
    "stored_filename": "f6e5d4c3b2a1_refund_policy_v2.pdf",
    "storage_path": "uploads/policies/f6e5d4c3b2a1_refund_policy_v2.pdf",
    "mime_type": "application/pdf",
    "file_size": 524288,
    "sha256_hash": "a7ffc6f8bf1ed76651c14756a061d662f580ff4de43b49fa82d80a4b80f8434a",
    "status": "archived",
    "notes": "Supersedes version 2.0 effective from Jan 1, 2026",
    "knowledge_base_status": "indexed",
    "chunk_count": 24,
    "embedding_status": "completed",
    "last_indexed_at": "2026-07-10T10:05:00Z"
  }
}
```

---

## Error Responses

| HTTP Status | error_code | Typical Cause |
|-------------|------------|---------------|
| `400` | `APPLICATION_ERROR` | Policy not found / business rule violation |
| `413` | `HTTP_ERROR` | Uploaded file exceeds `policy_max_upload_mb` (default 25 MB) |
| `422` | `VALIDATION_ERROR` | Invalid category value, missing required fields |
| `500` | `DATABASE_ERROR` | Database operation failure |

## Business Rules

- **Policy categories**: `refund`, `cancellation`, `baggage`, `travel`, `general`, `other`.
- **Policy statuses**: `active`, `inactive`, `archived`. Only `active` policies are considered during retrieval and eligibility assessment.
- **Unique constraint**: The combination of `policy_code + version` must be unique. Uploading a duplicate will fail.
- **Activate/Archive** are idempotent — calling activate on an already-active policy returns success.
- **Maximum upload size** is configurable via `POLICY_MAX_UPLOAD_MB` env var (default 25 MB).
- Policies can have associated **knowledge base chunks** and **embeddings** that are managed through the Knowledge and Embedding APIs.
