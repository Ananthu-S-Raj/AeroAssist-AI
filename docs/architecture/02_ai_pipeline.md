# AI / RAG Pipeline

## Pipeline Overview

The AI subsystem implements a **Retrieval-Augmented Generation (RAG)** pipeline. Policy documents are ingested as text chunks, embedded into vectors via Ollama, and stored in ChromaDB. When a refund request is assessed, semantically similar policy chunks are retrieved, ranked, and fed into an LLM prompt. The LLM response is validated against a strict JSON schema and persisted.

```mermaid
graph LR
  subgraph "Offline (Per Policy)"
    A[PDF Upload] --> B[KnowledgeService.ingest]
    B --> C[PolicyChunks created]
    C --> D[EmbeddingService.embed_policy]
    D --> E[OllamaEmbeddingProvider.generate]
    E --> F[ChromaVectorStore.add]
  end

  subgraph "Online (Per Refund)"
    G[Refund Request Created] --> H[SemanticQueryStrategy.build]
    H --> I[OllamaEmbeddingProvider.generate]
    I --> J[ChromaVectorStore.similarity_search]
    J --> K[SimilarityReranker.rerank]
    K --> L[PromptBuilder.build]
    L --> M[OllamaLLMProvider.generate]
    M --> N[ResponseValidator.validate]
    N --> O{EligibilityResponse}
  end

  F -.-> J
```

---

## Retrieval Flow (Sequence)

```mermaid
sequenceDiagram
  participant ES as EligibilityService
  participant RS as RetrievalService
  participant SQ as SemanticQueryStrategy
  participant EP as OllamaEmbeddingProvider
  participant CVS as ChromaVectorStore
  participant SR as SimilarityReranker

  ES->>RS: search(refund_request_id=42, top_k=5)
  RS->>SQ: build(refund_request)
  SQ-->>RS: [query1, query2, query3]

  loop each query
    RS->>EP: generate([query_text])
    EP->>Ollama: POST /api/embed
    Ollama-->>EP: [[0.023, -0.015, ...]]
    EP-->>RS: query_vector
    RS->>CVS: similarity_search(query_vector, top_k=5)
    CVS-->>RS: [(doc, score), ...]
    RS->>RS: collect all candidates
  end

  RS->>SR: rerank(all_results, top_k=5)
  SR->>SR: dedup by chunk_id
  SR->>SR: sort by score desc
  SR-->>RS: top 5 deduped results

  RS->>RS: enrich with policy metadata
  RS-->>ES: SearchResponse{results: [SearchChunkResult, ...]}
```

---

## Prompt Flow

```mermaid
sequenceDiagram
  participant ES as EligibilityService
  participant PB as PromptBuilder
  participant OLP as OllamaLLMProvider
  participant RV as ResponseValidator

  ES->>PB: build(refund, chunks_text, documents_text)
  PB->>PB: _load_system() → src/backend/app/prompts/eligibility/system.md
  PB->>PB: _load_user_template() → src/backend/app/prompts/eligibility/user.md
  PB->>PB: substitute {{variables}} with refund/booking data
  PB-->>ES: (system_prompt, user_prompt)

  ES->>OLP: generate(prompt=user_prompt, system=system_prompt)
  OLP->>Ollama: POST /api/generate (model=qwen2.5:7b)
  Ollama-->>OLP: Raw JSON text response
  OLP-->>ES: raw LLM output

  ES->>RV: validate(raw)
  RV->>RV: strip markdown fences
  RV->>RV: json.loads()
  RV->>RV: check MINIMAL_FIELDS
  RV->>RV: parse policy_references
  RV-->>ES: EligibilityResponse

  Note over ES: If validate fails → retry with repair prompt<br/>If retry also fails → return fallback
```

---

## Eligibility Assessment Flow

```mermaid
flowchart TD
  START(["EligibilityService.assess(refund_request_id)"])
  START --> LOAD["Load RefundRequest from DB"]
  LOAD --> RET{"Refund found?"}
  RET -- No --> ERR["Raise REFUND_NOT_FOUND"]
  RET -- Yes --> SEARCH["RetrievalService.search(top_k=5)"]
  SEARCH --> FORMAT["Format chunks + documents text"]
  FORMAT --> BUILD["PromptBuilder.build()"]
  BUILD --> LLM["OllamaLLMProvider.generate()"]
  LLM --> VALIDATE["ResponseValidator.validate()"]
  VALIDATE --> OK{"Valid JSON<br/>with required fields?"}
  OK -- Yes --> MAP["Map to EligibilityResponse"]
  OK -- No --> REPAIR["Load repair prompt<br/>Retry LLM call"]
  REPAIR --> LLM2["OllamaLLMProvider.generate()"]
  LLM2 --> VALIDATE2["ResponseValidator.validate()"]
  VALIDATE2 --> OK2{"Valid?"}
  OK2 -- Yes --> MAP
  OK2 -- No --> FALLBACK["Use FALLBACK_RESPONSE"]
  FALLBACK --> MAP
  MAP --> PERSIST{"persist=True?"}
  PERSIST -- Yes --> DB["Save EligibilityAssessment + AISummary<br/>Update RefundRequest fields"]
  PERSIST -- No --> SKIP
  DB --> DONE(["Return EligibilityResponse"])
  SKIP --> DONE
```

---

## Embedding Pipeline

```mermaid
flowchart LR
  START["EmbeddingPipeline.run(policy_id)"]
  START --> LOAD_POL["Load PolicyDocument"]
  LOAD_POL --> LOAD_CHUNKS["Load all PolicyChunks via KnowledgeRepository"]
  LOAD_CHUNKS --> TEXTS["Extract chunk_text list"]
  TEXTS --> EMBED["OllamaEmbeddingProvider.generate(texts)"]
  EMBED --> BUILD_DOCS["Build VectorDocument list<br/>id='chunk_{id}', vector, metadata"]
  BUILD_DOCS --> DELETE["Delete existing vectors by policy_id filter"]
  DELETE --> ADD["ChromaVectorStore.add(docs)"]
  ADD --> MARK["Update policy.embedding_status='complete'<br/>policy.last_embedded_at=now"]
  MARK --> DONE(["Return chunk count"])
```

### EmbeddingService Dependencies

```
EmbeddingService
├── EmbeddingProvider   (OllamaEmbeddingProvider — generates vectors from text)
├── VectorStore         (ChromaVectorStore — persists/retrieves vector embeddings)
├── PolicyRepository    (reads policy metadata, updates status/timestamps)
└── KnowledgeRepository (reads PolicyChunk records)
```

### VectorDocument Schema

| Field | Type | Description |
|---|---|---|
| `id` | `str` | `"chunk_{chunk.id}"` — unique document identifier |
| `vector` | `list[float]` | 768-dim embedding from nomic-embed-text |
| `metadata` | `dict` | `{chunk_id, policy_id, chunk_index, page_number, section_title, chunk_hash}` |

---

## Reranker Detail

```mermaid
flowchart TD
  INPUT["all_results: list of (score, chunk_id, vector, metadata)"]
  INPUT --> DEDUP["Deduplicate by chunk_id<br/>→ keep first occurrence"]
  DEDUP --> SORT["Sort by score descending"]
  SORT --> TRUNCATE["Keep top_k only"]
  TRUNCATE --> OUTPUT["Return reranked list"]
```

The `SimilarityReranker` performs:
1. **Deduplication** — removes duplicate chunk IDs (same chunk may match multiple queries)
2. **Score sorting** — descending by cosine similarity (converted from Chroma distance: `similarity = 1 - distance`)
3. **Top-K truncation** — returns only the top `top_k` results

---

## JSON Response Validation

The `ResponseValidator` enforces a strict JSON schema on LLM output:

```mermaid
flowchart TD
  RAW["Raw LLM string output"]
  RAW --> CLEAN["Strip markdown code fences<br/>```json ... ``` → clean JSON string"]
  CLEAN --> PARSE["json.loads()"]
  PARSE --> FAIL{"JSONDecodeError?"}
  FAIL -- Yes --> RAISE["AIServiceError"]
  FAIL -- No --> FIELDS{"MINIMAL_FIELDS present?<br/>eligibility, confidence, reasoning,<br/>policy_references, missing_information,<br/>next_action"}
  FIELDS -- No --> WARN["Log warning (non-fatal)"]
  FIELDS -- Yes --> BUILD["Build EligibilityResponse<br/>via Pydantic validation"]
  BUILD --> PYD{"ValidationError?"}
  PYD -- Yes --> RAISE
  PYD -- No --> OK["Return EligibilityResponse"]
```

### Required Fields (MINIMAL_FIELDS)

| Field | Type | Description |
|---|---|---|
| `eligibility` | `str` | `"eligible"`, `"ineligible"`, or `"manual_review"` |
| `confidence` | `int` | 0–100 score |
| `reasoning` | `str` | Natural language explanation |
| `policy_references` | `list[dict]` | Each dict: `{policy_code, policy_title, section, rule_summary}` |
| `missing_information` | `list[str]` | List of missing fields |
| `next_action` | `str` | Recommended action |

### Confidence Mapping

```python
confidence 0–39   → AIConfidence.LOW
confidence 40–69  → AIConfidence.MEDIUM
confidence 70–100 → AIConfidence.HIGH
```

---

## Fallback to Mock AI

The system has three tiers of AI operation:

```mermaid
flowchart TD
  ASSESS["EligibilityService.assess()"]
  ASSESS --> TIER1["Tier 1: Full LLM + RAG<br/>OllamaLLMProvider + RetrievalService"]
  TIER1 --> OK1{"Response valid?"}
  OK1 -- Yes --> RESPONSE["EligibilityResponse(ai_mode='llm')"]
  OK1 -- No --> TIER2["Tier 2: Repair Prompt Retry<br/>LLM called with JSON repair prompt"]
  TIER2 --> OK2{"Response valid?"}
  OK2 -- Yes --> RESPONSE
  OK2 -- No --> TIER3["Tier 3: Static Fallback<br/>eligibility='manual_review'<br/>confidence=0<br/>reasoning='AI assessment unavailable'"]
  TIER3 --> RESPONSE
```

Fallback constant (`FALLBACK_RESPONSE`):
```python
{
    "eligibility": "manual_review",
    "confidence": 0,
    "reasoning": "AI assessment unavailable. Manual review required.",
    "policy_references": [],
    "missing_information": [],
    "next_action": "Assign for manual review.",
}
```

---

## AI Service Dependencies (Abstract Base Classes)

| Interface | Implementations | Method |
|---|---|---|
| `LLMProvider` | `OllamaLLMProvider` | `generate(prompt, system, temperature, timeout) → str` |
| `EmbeddingProvider` | `OllamaEmbeddingProvider` | `generate(texts) → list[list[float]]`, `dimension() → int` |
| `VectorStore` | `ChromaVectorStore` | `add()`, `delete_by_filter()`, `count()`, `similarity_search()` |
| `QueryStrategy` | `SemanticQueryStrategy` | `build(refund_request) → list[str]` |
| `Reranker` | `SimilarityReranker` | `rerank(results, top_k) → list` |

### Prompt Templates

Templates are loaded from the filesystem at `src/backend/app/prompts/eligibility/`:

| File | Purpose |
|---|---|
| `system.md` | System-level instruction for the LLM |
| `user.md` | User template with `{{variable}}` placeholders |
| `json_repair.txt` | Secondary prompt for JSON repair on retry |

Required template variables (14 total):
`policy_context`, `documents_context`, `passenger_name`, `pnr`, `ticket_number`, `route_origin`, `route_destination`, `cancellation_reason`, `fare_class`, `fare_type`, `booking_date`, `departure_date`, `cancellation_date`, `days_before_departure`, `payment_method`
