# Backend Architecture

## Directory Layout

```
src/backend/app/
├── main.py                    # FastAPI app factory, lifespan, middleware registration
├── api/v1/                    # Route handlers per domain
│   ├── router.py              # Aggregated router
│   ├── refunds.py, policies.py, documents.py, knowledge.py
│   ├── eligibility.py, retrieval.py, embeddings.py, code_review.py
│   ├── health.py, admin.py, version.py
├── core/                      # Cross-cutting concerns
│   ├── config.py              # Pydantic Settings (env-based)
│   ├── dependencies.py        # FastAPI dependency injection (get_db, get_settings)
│   ├── exceptions.py          # Custom exceptions + global handlers
│   ├── logging.py             # Structured JSON logging (stream + rotating file)
│   ├── response.py            # Standardized API response builders
│   ├── constants.py           # App-wide constants
│   ├── security.py            # Security utilities
│   └── settings.py            # Settings re-exports
├── middleware/
│   ├── request_context.py     # X-Request-ID header injection
│   └── request_logging.py     # Access logging with timing metrics
├── models/
│   ├── domain.py              # 17 SQLAlchemy model classes
│   ├── enums.py               # 11 enum types (RefundStatus, EligibilityStatus, etc.)
│   └── mixins.py              # TimestampMixin, AuditMixin, SoftDeleteMixin
├── schemas/                   # Pydantic request/response models
│   ├── refund_feature.py, eligibility.py, retrieval.py, document.py
│   ├── policy.py, knowledge.py, embedding.py, code_review.py, common.py
├── services/
│   ├── base.py                # BaseService (metadata)
│   ├── refund_service.py      # RefundService + ValidationService
│   ├── eligibility_service.py # EligibilityService + PromptBuilder + ResponseValidator
│   ├── retrieval_service.py   # RetrievalService
│   ├── policy_service.py      # PolicyService
│   ├── document_service.py    # DocumentService
│   ├── knowledge_service.py   # KnowledgeService (PDF ingestion)
│   ├── refund_calculation_service.py  # RefundCalculationService
│   └── code_review_service.py # CodeReviewService
├── repositories/
│   ├── base.py                # BaseRepository[ModelType]
│   ├── refund_repository.py   # PassengerRepository, BookingRepository, RefundRepository
│   ├── policy_repository.py   # PolicyRepository
│   ├── document_repository.py # DocumentRepository
│   └── knowledge_repository.py# KnowledgeRepository
├── ai/
│   ├── llm/                   # LLMProvider interface + OllamaLLMProvider
│   ├── embeddings/            # EmbeddingService
│   ├── providers/             # EmbeddingProvider interface + OllamaEmbeddingProvider
│   ├── vectorstores/          # VectorStore interface + ChromaVectorStore
│   ├── retrievers/            # QueryStrategy + SemanticQueryStrategy, Reranker + SimilarityReranker
│   ├── pipelines/             # EmbeddingPipeline
│   ├── prompts/               # Prompt templates directory
│   └── models/                # AI domain models
├── database/
│   ├── database.py            # Engine, SessionLocal, init/close lifecycle
│   └── seed.py                # Seed data
├── agents/                    # AI agent orchestration (extensible)
├── static/                    # Static assets
└── templates/                 # Jinja2 templates
```

---

## Layered Architecture

```mermaid
flowchart TB
  subgraph "Layer 1: API (FastAPI Routers)"
    direction LR
    R1["/api/v1/refunds"]
    R2["/api/v1/policies"]
    R3["/api/v1/documents"]
    R4["/api/v1/knowledge"]
    R5["/api/v1/eligibility"]
    R6["/api/v1/retrieval"]
    R7["/api/v1/embeddings"]
    R8["/api/v1/code-review"]
  end

  subgraph "Layer 2: Service"
    S1["RefundService"]
    S2["ValidationService"]
    S3["EligibilityService"]
    S4["RetrievalService"]
    S5["PolicyService"]
    S6["DocumentService"]
    S7["KnowledgeService"]
    S8["EmbeddingService"]
    S9["RefundCalculationService"]
    S10["CodeReviewService"]
  end

  subgraph "Layer 3: Repository"
    REPO["BaseRepository[ModelType]<br/>add / commit / rollback / refresh"]
    REPO1["PassengerRepository"]
    REPO2["BookingRepository"]
    REPO3["RefundRepository"]
    REPO4["PolicyRepository"]
    REPO5["DocumentRepository"]
    REPO6["KnowledgeRepository"]
  end

  subgraph "Layer 4: Database"
    DB[("SQLite (SQLAlchemy ORM)<br/>17 Tables")]
  end

  R1 --> S1
  R1 --> S2
  R5 --> S3
  R6 --> S4
  R2 --> S5
  R3 --> S6
  R4 --> S7
  R7 --> S8
  R8 --> S10

  S1 --> REPO1
  S1 --> REPO2
  S1 --> REPO3
  S4 --> REPO3
  S4 --> REPO4
  S5 --> REPO4
  S6 --> REPO5
  S7 --> REPO6
  S8 --> REPO4
  S8 --> REPO6

  REPO1 --> REPO
  REPO2 --> REPO
  REPO3 --> REPO
  REPO4 --> REPO
  REPO5 --> REPO
  REPO6 --> REPO

  REPO --> DB
```

---

## Dependency Injection Pattern

FastAPI's dependency injection system is used for database sessions and settings:

```mermaid
flowchart LR
  APP["FastAPI Application"]
  DEP["app/core/dependencies.py"]
  DB_SESSION["get_database_session()<br/>→ Session (scoped)"]
  SETTINGS["get_app_settings()<br/>→ cached Settings singleton"]
  ROUTER["API Router"]
  SVC["Service (manual DI via __init__)"]
  REPO["Repository(BaseRepository)<br/>receives Session via constructor"]

  APP --> DEP
  DEP --> DB_SESSION
  DEP --> SETTINGS
  ROUTER -->|Depends| DB_SESSION
  ROUTER --> SVC
  SVC --> REPO
  SVC --> SETTINGS
```

Key DI points:
- **`get_database_session()`** — yields a `Session` from `SessionLocal`, auto-closed on response
- **`get_app_settings()`** — returns cached `Settings` from `@lru_cache`
- **Services** instantiate their own repositories with the session:
  ```python
  class RefundService(BaseService):
      def __init__(self, session: Session, ...):
          self.passenger_repository = PassengerRepository(session)
          self.booking_repository = BookingRepository(session)
  ```

---

## Service Responsibilities

| Service | Key Method(s) | Dependencies |
|---|---|---|
| **RefundService** | `create_refund()`, `list_refunds()`, `get_refund()`, `update_refund()`, `validate_refund()` | PassengerRepo, BookingRepo, RefundRepo, ValidationService, RefundCalculationService, EligibilityService |
| **ValidationService** | `analyze()` | OpenAI (optional), rule-based fallback |
| **EligibilityService** | `assess()` | RefundRepo, DocumentRepo, RetrievalService, OllamaLLMProvider, PromptBuilder, ResponseValidator |
| **RetrievalService** | `search()` | EmbeddingProvider, VectorStore, QueryStrategy, Reranker, RefundRepo, PolicyRepo |
| **PolicyService** | `upload()`, `list_all()`, `get_metadata()`, `activate()`, `archive()`, `delete()` | PolicyRepo |
| **DocumentService** | `upload()`, `list_by_refund()`, `delete()` | DocumentRepo |
| **KnowledgeService** | `ingest()`, `list_chunks()`, `delete_chunks()` | KnowledgeRepo, PolicyRepo |
| **EmbeddingService** | `embed_policy()`, `delete_embeddings()`, `get_status()` | EmbeddingProvider, VectorStore, PolicyRepo, KnowledgeRepo |
| **RefundCalculationService** | `calculate_refund()` | None (stateless) |
| **CodeReviewService** | `review_folder()` | None (stateless) |

---

## Repository Pattern

```mermaid
classDiagram
  class BaseRepository {
    +session: Session
    +add(instance: ModelType) ModelType
    +commit() void
    +rollback() void
    +refresh(instance: ModelType) ModelType
  }

  class PassengerRepository {
    +get_by_email(email) Passenger | None
    +create(full_name, email, phone, created_by) Passenger
  }

  class BookingRepository {
    +get_by_pnr(pnr) Booking | None
    +create_or_update(passenger, pnr, ...) Booking
  }

  class RefundRepository {
    +list_all() list[RefundRequest]
    +get_by_id(refund_id) RefundRequest | None
    +create(passenger, booking, ...) RefundRequest
    +update(refund, payment_method, ...) RefundRequest
    +add_validation_result(...) ValidationResult
    +add_eligibility_assessment(...) EligibilityAssessment
    +add_ai_summary(...) AISummary
    +add_audit_log(...) AuditLog
  }

  class PolicyRepository {
    +list_all() list[PolicyDocument]
    +get_by_id(policy_id) PolicyDocument | None
    +get_by_policy_code(code) list[PolicyDocument]
    +create(policy) PolicyDocument
    +update_metadata(policy, ...) PolicyDocument
    +set_status(policy, status) PolicyDocument
    +deactivate_all_by_code(code) void
    +delete(policy) void
  }

  class DocumentRepository {
    +list_by_refund(refund_request_id) list[Document]
    +get_by_refund_and_id(doc_id, refund_id) Document | None
    +create(document) Document
    +delete(document) void
  }

  class KnowledgeRepository {
    +list_by_policy(policy_doc_id) list[PolicyChunk]
    +get_by_id(chunk_id) PolicyChunk | None
    +create(chunk) PolicyChunk
    +delete_all_by_policy(policy_doc_id) void
  }

  BaseRepository <|-- PassengerRepository
  BaseRepository <|-- BookingRepository
  BaseRepository <|-- RefundRepository
  BaseRepository <|-- PolicyRepository
  BaseRepository <|-- DocumentRepository
  BaseRepository <|-- KnowledgeRepository
```

---

## Middleware Chain

```mermaid
flowchart LR
  REQ["Incoming Request"] --> CORS["CORSMiddleware<br/>origins, methods, headers"]
  CORS --> RC["RequestContextMiddleware<br/>X-Request-ID header<br/>→ request.state.request_id"]
  RC --> RL["RequestLoggingMiddleware<br/>duration_ms, method, path, status_code"]
  RL --> EXC["Exception Handlers<br/>6 registered handlers"]
  EXC --> ROUTER["API Router"]
```

| Middleware | Purpose |
|---|---|
| `CORSMiddleware` | FastAPI built-in; configured via `settings.cors_allowed_origins` |
| `RequestContextMiddleware` | Generates/forwards unique request ID via `X-Request-ID` header |
| `RequestLoggingMiddleware` | Logs `duration_ms`, `method`, `path`, `status_code` to `app.access` logger |

---

## Exception Handling

```mermaid
flowchart TD
  EXC["Exception Raised"]
  EXC --> APP_EXC{"ApplicationError?"}
  APP_EXC -- Yes --> APP_HANDLER["→ 400 JSONResponse<br/>{error_code, message, details}"]
  APP_EXC -- No --> DB_EXC{"DatabaseError?"}
  DB_EXC -- Yes --> DB_HANDLER["→ 400 JSONResponse<br/>{DATABASE_ERROR}"]
  DB_EXC -- No --> AI_EXC{"AIServiceError?"}
  AI_EXC -- Yes --> AI_HANDLER["→ 400 JSONResponse<br/>{AI_SERVICE_ERROR}"]
  AI_EXC -- No --> VAL_EXC{"RequestValidationError?"}
  VAL_EXC -- Yes --> VAL_HANDLER["→ 422 JSONResponse<br/>{errors: [{field, message, error_type}]}"]
  VAL_EXC -- No --> HTTP_EXC{"HTTPException?"}
  HTTP_EXC -- Yes --> HTTP_HANDLER["→ status_code JSONResponse<br/>{HTTP_ERROR}"]
  HTTP_EXC -- No --> SQL_EXC{"SQLAlchemyError?"}
  SQL_EXC -- Yes --> SQL_HANDLER["→ 500 JSONResponse<br/>{DATABASE_ERROR}"]
  SQL_EXC -- No --> GEN_HANDLER["→ 500 JSONResponse<br/>{INTERNAL_SERVER_ERROR}"]
```

Exception hierarchy:
```
Exception
├── ApplicationError      (base; error_code + message + details)
│   ├── DatabaseError     (SQLAlchemy wrapper)
│   └── AIServiceError    (LLM/embedding failures)
├── RequestValidationError (FastAPI/Pydantic — 422)
├── HTTPException          (Starlette — configurable status)
└── SQLAlchemyError        (raw ORM errors — 500)
```

---

## Configuration Management

```mermaid
flowchart LR
  ENV[".env file"]
  ENV --> SETTINGS["Pydantic BaseSettings<br/>app.core.config.Settings"]
  SETTINGS --> CACHE["@lru_cache get_settings()<br/>singleton pattern"]
  CACHE --> DEP["get_app_settings()<br/>(FastAPI dependency)"]
  CACHE --> MOD["Direct import in services<br/>settings = get_settings()"]
```

### Configuration Parameters

| Variable | Default | Description |
|---|---|---|
| `app_name` | `AeroAssist AI Backend` | Application name |
| `app_version` | `1.0.0` | Version string |
| `debug` | `False` | Debug mode |
| `api_v1_prefix` | `/api/v1` | API base path |
| `database_url` | `sqlite:///./aeroassist.db` | SQLAlchemy connection string |
| `ollama_base_url` | `http://localhost:11434` | Ollama server URL |
| `ollama_llm_model` | `qwen2.5:7b` | LLM model name |
| `ollama_embedding_model` | `nomic-embed-text` | Embedding model name |
| `ollama_temperature` | `0.1` | LLM temperature (0.0–2.0) |
| `ollama_timeout` | `120` | LLM request timeout (seconds) |
| `chroma_persist_dir` | `./chroma_data` | ChromaDB persistence directory |
| `chroma_collection_name` | `policy_chunks` | Chroma collection name |
| `chunk_size` | `1000` | Policy chunk size (chars) |
| `chunk_overlap` | `200` | Chunk overlap (chars) |
| `policy_max_upload_mb` | `25` | Max policy file size |
| `document_max_upload_mb` | `10` | Max document file size |
| `log_level` | `INFO` | Logging level |

---

## Application Lifecycle

```mermaid
flowchart LR
  START["uvicorn app.main:app"] --> LIFESPAN["asynccontextmanager lifespan"]
  LIFESPAN --> CFG_VAL["validate_configuration(settings)"]
  CFG_VAL --> INIT_DB["initialize_database()<br/>→ schema migration check<br/>→ create_all()<br/>→ seed_database()"]
  INIT_DB --> SERVE["Serving requests..."]
  SERVE --> SHUTDOWN["close_database_connections()<br/>→ close_all_sessions()<br/>→ engine.dispose()"]
```
