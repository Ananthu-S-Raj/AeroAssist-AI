# Embedding Pipeline API

## Purpose

Manage the generation, deletion, and status monitoring of vector embeddings for policy document chunks. Embeddings are stored in a Chroma vector store and used for semantic search and retrieval-augmented generation (RAG) during eligibility assessment.

## Endpoints

| Method | Path | Summary |
|--------|------|---------|
| `POST` | `/api/v1/policies/{policy_id}/embeddings` | Generate embeddings for all chunks of a policy |
| `DELETE` | `/api/v1/policies/{policy_id}/embeddings` | Delete all embeddings for a policy |
| `GET` | `/api/v1/policies/{policy_id}/embeddings/status` | Get embedding status for a policy |

---

## POST /api/v1/policies/{policy_id}/embeddings

Generates vector embeddings for all chunks belonging to the specified policy document. Uses the configured embedding provider (default: Ollama with `nomic-embed-text`) and stores the vectors in Chroma.

**Precondition:** The policy must have been ingested into chunks first (see Knowledge Base API).

**Request body:** None (policy ID in path)

**Response `201 Created`:**

```json
{
  "success": true,
  "message": "Embeddings generated successfully.",
  "data": {
    "policy_id": 5,
    "vectors_generated": 24
  }
}
```

**Response `400 Bad Request` (no chunks found):**

```json
{
  "success": false,
  "error_code": "APPLICATION_ERROR",
  "message": "No chunks found for policy 5. Please ingest the policy before generating embeddings.",
  "details": {}
}
```

---

## DELETE /api/v1/policies/{policy_id}/embeddings

Deletes all vector embeddings for the specified policy from the Chroma vector store.

**Request body:** None (policy ID in path)

**Response `200 OK`:**

```json
{
  "success": true,
  "message": "Embeddings deleted successfully.",
  "data": null
}
```

---

## GET /api/v1/policies/{policy_id}/embeddings/status

Returns the current embedding status for a policy document — whether embeddings exist, how many vectors are stored, and when they were last created.

**Response `200 OK` (embeddings exist):**

```json
{
  "success": true,
  "message": "Embedding status retrieved successfully.",
  "data": {
    "policy_id": 5,
    "embedding_status": "completed",
    "vector_count": 24,
    "last_embedded_at": "2026-07-10T10:10:00Z"
  }
}
```

**Response `200 OK` (no embeddings):**

```json
{
  "success": true,
  "message": "Embedding status retrieved successfully.",
  "data": {
    "policy_id": 5,
    "embedding_status": "not_started",
    "vector_count": 0,
    "last_embedded_at": null
  }
}
```

---

## Error Responses

| HTTP Status | error_code | Typical Cause |
|-------------|------------|---------------|
| `400` | `APPLICATION_ERROR` | Policy not found / no chunks to embed |
| `500` | `AI_SERVICE_ERROR` | Ollama embedding provider unreachable or Chroma failure |
| `500` | `INTERNAL_SERVER_ERROR` | Unexpected pipeline failure |

## Business Rules

- **Prerequisite:** The policy must be ingested (chunks created) before embeddings can be generated. Attempting otherwise returns a `400`.
- **Embedding model** is configurable via `OLLAMA_EMBEDDING_MODEL` (default: `nomic-embed-text`).
- **Vector store** is Chroma, persisted to `CHROMA_PERSIST_DIR` (default: `./chroma_data`) in collection `CHROMA_COLLECTION_NAME` (default: `policy_chunks`).
- Embeddings are **not** automatically deleted when chunks are removed — the DELETE endpoint on this router should be called separately.
- The pipeline is synchronous; response time scales with the number of chunks × embedding model inference time.
