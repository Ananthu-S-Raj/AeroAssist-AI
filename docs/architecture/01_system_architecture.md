# System Architecture

## High-Level Overview

AeroAssist AI is an AI-powered airline refund processing platform. It follows a **layered backend architecture** (FastAPI) with a **React/TypeScript frontend**, connected via REST API. The AI subsystem implements a **Retrieval-Augmented Generation (RAG)** pipeline over airline policy documents, enabling intelligent eligibility assessment, refund calculation, and case management.

---

## System Context Diagram

```mermaid
C4Context
  Person(customer, "Customer Service Agent", "Processes refund requests for passengers")
  Person(passenger, "Airline Passenger", "Submits refund requests")

  System_Boundary(aeroassist, "AeroAssist AI Platform") {
    System(frontend, "React Frontend", "UI for case management, policy ingestion, eligibility review")
    System(backend, "FastAPI Backend", "REST API, layered service architecture, RAG pipeline")
    System(ollama, "Ollama Server", "Local LLM (qwen2.5:7b) + Embeddings (nomic-embed-text)")
  }

  Rel(customer, frontend, "Uses", "HTTPS/80")
  Rel(passenger, frontend, "Submits via", "HTTPS/80")
  Rel(frontend, backend, "API calls", "REST/8000")
  Rel(backend, ollama, "LLM + Embeddings", "HTTP/11434")

  UpdateLayoutConfig($c4ShapeInRow="3", $c4BoundaryInRow="2")
```

---

## Layered Architecture Diagram

```mermaid
graph TB
  subgraph "Client Layer"
    FE["React/TypeScript Frontend<br/>Port 80 (Nginx)"]
  end

  subgraph "API Layer"
    ROUTER["FastAPI Router (/api/v1)"]
    MW["Middleware Chain<br/>CORS → RequestContext → RequestLogging"]
    EXC["Global Exception Handlers<br/>ApplicationError → DatabaseError → AIServiceError → ValidationError"]
  end

  subgraph "Service Layer"
    RS["RefundService"]
    VS["ValidationService"]
    ES["EligibilityService"]
    RTS["RetrievalService"]
    PS["PolicyService"]
    DS["DocumentService"]
    KS["KnowledgeService"]
    EDS["EmbeddingService"]
    RCS["RefundCalculationService"]
    CRS["CodeReviewService"]
  end

  subgraph "Repository Layer"
    BR["BaseRepository[ModelType]<br/>→ add, commit, rollback, refresh"]
    PR["PassengerRepository"]
    BKR["BookingRepository"]
    RFR["RefundRepository"]
    PLR["PolicyRepository"]
    DCR["DocumentRepository"]
    KNR["KnowledgeRepository"]
  end

  subgraph "Database Layer"
    DB[(SQLite via SQLAlchemy<br/>17 Tables)]
  end

  subgraph "AI / RAG Layer"
    SQ["SemanticQueryStrategy"]
    EP["OllamaEmbeddingProvider<br/>nomic-embed-text"]
    CVS["ChromaVectorStore"]
    SR["SimilarityReranker"]
    PB["PromptBuilder"]
    OLP["OllamaLLMProvider<br/>qwen2.5:7b"]
    RV["ResponseValidator"]
  end

  FE --> ROUTER
  ROUTER --> MW
  MW --> EXC

  ROUTER --> RS
  ROUTER --> PS
  ROUTER --> DS
  ROUTER --> KS
  ROUTER --> CRS

  RS --> VS
  RS --> RCS
  RS --> ES
  RS --> PR
  RS --> BKR
  RS --> RFR

  ES --> PB
  ES --> RTS
  ES --> OLP
  ES --> RV

  RTS --> SQ
  RTS --> EP
  RTS --> CVS
  RTS --> SR

  EDS --> EP
  EDS --> CVS
  EDS --> PLR
  EDS --> KNR

  PR --> BR
  BKR --> BR
  RFR --> BR
  PLR --> BR
  DCR --> BR
  KNR --> BR

  BR --> DB
```

---

## Request Flow

```mermaid
sequenceDiagram
  participant Client as React Frontend
  participant API as FastAPI Router
  participant MW as Middleware
  participant SVC as Service Layer
  participant REPO as Repository Layer
  participant DB as SQLite Database
  participant AI as AI/RAG Layer
  participant Ollama as Ollama Server

  Client->>API: POST /api/v1/refunds
  API->>MW: CORS → RequestContext → RequestLogging
  MW->>SVC: RefundService.create_refund()
  SVC->>REPO: PassengerRepository.create()
  SVC->>REPO: BookingRepository.create_or_update()
  SVC->>REPO: RefundRepository.create()
  SVC->>SVC: RefundCalculationService.calculate_refund()
  SVC->>REPO: RefundRepository.add_validation_result()
  SVC->>REPO: RefundRepository.add_audit_log()
  SVC->>REPO: commit()
  SVC->>SVC: EligibilityService.assess()
  SVC->>AI: RetrievalService.search()
  AI->>AI: SemanticQueryStrategy.build()
  AI->>Ollama: POST /api/embed (nomic-embed-text)
  Ollama-->>AI: Embedding vectors
  AI->>AI: ChromaVectorStore.similarity_search()
  AI->>AI: SimilarityReranker.rerank()
  AI->>AI: PromptBuilder.build(system.md + user.md)
  AI->>Ollama: POST /api/generate (qwen2.5:7b)
  Ollama-->>AI: LLM response
  AI->>AI: ResponseValidator.validate()
  AI-->>SVC: EligibilityResponse
  SVC->>REPO: RefundRepository.add_eligibility_assessment()
  SVC->>REPO: commit() & refresh()
  SVC-->>API: RefundResponse
  API-->>Client: 200 JSON Response
```

---

## Component Interaction Matrix

| Component | Depends On | Responsibility |
|---|---|---|
| `RefundService` | PassengerRepo, BookingRepo, RefundRepo, ValidationService, RefundCalculationService, EligibilityService | Orchestrates full refund lifecycle |
| `EligibilityService` | RefundRepo, RetrievalService, OllamaLLMProvider, PromptBuilder, ResponseValidator | AI-powered eligibility assessment |
| `RetrievalService` | EmbeddingProvider, VectorStore, QueryStrategy, Reranker | Semantic policy retrieval |
| `EmbeddingService` | EmbeddingProvider, VectorStore, PolicyRepo, KnowledgeRepo | Policy chunk → vector embedding pipeline |
| `ValidationService` | — | Field-level validation + AI mode fallback |
| `RefundCalculationService` | — | Business rule calculation engine |
| `PolicyService` | PolicyRepo | Policy document upload & lifecycle |
| `DocumentService` | DocumentRepo | Passenger document upload & lifecycle |
| `KnowledgeService` | KnowledgeRepo, PolicyRepo | PDF → chunks ingestion |
| `CodeReviewService` | — | Static code analysis for development tooling |

---

## Technology Stack

| Layer | Technology | Version / Detail |
|---|---|---|
| **Backend Runtime** | Python 3.11 | `python:3.11-slim` Docker image |
| **Framework** | FastAPI | Lifespan events, Pydantic v2 validation |
| **ORM** | SQLAlchemy 2.x | Declarative mapping, joinedload, session-per-request |
| **Database** | SQLite | File-based, `check_same_thread=False`, auto-migration |
| **API Client (Backend → Ollama)** | `requests` | HTTP POST to `/api/generate` and `/api/embed` |
| **Vector Store** | ChromaDB | Persistent client, cosine similarity |
| **LLM** | Ollama `qwen2.5:7b` | Local LLM via `ollama/ollama:latest` |
| **Embedding Model** | Ollama `nomic-embed-text` | Local embeddings via Ollama |
| **Frontend** | React 19, TypeScript 6 | Vite 8 build, Tailwind CSS 4 |
| **Frontend State** | TanStack Query 5 | Server state, caching, auto-refetch |
| **Frontend Routing** | React Router 7 | `createBrowserRouter` |
| **API Client (Frontend)** | Axios | Interceptors for request ID + error handling |
| **Container Runtime** | Docker Compose | 3 services, 4 volumes, health checks |
| **CI/CD** | GitHub Actions | Python pytest + TypeScript check + build |
