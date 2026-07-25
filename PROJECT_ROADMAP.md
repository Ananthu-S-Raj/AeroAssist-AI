# AeroAssist AI — Project Roadmap

## Project Vision

AeroAssist AI is an AI-powered airline refund eligibility and case readiness platform that enables customer service and refund operations teams to capture, validate, assess, and track refund requests through a guided workflow with AI-assisted decision support.

The platform demonstrates an enterprise-style, AI-first SDLC approach in a hackathon context while delivering working software, traceability, testing evidence, and demo-ready operational workflows.

## Goals

- Provide an end-to-end refund intake and validation workflow
- Deliver AI-assisted eligibility and readiness summaries with mock fallback
- Offer operational dashboard and case tracking
- Support demo readiness via seeded scenarios (Sarah Johnson use case)
- Include AI Code Review Agent for source quality analysis
- Maintain full SDLC traceability from requirements through testing

## Functional Flow Summary

1. **Refund Intake** — User captures passenger, booking, and payment details via guided form
2. **Validation** — System validates PNR format, ticket number, email, and required fields
3. **AI Assessment** — AI generates eligibility and readiness summaries (OpenAI or Gemini, with mock fallback)
4. **Calculation** — Refund amount computed using cancellation policy rules
5. **Assignment** — Case routed to operational team based on readiness
6. **Dashboard & Tracking** — Operations team reviews cases, inspects details, triggers re-validation
7. **Code Review** — Separate agent scans source for quality, security, and readability findings

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                  Frontend (React + TypeScript)               │
│  React 19 · TanStack Query v5 · React Router v7 · shadcn/ui │
│  Tailwind CSS 4 · Vite · Axios                              │
│  /dashboard | /refunds | /policies | /retrieval | /eligibility │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP (Axios, /api/v1/)
┌────────────────────────▼────────────────────────────────────┐
│                   FastAPI Backend (REST API)                 │
│   /api/v1/                                                  │
│   ├── /health, /version, /                                  │
│   ├── /refunds (CRUD + validate)                            │
│   ├── /refunds/{id}/documents (CRUD)                        │
│   ├── /policies (CRUD + activate/archive)                   │
│   ├── /policies/{id}/chunks (ingest/list/delete)            │
│   ├── /policies/{id}/embeddings (generate/delete/status)    │
│   ├── /retrieval/search (semantic search)                   │
│   ├── /eligibility/assess (RAG-based AI assessment)         │
│   ├── /admin/seed-data                                      │
│   └── /code-review                                          │
├─────────────────────────────────────────────────────────────┤
│   Middleware: CORS · RequestContext · RequestLogging        │
│   Exception Handlers: Global + Specific                     │
├─────────────────────────────────────────────────────────────┤
│   Services                                                  │
│   ├── RefundService — CRUD orchestration + validation       │
│   ├── EligibilityService — RAG-based AI assessment (Ollama) │
│   ├── PolicyService — policy lifecycle                      │
│   ├── DocumentService — refund document management          │
│   ├── KnowledgeService — chunk ingestion                    │
│   ├── EmbeddingService — vector embedding pipeline          │
│   ├── RetrievalService — semantic search                    │
│   ├── RefundCalculationService — refund math                │
│   └── CodeReviewService — source quality scanner            │
├─────────────────────────────────────────────────────────────┤
│   AI Layer                                                  │
│   ├── OllamaLLMProvider — LLM inference                     │
│   ├── OllamaEmbeddingProvider — text embedding              │
│   ├── ChromaVectorStore — vector database                   │
│   ├── SemanticQueryStrategy — query building                │
│   ├── SimilarityReranker — deduplication + sorting          │
│   └── PromptBuilder + ResponseValidator — prompt mgmt       │
├─────────────────────────────────────────────────────────────┤
│   Repositories (SQLAlchemy)                                  │
│   ├── PassengerRepository · BookingRepository               │
│   ├── RefundRepository                                       │
│   ├── PolicyRepository · KnowledgeRepository                 │
│   └── DocumentRepository                                     │
├─────────────────────────────────────────────────────────────┤
│   Database                                                  │
│   SQLite · SQLAlchemy ORM · Auto-migration on schema        │
│   staleness · Seeded demo data                              │
└─────────────────────────────────────────────────────────────┘
```

## Technology Stack

### Backend
- **Runtime:** Python 3.11+
- **Framework:** FastAPI
- **Validation:** Pydantic v2, Pydantic Settings
- **ORM:** SQLAlchemy 2.0
- **Server:** Uvicorn
- **Database:** SQLite
- **Configuration:** python-dotenv
- **Vector Store:** ChromaDB
- **AI Client:** HTTP (requests) for Ollama

### Frontend
- **Framework:** React 19
- **Language:** TypeScript
- **Build Tool:** Vite
- **Styling:** Tailwind CSS 4
- **State Management:** TanStack React Query v5
- **Routing:** React Router v7
- **UI Components:** shadcn/ui
- **HTTP Client:** Axios

### AI / Integration
- **Primary AI:** Ollama (local LLM via REST API)
- **Embedding Model:** Ollama `nomic-embed-text`
- **Vector Store:** ChromaDB (persistent)
- **Secondary AI:** OpenAI-compatible API (`openai` library)
- **Fallback:** Deterministic mock AI logic

### Quality and SDLC
- Functional test catalog (120 test cases)
- End-to-end traceability matrix
- AI Code Review Agent (static analysis)

## Coding Standards

- Python 3.11+ with type hints throughout
- Pydantic schemas for all request/response contracts
- SQLAlchemy ORM with DeclarativeBase models
- Services follow single-responsibility pattern
- Repositories encapsulate data access
- JSON-structured logging for all services
- Environment-driven configuration via `Settings` class
- No hard-coded secrets or endpoints in source

## API Standards

- All responses wrapped in `SuccessResponse`/`ErrorResponse` envelopes
- Versioned via `/api/v1/` prefix
- Standard error codes: `APPLICATION_ERROR`, `DATABASE_ERROR`, `AI_SERVICE_ERROR`, `VALIDATION_ERROR`
- Pagination via `PaginatedResponse` where applicable
- OpenAPI docs auto-generated at `/docs` and `/redoc`
- CORS configured via environment variables
- Request IDs tracked via `X-Request-ID` header

## AI Strategy

### Architecture
- **EligibilityService** — RAG-based eligibility engine using Ollama LLM, vector-retrieved policy context, structured prompt templates, and JSON response validation
- **ValidationService** — Uses OpenAI-compatible client for case readiness analysis, falls back to rule-based mock
- **CodeReviewService** — Rule-based static analysis (AST parsing, regex patterns); no AI dependency

### RAG Pipeline
1. Policy PDF → Chunk → Embed (Ollama `nomic-embed-text`) → Store (ChromaDB)
2. Refund request → Semantic query → Embed → Vector search → Rerank
3. Retrieved chunks + case details → System prompt (role + instructions + output schema) + User prompt (policy context + case)
4. LLM (Ollama `qwen2.5:7b`) → Structured JSON → Validate → Persist

### Principles
- AI outputs are advisory only, never auto-decisioning
- All AI interactions include confidence scoring
- Every policy reference must cite a real chunk_id from the retrieval step
- Mock fallback ensures demo reliability without live AI endpoints

### Providers
- **Ollama** (`qwen2.5:7b` default) — eligibility assessment via `EligibilityService`
- **Ollama** (`nomic-embed-text` default) — embedding generation for RAG pipeline
- **OpenAI-compatible** (`gpt-4o-mini` default) — validation summaries via `ValidationService`
- **Mock** — deterministic fallback when no LLM endpoint is available

## RAG Roadmap

Retrieval-Augmented Generation (RAG) is implemented in the current architecture.

### Current Implementation
- **Policy Retrieval:** Policy PDFs are chunked, embedded (Ollama `nomic-embed-text`), and stored in ChromaDB. The retrieval pipeline uses `SemanticQueryStrategy`, `OllamaEmbeddingProvider`, `ChromaVectorStore.similarity_search()`, and `SimilarityReranker`.
- **Prompt Augmentation:** Retrieved policy chunks are injected into the user prompt template alongside case details and uploaded document context.
- **Eligibility Assessment:** The `EligibilityService` combines retrieved policy context, a structured system prompt (role + instructions + output schema), and an Ollama LLM call to produce a validated JSON assessment.

### Future RAG Considerations
- **Case Context:** Retrieve similar resolved cases to inform AI assessment
- **Dynamic Knowledge:** Index airline fare rules, regulatory documents, and historical decisions
- **Hybrid Search:** Add keyword-based search alongside semantic search

## Sprint Roadmap

| Sprint | Focus | Deliverables |
|--------|-------|-------------|
| Sprint 01 | Foundation | Project charter, FRD, architecture, DB design, story-to-spec, wireframes, enterprise specs |
| Sprint 02 | Documentation | Roadmap, ADRs, standards, prompt templates, README update, documentation review |
| Sprint 03 | Core Backend | FastAPI foundation, models, schemas, repositories, services, API routes |
| Sprint 04 | AI Integration | Gemini integration, OpenAI client, mock fallback, prompt engineering |
| Sprint 05 | Frontend | Vanilla JS pages, dashboard, intake form, tracking, code review UI |
| Sprint 06 | Testing & QA | 120 functional test cases, traceability matrix, quality review, demo validation |
| Sprint 10 | Dashboard & Design System | React project setup, shadcn/ui, StatCard, StatusBadge, DataTable, DashboardPage with live APIs |
| Sprint 11 | Policy & Knowledge Management | PolicyCard, PipelineStatus, UploadDialog, ConfirmationDialog, ActionToolbar, full policy lifecycle UI |
| Sprint 12 | Retrieval Engine | VectorStore.similarity_search(), retrieval schemas, RetrievalService, POST /retrieval/search, RetrievalPage |
| Sprint 13 | AI Eligibility Engine | LLMProvider/OllamaLLMProvider, EligibilityService, PromptBuilder, ResponseValidator, POST /eligibility/assess, EligibilityPage |
| RM1 | Architecture Stabilization | Dead code removal, canonical AI flow, router cleanup, config validation, upload limits, path cleanup, dependency cleanup, documentation update |

## Product Backlog

- [x] Project Charter (CHR-001)
- [x] Functional Requirements Document (FRD v1.1.0)
- [x] Solution Architecture
- [x] Application & Technical Architecture
- [x] Database Design & Data Model
- [x] Story-to-Spec Decomposition
- [x] Wireframes/UI assets
- [x] Enterprise SPECS (YAML)
- [x] Working Software (backend + frontend)
- [x] AI Code Review Agent
- [x] Functional Test Cases (120)
- [x] Traceability Matrix
- [x] Quality Review Report
- [x] RAG-based policy retrieval
- [x] Document upload for refund evidence
- [x] Architecture stabilization (RM1)
- [ ] Authentication & Role-Based Access Control
- [ ] Richer airline policy integration
- [ ] Observability and audit dashboards
- [ ] CI/CD automation
- [ ] Production deployment packaging
- [ ] Expanded automated test execution

## Decision Log

| ID | Decision | Status | Date |
|----|----------|--------|------|
| ADR-0001 | Use FastAPI as backend framework | Accepted | 2026-07-24 |
| ADR-0002 | Use React as frontend framework | Superseded | 2026-07-24 |
| ADR-0002a | Use Vanilla JS (ES6+) for frontend | Accepted | 2026-07-24 |
| ADR-0003 | Use SQLite for database | Accepted | 2026-07-24 |
| ADR-0004 | Use RAG pattern | Proposed | 2026-07-24 |
| ADR-0005 | Use Ollama for AI | Proposed | 2026-07-24 |

## Definition of Done

A task or sprint is complete when:

1. All acceptance criteria are met
2. Documentation is updated to reflect the implementation
3. No regressions in existing functionality
4. Code follows project coding standards
5. AI outputs remain advisory (no auto-decisioning)
6. Traceability is maintained (requirements → implementation → tests)
7. Review findings are documented (if applicable)
