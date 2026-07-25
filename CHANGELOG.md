# Changelog

All notable changes to the AeroAssist AI project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.0] — 2026-07-26

### Release Milestone 4 — Documentation & Portfolio Polish

#### Added

- **Developer documentation**: Comprehensive `docs/developer/getting_started.md` with getting started guide, project structure, coding standards, naming conventions, testing guide, and step-by-step instructions for adding new APIs, AI providers, prompt templates, and policy types. Includes troubleshooting reference for database, AI, test, and Docker issues.

- **Portfolio documentation**: `docs/portfolio/project_summary.md` with project summary, architecture highlights, engineering decisions, AI/rag features, challenges solved, testing statistics, deployment architecture, future enhancements, resume bullet points (10), interview talking points (10), and elevator pitches (30-second and 2-minute versions).

- **Screenshot guide**: `docs/images/README.md` describing 9 screenshots to capture (dashboard, policies, knowledge base, embeddings, retrieval, eligibility, Swagger, Docker ps, Docker logs) with page URLs, element highlights, and crop/annotation instructions.

- **Demo script**: `docs/demo/demo_script.md` with a 5-minute walkthrough using the Sarah Johnson scenario, covering dashboard, eligibility assessment, policy management, semantic retrieval, AI assessment deep dive, and summary — with narrator talking points, expected screen output, click actions, and highlight guidance for each section.

- **CHANGELOG**: This file following the Keep a Changelog format with all releases from initial foundation through RM4.

- **Agent context**: `AGENTS.md` with testing commands, test architecture, conftest key behaviors, and key lessons learned (SQLite threading, AI mocking, patching strategy, error code assertions).

#### Changed

- Project roadmap updated to reflect completed milestones.

---

## [1.0.0-rc.3] — 2026-07-19

### Release Milestone 3 — DevOps & Deployment

#### Added

- **Docker Compose orchestration** (`docker-compose.yml`):
  - Three-service architecture: `ollama`, `backend`, `frontend`
  - Named volumes: `sqlite_data`, `uploads`, `chroma_data`, `ollama_models`
  - Bridged network: `aeroassist-net`
  - Health check for each service with startup dependency ordering
  - Port mappings: backend on `:8000`, frontend on `:80`

- **Backend Dockerfile**: `src/backend/Dockerfile` — slim Python 3.11 image with optimized layer caching, production uvicorn configuration.

- **Frontend Dockerfile**: `frontend-react/Dockerfile` — multi-stage build (Node.js Vite build → Nginx alpine serve) with `VITE_API_BASE_URL` build arg.

- **Nginx configuration**: `frontend-react/nginx.conf` — SPA routing with `try_files`, reverse proxy to backend `/api/v1/` endpoints, gzip compression, security headers.

- **GitHub Actions CI** (`.github/workflows/`):
  - Automated test suite on push and pull request
  - Python 3.11 setup, dependency caching
  - Runs all 147 tests with coverage
  - Ruff linting and pyright type checking

- **Docker files**: `.dockerignore` for backend and frontend contexts.

---

## [1.0.0-rc.2] — 2026-07-12

### Release Milestone 1 — Architecture Stabilization

#### Added

- **Centralized configuration**: `app/core/config.py` with Pydantic `BaseSettings`, environment variable loading, caching via `@lru_cache`.

- **Application error hierarchy**: `ApplicationError` exception class with `error_code` field for structured error handling across all layers.

- **Health check endpoint**: `GET /api/v1/health` returning service status, database connectivity check, Ollama connectivity check.

- **Environment variable validation**: `.env.example` with all required and optional variables documented.

#### Changed

- **Configuration refactored**: All hardcoded values (database URL, Ollama URL, model names) moved to environment variables with sensible defaults.
- **Error handling unified**: Services now raise `ApplicationError` instead of generic exceptions; API layer catches and formats consistently.
- **Module organization**: `app/` restructured into clear layers — `models/`, `schemas/`, `repositories/`, `services/`, `api/`, `ai/`, `core/`, `database/`.

#### Removed

- Legacy configuration files and hardcoded paths.
- Unused utility modules.

---

## [0.2.0] — 2026-04-20

### Sprint 13 — AI Eligibility Engine

#### Added

- **Ollama LLM integration**: `app/ai/llm/ollama_llm_provider.py` — provider class wrapping Ollama API for text generation with configurable model, temperature, and max tokens.

- **Ollama embedding integration**: `app/ai/providers/ollama_embedding_provider.py` — provider class for generating text embeddings via Ollama's embedding API.

- **ChromaDB vector store**: `app/ai/vectorstores/chroma_vector_store.py` — ChromaDB wrapper with `add_texts`, `similarity_search`, `delete_collection`, and `count` methods.

- **RAG pipeline**: `app/ai/pipelines/rag_pipeline.py` — orchestrates retrieval, prompt augmentation, and generation stages.

- **Prompt template system**: `app/ai/prompts/` — structured prompt templates with role instructions, context placeholders, and JSON output format specifications.

- **Response validator**: `app/ai/utils/response_validator.py` — validates LLM JSON output against expected schemas, with retry logic for malformed responses.

- **Eligibility service**: `app/services/eligibility_service.py` — core business logic for AI assessment: loads refund context, retrieves policies, builds prompt, calls LLM, validates response.

- **Eligibility API endpoint**: `POST /api/v1/eligibility/assess` — accepts refund request ID, returns assessment with eligibility, confidence, reasoning, policy references, missing information, and next action.

- **Eligibility schemas**: `app/schemas/eligibility.py` — Pydantic models for assessment request, response, confidence breakdown, reasoning step, and policy reference.

- **Eligibility frontend page**: `frontend-react/src/features/eligibility/pages/` — React page with refund ID input, assessment results display, confidence meter component, reasoning step expandable list, policy reference cards.

- **Confidence meter component**: Shared UI component for visualizing AI confidence with color-coded gauge (low/medium/high).

---

## [0.1.2] — 2026-03-30

### Sprint 12 — Retrieval Engine

#### Added

- **Retrieval service**: `app/services/retrieval_service.py` — semantic search orchestration: embeds query, searches ChromaDB, reranks results.

- **Retrieval API endpoint**: `GET /api/v1/retrieval/search` — accepts query string, returns ranked results with similarity scores, source policy, page number, and chunk text.

- **Retrieval schemas**: `app/schemas/retrieval.py` — Pydantic models for search query, search result, and search response.

- **Embedding management API**: `POST /api/v1/embeddings/generate` — triggers embedding generation for all pending policy chunks.

- **Embedding status API**: `GET /api/v1/embeddings/status` — returns embedding status counts (pending, processing, completed, failed).

- **Retrieval frontend page**: `frontend-react/src/features/retrieval/pages/` — search interface with query input, ranked results list, similarity score badges, source attribution.

- **Embeddings frontend page**: `frontend-react/src/features/embeddings/pages/` — embedding dashboard with status overview, per-document progress, trigger button.

#### Changed

- Policy ingestion pipeline extended: after chunking, chunks are automatically queued for embedding.
- Search results include metadata (policy code, section title, page number, chunk index).

---

## [0.1.1] — 2026-03-15

### Sprint 11 — Policy Management

#### Added

- **Policy data model**: `app/models/domain.py` — `PolicyDocument` and `PolicyChunk` SQLAlchemy models with fields for metadata, content, and pipeline status.

- **Policy enums**: `app/models/enums.py` — `PolicyCategory` (refund, cancellation, baggage, travel, general), `PolicyStatus` (active, inactive, archived).

- **Policy repository**: `app/repositories/policy_repository.py` — CRUD operations for policy documents and chunks.

- **Policy service**: `app/services/policy_service.py` — document upload, parsing, chunking, pipeline status tracking.

- **Policy API endpoints**:
  - `POST /api/v1/policies/` — upload new policy document
  - `GET /api/v1/policies/` — list all policies
  - `GET /api/v1/policies/{id}` — get policy details
  - `GET /api/v1/policies/{id}/chunks` — list chunks for a policy
  - `DELETE /api/v1/policies/{id}` — archive/delete a policy

- **Policy schemas**: `app/schemas/policy.py` — Pydantic models for policy create, response, chunk response, pipeline status.

- **Policy frontend page**: `frontend-react/src/features/policies/pages/` — policy list with cards, upload dialog, pipeline status indicator.

- **PolicyCard component**: `frontend-react/src/features/policies/components/` — card showing title, category, status, version, effective date, pipeline progress.

- **PipelineStatus component**: Visual progress indicator showing 4 stages (uploaded, parsed, chunked, embedded).

- **ActionToolbar component**: Action bar with upload button, filter dropdown, refresh button.

- **Knowledge base frontend page**: `frontend-react/src/features/knowledge/pages/` — chunk browser with search, filter by policy, pagination.

---

## [0.1.0] — 2026-03-01

### Sprint 10 — Dashboard & Design System

#### Added

- **React + TypeScript project**: `frontend-react/` with Vite build tool, `tsconfig.json`, `vite.config.ts`.

- **shadcn/ui integration**: Component library configured via `components.json`, with primitives (Button, Card, Dialog, Input, Badge, Select, Table, Tabs).

- **App shell**: `Layout`, `Sidebar`, `Header` components with responsive design, navigation links, user menu placeholder.

- **Dashboard page**: `frontend-react/src/features/refunds/pages/` — refund request list with DataTable, StatCards, status distribution.

- **StatCard component**: Reusable metric card with icon, label, value, trend indicator.

- **DataTable component**: Generic sortable, filterable, paginated table.

- **App routing**: `App.tsx` with React Router routes for all feature pages.

- **API client**: `frontend-react/src/api/` — fetch-based API client with base URL configuration, error handling, response typing.

- **TypeScript types**: `frontend-react/src/types/` — shared type definitions for all API responses.

- **TypeScript utility functions**: `frontend-react/src/lib/` — date formatting, currency formatting, status badge color mapping.

- **CSS setup**: `index.css` with Tailwind CSS directives, global styles, CSS variables for theming.

- **Vite environment variables**: `.env`, `.env.example` with `VITE_API_BASE_URL`.

---

## [0.0.2] — 2026-02-15

### Sprint 06 — Testing & QA

#### Added

- **Testing infrastructure**: `tests/conftest.py` with shared fixtures, factory helpers, mock providers, and autouse `_patch_ai_deps` fixture.

- **Unit tests (101)**: Isolated tests for services, repositories, utilities, and AI components:
  - `test_eligibility_service.py` — assessment logic, edge cases, error handling
  - `test_refund_service.py` — refund lifecycle, status transitions
  - `test_policy_repository.py` — CRUD operations, filtering
  - `test_policy_service.py` — upload, chunking, pipeline
  - `test_document_service.py` — document processing
  - `test_knowledge_service.py` — knowledge base queries
  - `test_code_review_service.py` — code review functionality
  - `test_response_validator.py` — JSON validation, retry logic
  - `test_prompt_builder.py` — prompt construction, formatting

- **Integration tests (38)**: FastAPI TestClient tests for all API endpoints:
  - `test_eligibility_api.py` — eligibility endpoint with mocked AI
  - `test_policies_api.py` — policy CRUD and upload
  - `test_refunds_api.py` — refund request lifecycle
  - `test_retrieval_api.py` — search endpoint
  - `test_embeddings_api.py` — embedding generation endpoint
  - `test_documents_api.py` — document management
  - `test_knowledge_api.py` — knowledge base browsing
  - `test_health_api.py` — health check endpoint

- **End-to-end tests (4)**: Full workflow scenarios:
  - `test_full_eligibility_workflow.py` — create refund → assess → verify result
  - `test_policy_ingestion_workflow.py` — upload → chunk → embed → search

- **Database tests (4)**: Seed data verification:
  - `test_seed_data.py` — verifies all seed entities exist and have valid relationships

- **Factory helpers**:
  - `make_passenger()` — passenger test data builder
  - `make_booking()` — booking test data builder
  - `make_refund_request()` — refund request test data builder
  - `make_policy_document()` — policy document test data builder
  - `make_policy_chunk()` — policy chunk test data builder

- **Seeded fixtures**:
  - `seeded_passenger` — persisted passenger entity
  - `seeded_booking` — persisted booking linked to passenger
  - `seeded_refund` — persisted refund request linked to passenger and booking
  - `seeded_policy` — persisted policy document
  - `seeded_chunk` — persisted policy chunk linked to policy

- **Mock provider fixtures**:
  - `mock_llm_provider` — returns configurable JSON assessment strings
  - `mock_embedding_provider` — returns dummy embedding vectors
  - `mock_vector_store` — returns configurable search results

- **Pytest configuration**: `pytest.ini` with test discovery paths, markers, and warning filters.

#### Changed

- AI dependencies abstracted behind provider interfaces for testability.
- All services refactored to accept dependencies via constructor injection.
- `Base.metadata.drop_all`/`create_all` in `db_session` fixture for isolated test databases.

---

## [0.0.1] — 2026-01-20

### Sprint 04-05 — Core + Frontend

#### Added

- **Refund service**: `app/services/refund_service.py` — refund request lifecycle management, status transitions, validation rules.

- **Refund calculation service**: `app/services/refund_calculation_service.py` — fare calculation logic: base fare, taxes, fees, penalties, refundable amount computation.

- **Document service**: `app/services/document_service.py` — document upload, validation, storage, retrieval.

- **Code review service**: `app/services/code_review_service.py` — AI-powered code review functionality.

- **Knowledge service**: `app/services/knowledge_service.py` — knowledge base query and management.

- **Refund API endpoints**:
  - `GET /api/v1/refunds/` — list refund requests
  - `GET /api/v1/refunds/{id}` — get refund details
  - `POST /api/v1/refunds/` — create refund request
  - `PATCH /api/v1/refunds/{id}/status` — update refund status

- **Document API endpoints**: Upload, list, download documents.

- **Admin API endpoints**: `app/api/v1/admin.py` — system administration routes.

- **Pydantic schemas**: `app/schemas/` — `refund_feature.py`, `document.py`, `common.py`, `code_review.py`, `knowledge.py`, `embedding.py`.

- **Frontend feature pages**: `frontend-react/src/features/` — `documents/`, `refunds/` page implementations.

- **Error handling middleware**: `app/middleware/` — CORS middleware, request logging, error formatting.

---

## [0.0.0] — 2026-01-06

### Sprint 03 — Backend Foundation

#### Added

- **Project scaffolding**: FastAPI application skeleton with `main.py`, directory structure for all layers.

- **Database configuration**: `app/database/database.py` — SQLAlchemy engine, `SessionLocal`, `Base` declarative base, `initialize_database` startup function.

- **ORM models**: `app/models/domain.py` — `Passenger`, `Booking`, `RefundRequest`, `StatusHistory` SQLAlchemy models with relationships and column definitions.

- **Enum definitions**: `app/models/enums.py` — `RefundStatus`, `EligibilityStatus`, `UserRole`, `AIConfidence`, `DocumentType`, `UploadStatus`, `ValidationStatus`, `AssignmentStatus`, `ReminderStatus`.

- **Model mixins**: `app/models/mixins.py` — timestamp mixin (`created_at`, `updated_at`), audit mixin (`created_by`, `updated_by`, `actor_role`).

- **Base repository**: `app/repositories/base.py` — generic CRUD base class `BaseRepository[T]` with `get_by_id`, `get_all`, `create`, `update`, `delete` methods.

- **Domain logic**: `app/domain/` — business rule definitions and domain event handling.

- **Infrastructure layer**: `app/infrastructure/` — external service integrations skeleton.

- **Utils module**: `app/utils/` — shared utility functions.

- **Core dependencies**: `app/core/dependencies.py` — `get_database_session` dependency for route injection.

- **Database migration**: Automatic table creation on startup via `Base.metadata.create_all`.

- **Logging configuration**: Structured logging setup in `app/core/` with configurable log levels.

---

## Known Limitations

- **No authentication**: The platform currently has no user authentication or role-based access control. All endpoints are publicly accessible. Planned for future release.
- **SQLite concurrency**: SQLite supports only one concurrent writer. This is acceptable for single-server deployments but not for horizontal scaling. Migration to PostgreSQL is planned.
- **No pagination on list endpoints**: Some list endpoints return all results without pagination. This will be addressed with limit/offset parameters.
- **Limited AI model support**: Only Ollama-based LLM and embedding providers are implemented. Provider interface exists but OpenAI/Anthropic adapters are not yet built.
- **Prompt templates not externalized**: Current prompt templates are hardcoded in Python modules. External YAML/JSON template files are planned.
- **No document OCR**: Uploaded ticket PDFs are stored but not automatically parsed. OCR-based data extraction is planned.
- **Limited test coverage for frontend**: The 147 tests cover only the backend. Frontend component and integration tests are not yet implemented.
- **No CI/CD for frontend**: GitHub Actions CI runs backend tests only. Frontend build and lint checks are not automated.

---

## Documentation

Documentation for this release (RM4 — v1.0.0):

| Document | Location | Description |
|---|---|---|
| Developer Guide | `docs/developer/getting_started.md` | Setup, architecture, coding standards, testing, API/Provider/Prompt guides |
| Project Summary | `docs/portfolio/project_summary.md` | Portfolio-ready overview, resume bullets, interview prep, elevator pitches |
| Screenshot Guide | `docs/images/README.md` | 9 screenshot specifications for documentation |
| Demo Script | `docs/demo/demo_script.md` | 5-minute walkthrough with Sarah Johnson scenario |
| Changelog | `CHANGELOG.md` | This file — full release history |
| Agent Context | `AGENTS.md` | AI agent instructions for project maintenance |
| Project Roadmap | `PROJECT_ROADMAP.md` | Future milestones and feature planning |
| README | `README.md` | Project overview and quick start |

---

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html/).
