<p align="center">
  <img src="docs/images/banner.png" alt="AeroAssist AI" width="600"/>
</p>

<h1 align="center">AeroAssist AI</h1>

<p align="center">
  <strong>AI-Powered Airline Refund Eligibility & Case Management Platform</strong>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/python-3.11-blue?logo=python&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-0.111-009688?logo=fastapi&logoColor=white">
  <img alt="React" src="https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=white">
  <img alt="TypeScript" src="https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white">
  <img alt="SQLAlchemy" src="https://img.shields.io/badge/SQLAlchemy-2.0-red">
  <img alt="Ollama" src="https://img.shields.io/badge/Ollama-RAG-green">
  <img alt="Tests" src="https://img.shields.io/badge/tests-147_passing-brightgreen">
  <img alt="License" src="https://img.shields.io/badge/license-MIT-yellow">
</p>

---

## Project Description

AeroAssist AI is an end-to-end airline refund eligibility and case readiness platform that enables customer service teams to capture, validate, assess, and track refund requests through a guided workflow with AI-assisted decision support.

The platform demonstrates a production-quality, AI-first software engineering approach with:

- **Retrieval-Augmented Generation (RAG)** for AI-powered eligibility assessment
- **Vector search** across policy documents using ChromaDB
- **Full CI/CD pipeline** with Docker Compose and GitHub Actions
- **147 automated tests** across unit, integration, e2e, and database layers
- **Professional React frontend** with shadcn/ui design system

> Built for hackathon demonstration with enterprise-grade architecture and real-world airline refund workflows.

---

## Key Features

- **Refund Intake & Management** — Create, update, validate, and track refund requests with passenger, booking, and payment details
- **AI Eligibility Assessment** — RAG-powered eligibility engine using Ollama LLM with policy context retrieval, confidence scoring, and reasoning traces
- **Policy Management** — Upload, chunk, embed, and semantically search policy documents (PDF)
- **Semantic Retrieval** — Vector search across policy chunks with similarity scoring and reranking
- **Operational Dashboard** — Real-time metrics, case list, status distribution, and health monitoring
- **Document Evidence** — Upload and manage supporting documents per refund case
- **Dark Mode UI** — Full light/dark theme support with persistent preference
- **Code Review Agent** — Static analysis for Python, TypeScript, HTML, CSS, and JavaScript
- **Seeded Demo Data** — 12 pre-loaded refund scenarios including the Sarah Johnson case study

---

## Architecture Overview

```mermaid
graph TB
    subgraph Frontend["React Frontend (port 80)"]
        D[Dashboard]
        E[Refunds UI]
        F[Policies UI]
        G[Retrieval UI]
        H[Eligibility UI]
    end

    subgraph Backend["FastAPI Backend (port 8000)"]
        I[API Layer /api/v1]
        J[Service Layer]
        K[Repository Layer]
        L[AI Layer]
    end

    subgraph Infrastructure["Infrastructure"]
        M[SQLite]
        N[ChromaDB]
        O[Ollama]
        P[File Storage]
    end

    Frontend -->|HTTP / Axios| Backend
    I --> J
    J --> K
    K --> M
    J --> L
    L --> N
    L --> O
    J --> P
```

---

## Technology Stack

### Backend
| Technology | Purpose |
|---|---|
| **Python 3.11+** | Runtime |
| **FastAPI** | REST API framework |
| **SQLAlchemy 2.0** | ORM with repository pattern |
| **Pydantic v2** | Request/response validation |
| **SQLite** | Database (zero-config) |

### Frontend
| Technology | Purpose |
|---|---|
| **React 19** | UI framework |
| **TypeScript** | Type-safe development |
| **Vite** | Build tool |
| **Tailwind CSS 4** | Utility-first styling |
| **shadcn/ui** | Component library |
| **TanStack Query** | Server state management |
| **React Router v7** | Client-side routing |
| **Axios** | HTTP client |

### AI & Data
| Technology | Purpose |
|---|---|
| **Ollama** | Local LLM (qwen2.5:7b) + embeddings (nomic-embed-text) |
| **ChromaDB** | Vector store |
| **PyMuPDF** | PDF chunking |

---

## AI & RAG Pipeline

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant B as Backend
    participant O as Ollama
    participant C as ChromaDB

    U->>F: Submit Refund Request
    F->>B: POST /refunds
    B->>B: Validate & Persist
    
    U->>F: Request Eligibility Assessment
    F->>B: POST /eligibility/assess
    
    Note over B: RAG Pipeline
    
    B->>B: Build Semantic Queries
    B->>B: Generate Query Embeddings
    B->>C: Vector Similarity Search
    C-->>B: Policy Chunks + Scores
    
    B->>B: Rerank Results
    B->>B: Build Prompt (System + User)
    B->>O: LLM Generate
    O-->>B: Structured JSON Response
    
    B->>B: Validate & Parse JSON
    B->>B: Persist Assessment
    B-->>F: Eligibility Result
    F-->>U: Display Assessment
```

---

## System Components

### API Endpoints (27 total)

| Group | Prefix | Endpoints |
|---|---|---|
| **Health** | `/api/v1/health` | 2 endpoints |
| **Refunds** | `/api/v1/refunds` | CRUD + validate (5) |
| **Eligibility** | `/api/v1/eligibility` | AI assessment (1) |
| **Policies** | `/api/v1/policies` | CRUD + activate/archive (7) |
| **Documents** | `/api/v1/refunds/{id}/documents` | CRUD (4) |
| **Knowledge** | `/api/v1/policies/{id}/chunks` | Ingest + list + delete (4) |
| **Embeddings** | `/api/v1/policies/{id}/embeddings` | Generate + status + delete (3) |
| **Retrieval** | `/api/v1/retrieval` | Semantic search (1) |
| **Code Review** | `/api/v1/code-review` | Static analysis (1) |
| **Admin** | `/api/v1/admin` | Seed data (1) |

### Service Layer (10 services)
`RefundService` · `ValidationService` · `EligibilityService` · `RetrievalService` · `PolicyService` · `DocumentService` · `KnowledgeService` · `EmbeddingService` · `RefundCalculationService` · `CodeReviewService`

### Database Models (17 tables)
`Passenger` · `Booking` · `RefundRequest` · `ValidationResult` · `MissingInformation` · `PolicyReference` · `EligibilityAssessment` · `AISummary` · `Reminder` · `Assignment` · `StatusHistory` · `AuditLog` · `Document` · `PromptHistory` · `AIAgentExecution` · `PolicyDocument` · `PolicyChunk`

---

## Repository Structure

```
AeroAssist AI/
├── src/
│   ├── backend/                    # FastAPI Python backend
│   │   ├── app/
│   │   │   ├── api/v1/            # 10 route modules
│   │   │   ├── services/          # 10 service classes
│   │   │   ├── repositories/      # 5 repository classes
│   │   │   ├── models/            # 17 SQLAlchemy models
│   │   │   ├── schemas/           # 9 Pydantic schema modules
│   │   │   ├── ai/                # LLMs, embeddings, vector store
│   │   │   ├── core/              # Config, exceptions, logging
│   │   │   ├── database/          # Database init + seed
│   │   │   ├── middleware/        # Request context + logging
│   │   │   └── prompts/           # RAG prompt templates
│   │   ├── tests/                 # 147 test suite
│   │   └── Dockerfile
│   └── frontend-react/            # React TypeScript frontend
│       ├── src/
│       │   ├── api/               # 8 API client modules
│       │   ├── components/        # UI + layout components
│       │   ├── features/          # Feature pages
│       │   └── types/             # TypeScript definitions
│       ├── Dockerfile
│       └── nginx.conf
├── docs/                          # Architecture, API, developer docs
├── docker-compose.yml             # Full stack deployment
├── .github/workflows/ci.yml       # CI pipeline
├── requirements.txt
└── AGENTS.md
```

---

## Installation

### Prerequisites
- Python 3.11+
- Node.js 20+
- Docker Engine 24+ (for Docker deployment)
- Ollama (for AI features)

### Quick Start (Local Development)

```bash
# Clone the repository
git clone <repo-url>
cd AeroAssist AI

# Backend setup
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=src/backend uvicorn app.main:app --reload

# Frontend setup (separate terminal)
cd frontend-react
npm install
npm run dev
```

### Docker Setup (Production Mode)

```bash
cp .env.example .env
docker compose up --build
```

See [Docker Deployment](#docker-deployment) for detailed instructions.

---

## Environment Variables

All configuration is managed through `.env` at the project root.

| Variable | Default | Description |
|---|---|---|
| `APP_NAME` | `AeroAssist AI Backend` | Application display name |
| `APP_VERSION` | `1.0.0` | Application version |
| `DEBUG` | `false` | Enable debug mode |
| `SECRET_KEY` | `change-me` | Application secret |
| `LOG_LEVEL` | `INFO` | Logging level |
| `DATABASE_URL` | `sqlite:///./aeroassist.db` | SQLite database path |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama server URL |
| `OLLAMA_LLM_MODEL` | `qwen2.5:7b` | LLM model for assessment |
| `OLLAMA_EMBEDDING_MODEL` | `nomic-embed-text` | Model for embeddings |
| `OPENAI_API_KEY` | — | OpenAI-compatible API key |
| `OPENAI_BASE_URL` | `https://api.openai.com/v1` | OpenAI API base URL |
| `OPENAI_MODEL` | `gpt-4o-mini` | OpenAI model name |
| `CHROMA_PERSIST_DIR` | `./chroma_data` | ChromaDB storage path |
| `POLICY_MAX_UPLOAD_MB` | `25` | Max PDF upload size |
| `DOCUMENT_MAX_UPLOAD_MB` | `10` | Max document upload size |
| `CORS_ALLOWED_ORIGINS` | `["*"]` | CORS origins |

---

## Running the Application

```bash
# Backend (development)
source .venv/bin/activate
PYTHONPATH=src/backend uvicorn app.main:app --reload

# Frontend (development)
cd frontend-react
npm run dev
```

### Docker Deployment

```bash
# Prerequisites: Pull Ollama models first
ollama pull nomic-embed-text
ollama pull qwen2.5:7b

# Start everything
cp .env.example .env
docker compose up --build
```

| Service | Port | URL |
|---|---|---|
| Frontend | 80 | http://localhost |
| Backend API | 8000 | http://localhost:8000 |
| Swagger UI | — | http://localhost:8000/docs |
| ReDoc | — | http://localhost:8000/redoc |

### Service Dependencies

```mermaid
graph LR
    F[Frontend :80] -->|/api/*| B[Backend :8000]
    B -->|LLM + Embeddings| O[Ollama :11434]
    B -->|Vector Store| C[ChromaDB]
    B -->|Persistence| S[(SQLite)]
    B -->|File Storage| U[(Uploads)]
```

### Volumes

| Volume | Container Path | Purpose |
|---|---|---|
| `sqlite_data` | `/app` | Database file persistence |
| `uploads` | `/app/uploads` | Uploaded documents |
| `chroma_data` | `/app/chroma_data` | ChromaDB vector store |
| `ollama_models` | `/root/.ollama` | Ollama model weights |

---

## Swagger Documentation

Once the backend is running:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: `GET /api/v1/health`
- **API Base**: `/api/v1/`

---

## Example Workflow: Sarah Johnson Case Study

The system includes 12 pre-seeded refund scenarios. The Sarah Johnson case demonstrates the full workflow:

1. **Dashboard**: Navigate to `/dashboard` to see operational metrics and case list
2. **Eligibility Assessment**: Go to `/eligibility`, enter refund request ID `1`, click Assess
3. **Review Results**: See eligibility decision, confidence meter, reasoning steps, and policy references
4. **Policy Management**: Upload PDF policies, ingest chunks, generate embeddings, search semantically
5. **Retrieval**: Test semantic search at `/retrieval` by refund request ID

---

## Testing

```bash
source .venv/bin/activate
PYTHONPATH=src/backend python -m pytest src/backend/tests/ -v
```

| Category | Count | Description |
|---|---|---|
| Unit | 101 | Isolated service/repo/utility tests |
| Integration | 38 | API endpoint tests via TestClient |
| E2E | 4 | Full Sarah Johnson workflow |
| Database | 4 | Seed data verification |
| **Total** | **147** | |

---

## CI/CD

The GitHub Actions pipeline (`.github/workflows/ci.yml`) runs on push/PR:

- **Backend job**: Python 3.11 → pip install → pytest (147 tests)
- **Frontend job**: Node 20 → npm ci → tsc --noEmit → vite build

---

## Screenshots

See [docs/images/README.md](docs/images/README.md) for a guide on capturing screenshots of each feature area.

---

## Future Roadmap

- Authentication & Role-Based Access Control
- Richer airline policy integration with automated fare rule parsing
- Document OCR for scanned evidence extraction
- Observability dashboards (Prometheus + Grafana)
- Multi-language support
- Webhook notifications for status changes
- Audit trail export (CSV/PDF)

---

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Standards
- Python 3.11+ with type hints
- Pydantic schemas for all request/response contracts
- Repository pattern for data access
- Service layer for business logic
- 147+ test coverage for all new code

---

## License

MIT License — See LICENSE file for details.

---

## Acknowledgements

- Built with [FastAPI](https://fastapi.tiangolo.com/), [React](https://react.dev/), and [Ollama](https://ollama.ai/)
- UI components from [shadcn/ui](https://ui.shadcn.com/)
- Vector search powered by [ChromaDB](https://www.trychroma.com/)
- Iconography by [Lucide](https://lucide.dev/)
