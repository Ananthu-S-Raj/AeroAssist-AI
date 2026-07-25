# Knowledge Base (Chunk Ingestion) API

## Purpose

Manage the ingestion and retrieval of policy document chunks into the knowledge base. The ingestion process reads a policy document, splits it into semantically meaningful text chunks with metadata (page number, section title), and stores them for later embedding and retrieval.

## Endpoints

| Method | Path | Summary |
|--------|------|---------|
| `POST` | `/api/v1/policies/{policy_id}/chunks/ingest` | Ingest a policy document into chunks |
| `GET` | `/api/v1/policies/{policy_id}/chunks` | List all chunks for a policy |
| `GET` | `/api/v1/policies/{policy_id}/chunks/{chunk_id}` | Get a single chunk |
| `DELETE` | `/api/v1/policies/{policy_id}/chunks` | Delete all chunks for a policy |

---

## POST /api/v1/policies/{policy_id}/chunks/ingest

Triggers the ingestion pipeline: reads the stored policy file, splits it into chunks based on configured `chunk_size` (default: 1000 characters) and `chunk_overlap` (default: 200 characters), extracts page numbers and section titles where possible, and stores each chunk in the database.

**Request body:** None (policy ID in path)

**Response `201 Created`:**

```json
{
  "success": true,
  "message": "Policy ingested successfully.",
  "data": {
    "policy_id": 5,
    "policy_code": "REF-FLEX-2026",
    "policy_title": "Flexible Refund Policy 2026",
    "chunks_generated": 24,
    "chunk_size_config": 1000,
    "chunk_overlap_config": 200,
    "ingested_at": "2026-07-10T10:05:00Z"
  }
}
```

**Response `400 Bad Request` (already ingested):**

```json
{
  "success": false,
  "error_code": "APPLICATION_ERROR",
  "message": "Policy 5 has already been ingested. Delete existing chunks first if re-ingestion is required.",
  "details": {
    "existing_chunk_count": 24
  }
}
```

---

## GET /api/v1/policies/{policy_id}/chunks

Lists all knowledge base chunks for a given policy document.

**Response `200 OK`:**

```json
{
  "success": true,
  "message": "Chunks retrieved successfully.",
  "data": {
    "items": [
      {
        "id": 101,
        "policy_document_id": 5,
        "chunk_index": 0,
        "page_number": 1,
        "section_title": "1. Introduction",
        "chunk_text": "This Flexible Refund Policy (the 'Policy') sets out the terms and conditions under which passengers holding flexible fare tickets may apply for a refund of their unused or partially used air transportation...",
        "character_count": 980,
        "token_estimate": 245,
        "chunk_hash": "b1c2d3e4f5a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1",
        "created_at": "2026-07-10T10:05:00Z"
      },
      {
        "id": 102,
        "policy_document_id": 5,
        "chunk_index": 1,
        "page_number": 1,
        "section_title": "2. Eligibility Criteria",
        "chunk_text": "2.1 A passenger is eligible for a refund under this Policy if: (a) the ticket was purchased under a flexible fare class; (b) the cancellation request is submitted at least 24 hours before the scheduled departure time...",
        "character_count": 995,
        "token_estimate": 249,
        "chunk_hash": "c2d3e4f5a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c2",
        "created_at": "2026-07-10T10:05:00Z"
      }
    ],
    "total": 24
  }
}
```

---

## GET /api/v1/policies/{policy_id}/chunks/{chunk_id}

Returns a single chunk by its primary key, scoped to the given policy.

**Response `200 OK`:**

```json
{
  "success": true,
  "message": "Chunk retrieved successfully.",
  "data": {
    "id": 101,
    "policy_document_id": 5,
    "chunk_index": 0,
    "page_number": 1,
    "section_title": "1. Introduction",
    "chunk_text": "This Flexible Refund Policy (the 'Policy') sets out the terms and conditions under which passengers holding flexible fare tickets may apply for a refund of their unused or partially used air transportation...",
    "character_count": 980,
    "token_estimate": 245,
    "chunk_hash": "b1c2d3e4f5a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1",
    "created_at": "2026-07-10T10:05:00Z"
  }
}
```

**Response `404 Not Found`:**

```json
{
  "success": false,
  "error_code": "APPLICATION_ERROR",
  "message": "Chunk with ID 999 not found for policy 5.",
  "details": {}
}
```

---

## DELETE /api/v1/policies/{policy_id}/chunks

Deletes **all** chunks for the specified policy document. This also clears associated embeddings (if applicable — the embedding pipeline is a separate step).

**Response `200 OK`:**

```json
{
  "success": true,
  "message": "Chunks deleted successfully.",
  "data": null
}
```

---

## Error Responses

| HTTP Status | error_code | Typical Cause |
|-------------|------------|---------------|
| `400` | `APPLICATION_ERROR` | Policy not found / chunk not found / policy not yet ingested |
| `500` | `INTERNAL_SERVER_ERROR` | Chunking pipeline failure |

## Business Rules

- **Chunk size** and **overlap** are configurable via `CHUNK_SIZE` (100–10000, default 1000) and `CHUNK_OVERLAP` (0–1000, default 200) env vars.
- Each chunk stores a **SHA-256 hash** of its text content for deduplication.
- A policy can only be ingested once — re-ingestion requires deleting existing chunks first.
- The `chunk_index` is a sequential integer starting from 0, indicating the chunk order within the document.
- `token_estimate` is calculated as `character_count / 4` (rough estimate for LLM context sizing).
- Deleting chunks does **not** automatically remove their embeddings from the vector store (use the Embeddings API for that).
