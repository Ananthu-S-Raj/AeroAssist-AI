# Eligibility Assessment API

## Purpose

Assess a refund request for eligibility using AI-powered analysis. The service performs semantic retrieval of relevant policy chunks, constructs a context-aware prompt, and invokes an LLM to produce an eligibility determination with supporting reasoning and policy references.

## Endpoints

| Method | Path | Summary |
|--------|------|---------|
| `POST` | `/api/v1/eligibility/assess` | Assess refund eligibility using AI |

---

## POST /api/v1/eligibility/assess

Runs a full eligibility assessment pipeline:

1. Loads the refund request by ID.
2. Performs semantic search to retrieve relevant policy chunks (configurable via `top_k`).
3. Constructs a prompt with the refund context + policy chunks.
4. Invokes the LLM (default: Ollama with `qwen2.5:7b`) to produce an assessment.
5. Returns the eligibility verdict, confidence score, reasoning, policy references, and processing metadata.

**Request body (`application/json`):**

```json
{
  "refund_request_id": 1,
  "top_k": 5
}
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `refund_request_id` | `integer` | (required) | ID of the refund request to assess |
| `top_k` | `integer` | `5` | Number of policy chunks to retrieve (1–50) |

**Response `200 OK`:**

```json
{
  "success": true,
  "message": "Eligibility assessment completed.",
  "data": {
    "eligibility": "advisory_eligible",
    "confidence": 85,
    "reasoning": "The passenger's flight was cancelled by the airline (6E) due to operational reasons. Per the Flexible Refund Policy 2026 (REF-FLEX-2026), Section 3.1, passengers are entitled to a full refund of the unused ticket portion including all taxes and surcharges when the cancellation is initiated by the airline, regardless of fare class. The ticket is a flexible economy fare, and the cancellation was made 5 days before departure. The refundable amount is estimated at INR 15,000 (original fare) with no deduction of processing fees as per Section 5.1, which waives fees for airline-initiated cancellations.",
    "reasonings": [
      "The refund request involves a flight cancellation initiated by the airline (6E) for route DEL-BOM.",
      "The passenger holds a flexible economy fare ticket, which is covered under REF-FLEX-2026.",
      "Cancellation was made 5 days before departure, well within the policy's notification window.",
      "Per policy Section 3.1, airline-initiated cancellations qualify for full refund regardless of fare class.",
      "Per policy Section 5.1, no processing fee applies to airline-initiated cancellations."
    ],
    "policy_references": [
      {
        "policy_code": "REF-FLEX-2026",
        "policy_title": "Flexible Refund Policy 2026",
        "section": "3.1",
        "rule_summary": "Full refund of unused ticket portion including taxes and surcharges for airline-initiated cancellations.",
        "chunk_id": 105,
        "similarity_score": 0.8765,
        "page": 2,
        "version": "2.1"
      },
      {
        "policy_code": "REF-FLEX-2026",
        "policy_title": "Flexible Refund Policy 2026",
        "section": "5.1",
        "rule_summary": "No processing fee for cancellations initiated by the airline.",
        "chunk_id": 95,
        "similarity_score": 0.6897,
        "page": 3,
        "version": "2.1"
      },
      {
        "policy_code": "FEE-SCHEDULE-2026",
        "policy_title": "Fee Schedule 2026",
        "section": "1.0",
        "rule_summary": "Standard processing fees table. Airline-initiated cancellations exempt from fees.",
        "chunk_id": 95,
        "similarity_score": 0.6543,
        "page": 1,
        "version": "1.0"
      }
    ],
    "missing_information": [
      "Original ticket fare breakdown (base fare, taxes, surcharges)",
      "Passenger contact phone number"
    ],
    "next_action": "Request passenger to provide fare breakdown documentation. Proceed with refund calculation once confirmed.",
    "ai_mode": "mock",
    "processing_metadata": {
      "model": "qwen2.5:7b",
      "embedding_model": "nomic-embed-text",
      "prompt_version": "eligibility_v1",
      "retrieval_top_k": 5,
      "retrieved_chunks": 5,
      "processing_time_ms": 3420.5
    }
  }
}
```

**Response `200 OK` (ineligible example):**

```json
{
  "success": true,
  "message": "Eligibility assessment completed.",
  "data": {
    "eligibility": "advisory_ineligible",
    "confidence": 92,
    "reasoning": "The passenger voluntarily cancelled a non-refundable fare ticket 2 hours before departure. Per the Non-Refundable Fare Policy (NON-REF-2026), tickets purchased under non-refundable fare classes are not eligible for any refund unless the cancellation is initiated by the airline. Additionally, Section 4.2 of the policy states that cancellations made less than 24 hours before departure forfeit all fare amounts. The passenger's request does not meet any exception criteria.",
    "reasonings": [
      "Ticket was purchased under a non-refundable fare class (saver).",
      "Cancellation was voluntary (passenger-initiated), not airline-initiated.",
      "Cancellation occurred 2 hours before departure — outside the 24-hour grace window.",
      "No exceptional circumstances (medical, bereavement) were indicated."
    ],
    "policy_references": [
      {
        "policy_code": "NON-REF-2026",
        "policy_title": "Non-Refundable Fare Policy 2026",
        "section": "1.1",
        "rule_summary": "Non-refundable fare tickets are not eligible for refund on voluntary cancellation.",
        "chunk_id": 201,
        "similarity_score": 0.9123,
        "page": 1,
        "version": "1.0"
      }
    ],
    "missing_information": [],
    "next_action": "Inform passenger that the ticket is non-refundable per applicable fare rules. Suggest exploring tax recovery options if applicable.",
    "ai_mode": "mock",
    "processing_metadata": {
      "model": "qwen2.5:7b",
      "embedding_model": "nomic-embed-text",
      "prompt_version": "eligibility_v1",
      "retrieval_top_k": 5,
      "retrieved_chunks": 5,
      "processing_time_ms": 2850.3
    }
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
| `500` | `AI_SERVICE_ERROR` | Ollama LLM provider unreachable, embedding failure, or Chroma error |
| `500` | `DATABASE_ERROR` | Database operation failure |

## Business Rules

- **Eligibility outcomes** include: `not_started`, `incomplete`, `ready`, `advisory_eligible`, `advisory_ineligible`, `manual_review_required`.
- The assessment is **advisory only** — it does not change the refund request status or trigger any automated refund processing.
- The LLM model is configurable via `OLLAMA_LLM_MODEL` (default: `qwen2.5:7b`).
- The endpoint requires:
  1. The refund request must exist in the database.
  2. Relevant policies must be ingested and embedded for retrieval.
- Processing metadata includes the model name, embedding model, prompt version, retrieval config, and wall-clock processing time for observability.
- `confidence` is an integer 0–100 representing the AI model's certainty in its assessment.
