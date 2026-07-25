# AeroAssist AI — Project Summary

## Project Summary

AeroAssist AI is a full-stack, AI-powered airline refund eligibility platform that automates the assessment and processing of passenger refund requests using retrieval-augmented generation (RAG). The system leverages a FastAPI backend with a clean hexagonal architecture — comprising models, schemas, repositories, services, and API routes — paired with a React + TypeScript frontend built on shadcn/ui components. At its core, AeroAssist AI uses local AI models served through Ollama (llama3.2 for LLM inference and nomic-embed-text for embeddings) to semantically retrieve relevant policy documents from a ChromaDB vector store, augment prompts with policy context, and produce structured JSON assessments with confidence scoring, reasoning steps, and cited policy references. The platform manages the full lifecycle of refund requests, policy documents (upload, chunking, embedding, search), and AI-driven eligibility determination. Testing encompasses 147 tests across unit, integration, e2e, and database layers, with a comprehensive mocking strategy that patches AI dependencies at every import path to enable deterministic, network-free testing. The application is containerized with Docker Compose across three services (Ollama, backend, frontend) with health checks, persistent volumes, and GitHub Actions CI for automated testing on push.

## Architecture Highlights

### Clean Architecture (Hexagonal)

The backend is organized in concentric layers that enforce dependency direction: **Models** (ORM definitions) → **Repositories** (data access) → **Services** (business logic) → **API Routes** (HTTP interface). Outer layers depend on inner layers; inner layers never depend on outer layers.

```
API Routes  →  Services  →  Repositories  →  Models
                        ↕
              AI Layer (LLM, Embeddings, Vector Store)
```

Each layer is independently testable. Services are constructed with injected dependencies, making them verifiable with mocked repositories and AI providers in unit tests.

### Repository Pattern

All database access flows through repository classes that inherit from `BaseRepository[T]`. This abstraction layer:
- Centralizes query logic (avoiding scattered ORM queries)
- Simplifies testing (repositories are mocked at the boundary)
- Provides a consistent API (`get_by_id`, `get_all`, `create`, `update`, `delete`)

### Dependency Injection

FastAPI's `Depends` and `Annotated` pattern is used throughout:
- `get_database_session` provides a per-request SQLAlchemy session
- Service classes receive dependencies through constructor injection
- Tests override dependencies via `app.dependency_overrides`

### RAG Pipeline

The Retrieval-Augmented Generation pipeline works in four stages:

1. **Ingestion**: Policy PDFs are uploaded, parsed into text chunks, embedded via Ollama, and stored in ChromaDB
2. **Retrieval**: When a refund request is assessed, the system embeds the query and performs similarity search against ChromaDB
3. **Augmentation**: Retrieved policy chunks are injected into a structured prompt template alongside refund request context
4. **Generation**: The LLM produces a JSON response with eligibility verdict, confidence score, reasoning, and policy citations

## Engineering Decisions

| Decision | Choice | Rationale |
|---|---|---|
| **Web Framework** | FastAPI | Async support, automatic OpenAPI/Swagger, Pydantic integration, dependency injection built-in. Faster to develop with than Flask for typed APIs. |
| **Database** | SQLite | Zero-configuration, file-based, sufficient for single-server deployment. Avoids PostgreSQL operational overhead for this scale. |
| **AI Provider** | Ollama (local) | Privacy-sensitive passenger data never leaves the machine. No API costs. Fully offline capable. Models run locally via Docker. |
| **Vector Store** | ChromaDB | Lightweight, persistent, Python-native. Integrates easily with Ollama embeddings. No need for a separate Pinecone/Weaviate service. |
| **Frontend** | React + shadcn/ui | shadcn/ui provides accessible, customizable components that are copied (not installed as a dependency), giving full control over styling with Tailwind CSS. |
| **Build Tool** | Vite | Fast HMR, optimized production builds, native TypeScript/JSX support. |
| **Containerization** | Docker Compose | Three-service architecture with health checks, persistent volumes, and network isolation. Single `docker compose up` for full stack. |
| **Testing** | pytest + pytest-cov | Parameterized fixtures, autouse mocks, coverage reports. 147 tests across four categories. |
| **CI/CD** | GitHub Actions | Automated test suite on push, linting, build verification. |

## AI Features

### RAG-Based Eligibility Assessment

The flagship feature. When a refund request is submitted, the system:
1. Loads the refund request details (passenger info, booking data, cancellation reason)
2. Queries ChromaDB for semantically relevant policy documents
3. Constructs a structured prompt with the refund context and policy text
4. Sends the prompt to Ollama (llama3.2) for generation
5. Parses and validates the JSON response (eligibility, confidence, reasoning, references)
6. Displays results with a confidence meter, step-by-step reasoning, and cited policy sections

### Semantic Search

Users can search the knowledge base using natural language queries. The system embeds the query and performs cosine similarity search against all policy chunks in ChromaDB, returning results ranked by relevance score.

### Prompt Engineering

Prompts are carefully crafted templates stored in the `app/ai/prompts/` module. Each template includes:
- Clear role instructions for the LLM
- Structured context placeholders (`{refund_context}`, `{policy_context}`)
- Explicit output format specifications (JSON schema)
- Chain-of-thought reasoning instructions

### JSON Response Validation

LLM outputs are validated against expected Pydantic-like schemas using `ResponseValidator`. This ensures the AI produces parsable, structurally correct responses before they reach the application layer. Invalid responses trigger retry or fallback logic.

## RAG Features

### Policy Chunking

When a policy document is uploaded, it is split into overlapping text chunks with metadata (page number, section title, chunk index). Chunk boundaries respect paragraph and section breaks to maintain semantic coherence.

### Vector Embeddings

Each chunk is embedded using Ollama's `nomic-embed-text` model into a 768-dimensional vector. Embeddings are stored in ChromaDB with chunk metadata for traceability.

### Similarity Search

ChromaDB's built-in cosine similarity search returns the top-k most relevant chunks for a given query embedding. The system uses a configurable threshold (default top 5) and returns similarity scores alongside chunk text.

### Reranking

Search results can be reranked using cross-encoder scoring for improved precision. The reranker evaluates each retrieved chunk against the query directly, producing a refined relevance score.

### Prompt Augmentation

Retrieved policy chunks are injected into the LLM prompt as structured context. The prompt instructs the model to cite specific policy references in its reasoning, enabling transparent, auditable AI decisions.

## Challenges Solved

### Thread-Safe SQLite Testing

**Problem**: FastAPI `TestClient` runs requests in worker threads. SQLite's `SingletonThreadPool` creates separate in-memory databases per thread, causing "no such table" errors.

**Solution**: Use a temporary file-based SQLite database (`NamedTemporaryFile`) for tests. The file path is shared across threads, ensuring all workers access the same database.

### AI Dependency Mocking

**Problem**: Module-level `from ... import ...` in Python creates a local reference at import time. Patching only the source module does not affect modules that already imported the class.

**Solution**: Patch at every import path — source module, service modules, and API modules. The `_patch_ai_deps` autouse fixture in `conftest.py` patches `OllamaLLMProvider`, `OllamaEmbeddingProvider`, and `ChromaVectorStore` at 12 distinct import paths.

### RAG Pipeline Integration

**Problem**: Tying together LLM inference, vector search, prompt construction, and response validation into a reliable, testable pipeline.

**Solution**: Each component is abstracted behind an interface (provider protocol class). The pipeline is orchestrated by `EligibilityService`, which receives all dependencies through constructor injection and is fully testable with mocks.

### Multi-Stage Docker Build

**Problem**: The frontend build requires Node.js, but the production image should be minimal. The backend Python image was growing unnecessarily large.

**Solution**: Multi-stage Dockerfile for the frontend (Vite build → Nginx serve). The backend uses a slim Python image. Docker Compose orchestrates three containers with health checks and dependency ordering.

### ApplicationError Error Codes

**Problem**: Standard exceptions do not carry structured error information for API consumers.

**Solution**: Custom `ApplicationError` exception with `error_code` field. Tests use `pytest.raises(ApplicationError) as exc_info; assert exc_info.value.error_code == "CODE"` instead of brittle string matching.

## Testing Statistics

| Category | Count | Coverage |
|---|---|---|
| **Unit Tests** | 101 | Isolated service, repository, and utility tests with mocked dependencies |
| **Integration Tests** | 38 | API endpoint tests via FastAPI TestClient with real database |
| **End-to-End Tests** | 4 | Full user workflow scenarios |
| **Database Tests** | 4 | Seed data verification |
| **Total** | **147** | Comprehensive coverage across all layers |

Testing infrastructure includes:
- Autouse AI dependency mocking (`_patch_ai_deps` at 12 import paths)
- Reusable factory helpers (`make_passenger`, `make_booking`, `make_refund_request`, `make_policy_document`, `make_policy_chunk`)
- Pre-seeded database fixtures (`seeded_passenger`, `seeded_booking`, `seeded_refund`, `seeded_policy`, `seeded_chunk`)
- File-based SQLite for thread-safe TestClient execution

## Deployment

### Docker Compose Architecture

```
┌─────────────────────────────────────────────┐
│               aeroassist-net                  │
│                                               │
│  ┌──────────┐    ┌──────────┐  ┌──────────┐ │
│  │  Ollama   │◄───│ Backend  │◄─│ Frontend │ │
│  │ :11434   │    │ :8000    │  │ :80      │ │
│  └──────────┘    └──────────┘  └──────────┘ │
│       │               │              │       │
│  ollama_models  sqlite_data        │       │
│                  uploads           │       │
│                  chroma_data       │       │
└─────────────────────────────────────────────┘
```

### Services

| Service | Image/Base | Port | Health Check | Depends On |
|---|---|---|---|---|
| **ollama** | `ollama/ollama:latest` | 11434 (internal) | `ollama list` | — |
| **backend** | `python:3.11-slim` | 8000 | `curl /health` | ollama (healthy) |
| **frontend** | `nginx:alpine` | 80 | `curl /health` | backend (healthy) |

### Volumes

| Volume | Purpose |
|---|---|
| `ollama_models` | Persist downloaded AI models |
| `sqlite_data` | Persist SQLite database file |
| `uploads` | Persist uploaded policy PDFs and user files |
| `chroma_data` | Persist ChromaDB vector index |

### CI/CD (GitHub Actions)

The CI pipeline runs on every push:
1. Checkout code
2. Set up Python 3.11
3. Install dependencies
4. Run all 147 tests with `pytest --cov=app --cov-report=term-missing`
5. Lint with Ruff and pyright

## Future Enhancements

### Authentication & Authorization
- JWT-based authentication with role-based access control (passenger, agent, reviewer, admin)
- OAuth2 integration with social login providers

### OCR Document Processing
- Automated extraction of ticket details from uploaded PDFs and images using OCR
- Intelligent document classification (passport, ticket, medical certificate)

### Observability
- Structured logging with Logfire or OpenTelemetry
- Metrics dashboard (request rates, AI latencies, error frequencies)
- Distributed tracing across services

### Multi-Language Support
- Internationalization for the frontend (i18next)
- Multi-language prompt templates for non-English assessments
- Support for airline policies in multiple languages

### Performance Optimizations
- Async embedding generation with batch processing
- Caching layer for frequently accessed policies
- Database connection pooling with pgBouncer (if migrating to PostgreSQL)

---

## Resume Bullet Points

1. Built an AI-powered airline refund eligibility platform with FastAPI backend, React frontend, and RAG-based assessment using Ollama and ChromaDB.

2. Designed and implemented a clean hexagonal architecture with four layers (models, repositories, services, API routes) enforcing unidirectional dependency flow.

3. Developed a retrieval-augmented generation (RAG) pipeline that semantically retrieves policy documents, augments LLM prompts, and produces structured JSON assessments with confidence scoring and cited references.

4. Implemented a comprehensive testing strategy with 147 tests (unit, integration, e2e, database) using pytest, file-based SQLite fixtures, and autouse AI dependency mocking at 12 import paths.

5. Containerized the application with Docker Compose across three services (Ollama, backend, frontend) with health checks, persistent volumes, and dependency-based startup ordering.

6. Built an interactive frontend using React + TypeScript with shadcn/ui components, featuring eligibility dashboards, policy management, semantic search, and real-time AI assessment visualization.

7. Engineered a thread-safe SQLite testing solution that resolves "no such table" errors caused by SingletonThreadPool creating separate in-memory databases per thread in TestClient workers.

8. Created reusable test infrastructure including factory helpers for five entity types, pre-seeded database fixtures, and parameterized mock configurations for deterministic AI behavior in tests.

9. Integrated local AI models (llama3.2, nomic-embed-text) through Ollama to enable privacy-preserving, offline-capable AI inference without external API dependencies or data leakage.

10. Designed structured prompt templates with chain-of-thought reasoning, JSON output formatting, and response validation to ensure reliable, parseable, and auditable AI-generated eligibility assessments.

---

## Interview Talking Points

### 1. "Describe the RAG pipeline you built."

The pipeline works in four stages. First, ingestion — policy PDFs are uploaded, parsed into chunks, embedded using Ollama's nomic-embed-text model, and stored in ChromaDB with metadata. Second, retrieval — given a refund request, we embed the query and perform cosine similarity search against ChromaDB. Third, augmentation — the retrieved policy chunks are injected into a structured prompt alongside the refund context. Fourth, generation — Ollama's llama3.2 processes the prompt and returns a JSON response with eligibility, confidence score, reasoning, and policy citations. Each stage is abstracted behind an interface, making the pipeline testable and provider-swappable.

### 2. "How did you handle testing AI-dependent code?"

We use an autouse pytest fixture called `_patch_ai_deps` that mocks all three AI dependencies (LLM provider, embedding provider, vector store) at every Python import path where they are referenced — 12 patches total. This is necessary because Python's `from ... import ...` creates a local reference at import time; patching only the source module is insufficient. The mocks return deterministic values (JSON string for LLM, dummy vectors for embeddings), letting us test business logic without network calls. Individual tests can override specific mock return values for edge cases.

### 3. "Explain your choice of SQLite over PostgreSQL."

For this project's scale — single-server deployment, moderate write volume, no concurrent multi-writer needs — SQLite provides zero configuration, no daemon to manage, and file-based portability. The entire database is a single file you can copy, back up, or inspect with any SQLite client. If the project grows to need concurrent writes, replication, or horizontal scaling, the repository pattern abstracts all SQLAlchemy queries, so migrating to PostgreSQL would only require changing the connection string and the `pytest.ini` configuration.

### 4. "Tell me about the thread-safe SQLite testing challenge."

FastAPI's TestClient runs requests in worker threads. SQLAlchemy's SingletonThreadPool creates a separate SQLite connection per thread, and with `:memory:` databases, each connection gets its own private in-memory database. So data inserted in one thread is invisible in another — you get "no such table" errors. The fix was using a temp file via `NamedTemporaryFile` instead of `:memory:`. The file path is shared across threads, so all workers see the same data. This is documented in `AGENTS.md` as a key lesson learned.

### 5. "Why FastAPI over Flask for this project?"

FastAPI offers three advantages. First, automatic OpenAPI documentation — every endpoint is documented in Swagger UI with zero effort. Second, built-in Pydantic integration for request validation and response serialization — schemas double as API docs and validation rules. Third, dependency injection with `Depends` and `Annotated` that makes testing straightforward — we override dependencies in tests without modifying application code. Flask requires Flask-Smorest or Flask-RESTx for similar functionality, adding complexity.

### 6. "How does the hexagonal architecture benefit this project?"

The dependency rule — outer layers depend on inner layers, never the reverse — means we can test each layer in isolation. Repositories are tested against a real database. Services are tested with mocked repositories and AI providers. API routes are tested via TestClient with overridden dependencies. When we added the embedding feature, we only needed to create a new repository, service, schema, and route — the existing layers remained untouched. This separation also makes the AI provider swappable: the `EligibilityService` receives an `LLMProvider` interface, so switching from Ollama to OpenAI requires zero changes to business logic.

### 7. "Describe your approach to prompt engineering."

We treat prompts as code — they live in version-controlled template files, are tested with unit tests, and produce validated structured output. Each prompt has three sections: role instructions ("You are an airline refund eligibility assessor"), context placeholders filled by the application (`{refund_context}`, `{policy_context}`), and explicit output format specifications (JSON schema). The `ResponseValidator` class parses the LLM output and validates it against the expected structure. If the output is malformed, we can retry or fall back. This approach prevents the "garbage in, garbage out" problem with LLM responses.

### 8. "How did you test the AI assessment without an actual AI model?"

The `mock_llm_provider` fixture returns a `MagicMock` whose `.generate()` method returns a pre-defined JSON string by default. Individual tests override this return value for different scenarios — eligible, ineligible, missing information, confidence levels. This gives us deterministic, fast (<50ms) tests that verify every code path in the service layer. Additionally, we test the `ResponseValidator` separately with both valid and invalid JSON inputs. Integration tests verify that the API returns correct HTTP status codes and response shapes. We also have a small number of e2e tests that exercise the full stack with mocks.

### 9. "Explain the CI/CD pipeline and containerization strategy."

Docker Compose defines three services on a bridged network. Ollama runs the AI models and must be healthy before the backend starts. The backend runs FastAPI with uvicorn, connects to Ollama, and must be healthy before the frontend starts. The frontend is built in a multi-stage Dockerfile — Node.js for the Vite build, then Nginx alpine for serving. Four named volumes persist data across restarts: `ollama_models` (AI models), `sqlite_data` (database), `uploads` (files), and `chroma_data` (vectors). GitHub Actions CI runs all 147 tests on every push and reports coverage.

### 10. "What would you improve if you had another sprint?"

Three areas. First, authentication — currently there's no auth layer; we'd implement JWT with role-based access control. Second, observability — structured logging, metrics (request rates, AI latencies), and distributed tracing across the three services. Third, OCR for document processing — automatically extracting ticket details from uploaded PDFs to reduce manual data entry. These build on the existing foundation without requiring architectural changes.

---

## Elevator Pitch (30 Seconds)

I built AeroAssist AI, a full-stack platform that automates airline refund eligibility assessments using AI. The backend uses FastAPI with a clean hexagonal architecture — models, repositories, services, and API routes. A RAG pipeline retrieves relevant policy documents from ChromaDB, augments an LLM prompt, and generates structured assessments with confidence scores and policy citations. The React frontend displays results with reasoning steps and similarity search. Everything runs locally via Ollama — no external APIs, no data leaving the machine. I wrote 147 tests with a comprehensive mocking strategy for deterministic, network-free AI testing. It's containerized with Docker Compose and tested in CI.

## Elevator Pitch (2 Minutes)

I built AeroAssist AI, an AI-powered platform that automates airline refund eligibility assessments from end to end.

The problem: airline refund processing is manual, slow, and inconsistent. Agents must search through hundreds of pages of policy documents, apply complex fare rules, and document their reasoning — a process that can take hours per request.

Here's how the system works. When a refund request comes in, the backend — built with FastAPI and organized in four clean layers — retrieves the passenger's booking data and cancellation details. It then queries ChromaDB, our vector store, for semantically relevant policy documents. These policy chunks are injected into a structured prompt alongside the refund context. Ollama's llama3.2 model processes this augmented prompt and returns a JSON assessment with an eligibility verdict, confidence score, step-by-step reasoning, and cited policy references.

The frontend, built with React and shadcn/ui, visualizes these results. Agents see a confidence meter, expandable reasoning steps, and direct links to the policy sections that influenced the assessment. They can also search the knowledge base with natural language queries, upload and manage policy documents, and track the full refund lifecycle.

On the engineering side, I focused on testability and modularity. Every AI dependency is abstracted behind an interface and mocked at 12 import paths for deterministic testing. There are 147 tests across unit, integration, e2e, and database layers. The test database uses a file-based SQLite to work around threading issues with TestClient. The entire stack — Ollama, backend, frontend — runs in Docker Compose with health checks and persistent volumes.

The architecture is provider-agnostic. We use Ollama for local, privacy-preserving inference today, but swapping to OpenAI or Anthropic requires changing only the provider class — zero business logic changes. The repository pattern similarly isolates database access, making a future migration to PostgreSQL straightforward.

The result is a platform that reduces eligibility assessment time from hours to seconds, provides transparent AI reasoning with cited sources, and keeps sensitive passenger data entirely within the organization's infrastructure.
