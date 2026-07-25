# Semantic Search (Retrieval) API

## Purpose

Perform semantic search against the policy knowledge base using vector embeddings. Given a refund request ID, the service generates a search query from the refund request context, retrieves the top-K most similar policy chunks from Chroma, and returns ranked results with similarity scores.

## Endpoints

| Method | Path | Summary |
|--------|------|---------|
| `POST` | `/api/v1/retrieval/search` | Semantic search over policy chunks |

---

## POST /api/v1/retrieval/search

Searches the policy knowledge base for chunks relevant to a refund request. The search query is constructed dynamically from the refund request's passenger details, booking information, and cancellation reason. Results are ranked by cosine similarity.

**Request body (`application/json`):**

```json
{
  "refund_request_id": 1,
  "top_k": 5
}
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `refund_request_id` | `integer` | (required) | ID of the refund request to generate a search query from |
| `top_k` | `integer` | `5` | Number of results to return (1–50) |

**Response `200 OK`:**

```json
{
  "success": true,
  "message": "Search completed successfully.",
  "data": {
    "query": "Refund eligibility for cancelled DEL-BOM flight. Passenger Rajesh Kumar, ticket 1761234567890, fare class economy, reason: Flight cancelled by airline. Determine refund policy applicable to cancelled flexible economy tickets.",
    "refund_request_id": 1,
    "top_k": 5,
    "results": [
      {
        "chunk_id": 101,
        "chunk_index": 0,
        "page_number": 1,
        "section_title": "1. Introduction",
        "chunk_text": "This Flexible Refund Policy (the 'Policy') sets out the terms and conditions under which passengers holding flexible fare tickets may apply for a refund of their unused or partially used air transportation...",
        "similarity_score": 0.8923,
        "policy_id": 5,
        "policy_code": "REF-FLEX-2026",
        "policy_title": "Flexible Refund Policy 2026",
        "policy_version": "2.1",
        "policy_category": "refund"
      },
      {
        "chunk_id": 105,
        "chunk_index": 4,
        "page_number": 2,
        "section_title": "3. Cancellation by Airline",
        "chunk_text": "3.1 If a flight is cancelled by the airline, the passenger is entitled to a full refund of the unused portion of the ticket, including all taxes and surcharges, regardless of fare class...",
        "similarity_score": 0.8765,
        "policy_id": 5,
        "policy_code": "REF-FLEX-2026",
        "policy_title": "Flexible Refund Policy 2026",
        "policy_version": "2.1",
        "policy_category": "refund"
      },
      {
        "chunk_id": 108,
        "chunk_index": 7,
        "page_number": 3,
        "section_title": "4. Refund Calculation",
        "chunk_text": "4.1 The refundable amount shall be calculated as the original ticket fare minus any applicable cancellation fees, processing fees, and non-refundable components as specified in the fare rules...",
        "similarity_score": 0.7654,
        "policy_id": 5,
        "policy_code": "REF-FLEX-2026",
        "policy_title": "Flexible Refund Policy 2026",
        "policy_version": "2.1",
        "policy_category": "refund"
      },
      {
        "chunk_id": 115,
        "chunk_index": 14,
        "page_number": 5,
        "section_title": "6. Exclusions",
        "chunk_text": "6.1 The following are excluded from refund under this Policy: (a) tickets purchased under non-refundable fare classes unless the cancellation is initiated by the airline...",
        "similarity_score": 0.7231,
        "policy_id": 5,
        "policy_code": "REF-FLEX-2026",
        "policy_title": "Flexible Refund Policy 2026",
        "policy_version": "2.1",
        "policy_category": "refund"
      },
      {
        "chunk_id": 95,
        "chunk_index": 3,
        "page_number": 2,
        "section_title": "5. Processing Fees",
        "chunk_text": "5.1 A processing fee of INR 500 per ticket shall be deducted from the refundable amount for all voluntary cancellations. No processing fee applies to cancellations initiated by the airline...",
        "similarity_score": 0.6897,
        "policy_id": 4,
        "policy_code": "FEE-SCHEDULE-2026",
        "policy_title": "Fee Schedule 2026",
        "policy_version": "1.0",
        "policy_category": "general"
      }
    ],
    "total_results": 5
  }
}
```

**Response `400 Bad Request` (refund request not found):**

```json
{
  "success": false,
  "error_code": "APPLICATION_ERROR",
  "message": "Refund request with ID 999 not found.",
  "details": {}
}
```

---

## Error Responses

| HTTP Status | error_code | Typical Cause |
|-------------|------------|---------------|
| `400` | `APPLICATION_ERROR` | Refund request not found |
| `422` | `VALIDATION_ERROR` | Invalid `top_k` (must be 1–50) or missing `refund_request_id` |
| `500` | `AI_SERVICE_ERROR` | Embedding provider or Chroma vector store unreachable |
| `500` | `INTERNAL_SERVER_ERROR` | Unexpected search pipeline failure |

## Business Rules

- The **search query** is auto-generated from the refund request's context — it is not provided directly by the caller.
- **`top_k`** is capped at 50 results per search.
- Results are ordered by **descending similarity_score** (higher = more relevant).
- Only **active** policies (`status: "active"`) are included in the search index.
- The endpoint requires that embeddings have been generated for the relevant policies (via the Embeddings API).
- This is a **read-only** operation that does not modify any data.
