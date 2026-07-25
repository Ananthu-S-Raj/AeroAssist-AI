# Document Management API

## Purpose

Manage supporting documents attached to a refund request. Supports uploading (multipart form), listing, retrieving metadata, and deleting documents. Documents are validated for file size and stored with SHA-256 hashing.

## Endpoints

| Method | Path | Summary |
|--------|------|---------|
| `POST` | `/api/v1/refunds/{refund_id}/documents` | Upload a document to a refund request |
| `GET` | `/api/v1/refunds/{refund_id}/documents` | List all documents for a refund request |
| `GET` | `/api/v1/refunds/{refund_id}/documents/{document_id}` | Get document metadata |
| `DELETE` | `/api/v1/refunds/{refund_id}/documents/{document_id}` | Delete a document |

---

## POST /api/v1/refunds/{refund_id}/documents

Upload a document as multipart/form-data. The maximum allowed file size is configured via `document_max_upload_mb` (default: 10 MB).

**Request (`multipart/form-data`):**

| Field | Type | Description |
|-------|------|-------------|
| `file` | `file` | The document file to upload |
| `document_type` | `string` | One of: `ticket`, `payment_proof`, `passport`, `medical_certificate`, `other` |
| `uploaded_by` | `string` | Name or ID of the uploader |
| `notes` | `string?` | Optional notes about the document |

```
Content-Type: multipart/form-data; boundary=----WebKitFormBoundary

------WebKitFormBoundary
Content-Disposition: form-data; name="file"; filename="boarding_pass.pdf"
Content-Type: application/pdf

[ binary file data ]
------WebKitFormBoundary
Content-Disposition: form-data; name="document_type"

ticket
------WebKitFormBoundary
Content-Disposition: form-data; name="uploaded_by"

rajesh.kumar@example.com
------WebKitFormBoundary
Content-Disposition: form-data; name="notes"

Boarding pass for DEL-BOM sector on 15-Jul-2026
------WebKitFormBoundary--
```

**Response `201 Created`:**

```json
{
  "success": true,
  "message": "Document uploaded successfully.",
  "data": {
    "id": 10,
    "refund_request_id": 1,
    "document_type": "ticket",
    "original_filename": "boarding_pass.pdf",
    "stored_filename": "a1b2c3d4e5f6_boarding_pass.pdf",
    "mime_type": "application/pdf",
    "file_size": 245760,
    "sha256_hash": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "upload_status": "uploaded",
    "validation_status": "pending",
    "uploaded_at": "2026-07-10T14:10:00Z",
    "uploaded_by": "rajesh.kumar@example.com",
    "notes": "Boarding pass for DEL-BOM sector on 15-Jul-2026"
  }
}
```

**Response `413 Payload Too Large`:**

```json
{
  "success": false,
  "error_code": "HTTP_ERROR",
  "message": "File exceeds 10 MB limit.",
  "details": {
    "status_code": 413
  }
}
```

---

## GET /api/v1/refunds/{refund_id}/documents

Lists all documents associated with a refund request.

**Response `200 OK`:**

```json
{
  "success": true,
  "message": "Documents retrieved successfully.",
  "data": {
    "items": [
      {
        "id": 10,
        "refund_request_id": 1,
        "document_type": "ticket",
        "original_filename": "boarding_pass.pdf",
        "stored_filename": "a1b2c3d4e5f6_boarding_pass.pdf",
        "storage_path": "uploads/documents/1/a1b2c3d4e5f6_boarding_pass.pdf",
        "mime_type": "application/pdf",
        "file_size": 245760,
        "sha256_hash": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
        "upload_status": "uploaded",
        "validation_status": "pending",
        "uploaded_at": "2026-07-10T14:10:00Z",
        "uploaded_by": "rajesh.kumar@example.com",
        "notes": "Boarding pass for DEL-BOM sector on 15-Jul-2026"
      }
    ],
    "total": 1
  }
}
```

---

## GET /api/v1/refunds/{refund_id}/documents/{document_id}

Returns metadata for a single document. Does **not** return the file binary.

**Response `200 OK`:**

```json
{
  "success": true,
  "message": "Document metadata retrieved successfully.",
  "data": {
    "id": 10,
    "refund_request_id": 1,
    "document_type": "ticket",
    "original_filename": "boarding_pass.pdf",
    "stored_filename": "a1b2c3d4e5f6_boarding_pass.pdf",
    "storage_path": "uploads/documents/1/a1b2c3d4e5f6_boarding_pass.pdf",
    "mime_type": "application/pdf",
    "file_size": 245760,
    "sha256_hash": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "upload_status": "uploaded",
    "validation_status": "pending",
    "uploaded_at": "2026-07-10T14:10:00Z",
    "uploaded_by": "rajesh.kumar@example.com",
    "notes": "Boarding pass for DEL-BOM sector on 15-Jul-2026"
  }
}
```

**Response `404 Not Found`:**

```json
{
  "success": false,
  "error_code": "APPLICATION_ERROR",
  "message": "Document with ID 99 not found for refund request 1.",
  "details": {}
}
```

---

## DELETE /api/v1/refunds/{refund_id}/documents/{document_id}

Deletes a document record and its stored file. Returns success with no data payload.

**Response `200 OK`:**

```json
{
  "success": true,
  "message": "Document deleted successfully.",
  "data": null
}
```

**Response `404 Not Found`:**

```json
{
  "success": false,
  "error_code": "APPLICATION_ERROR",
  "message": "Document with ID 99 not found for refund request 1.",
  "details": {}
}
```

---

## Error Responses

| HTTP Status | error_code | Typical Cause |
|-------------|------------|---------------|
| `400` | `APPLICATION_ERROR` | Document not found / refund request not found |
| `413` | `HTTP_ERROR` | Uploaded file exceeds `document_max_upload_mb` (default 10 MB) |
| `422` | `VALIDATION_ERROR` | Invalid `document_type` value, missing required form fields |
| `500` | `INTERNAL_SERVER_ERROR` | File write failure or unexpected error |

## Business Rules

- **Document types** are restricted to: `ticket`, `payment_proof`, `passport`, `medical_certificate`, `other`.
- **Maximum file size** is configurable via `DOCUMENT_MAX_UPLOAD_MB` env var (default 10 MB).
- Each uploaded file is stored with a **SHA-256 hash** for integrity verification.
- The `stored_filename` is generated server-side to prevent collisions.
- Upload status is initially `uploaded`; validation status starts as `pending` for downstream processing.
- Deleting a document removes both the database record and the file from the filesystem.
