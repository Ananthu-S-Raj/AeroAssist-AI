# Deployment Architecture

## Docker Compose Architecture

```mermaid
graph TB
  subgraph "Host Machine"
    COMPOSE["Docker Compose<br/>network: aeroassist-net (bridge)"]
  end

  subgraph "Service: frontend"
    FE["Container: aeroassist-frontend<br/>Image: nginx:alpine + React build<br/>Port: 80:80"]
    FE_NGINX["nginx.conf<br/>Serves /usr/share/nginx/html<br/>Static SPA"]
  end

  subgraph "Service: backend"
    BE["Container: aeroassist-backend<br/>Image: python:3.11-slim + uvicorn<br/>Port: 8000:8000"]
    BE_UVICORN["uvicorn app.main:app<br/>--host 0.0.0.0 --port 8000"]
  end

  subgraph "Service: ollama"
    OLLAMA["Container: aeroassist-ollama<br/>Image: ollama/ollama:latest<br/>Port: 11434 (internal)"]
    OLLAMA_SERVER["Ollama server<br/>qwen2.5:7b (LLM)<br/>nomic-embed-text (embeddings)"]
  end

  subgraph "Volumes (4)"
    V1["sqlite_data:/app<br/>→ aeroassist.db"]
    V2["uploads:/app/uploads<br/>→ policy PDFs, passenger docs"]
    V3["chroma_data:/app/chroma_data<br/>→ ChromaDB persistence"]
    V4["ollama_models:/root/.ollama<br/>→ Pulled model weights"]
  end

  INTERNET["Internet / User"] --> FE
  FE --> BE
  BE --> OLLAMA
  BE --> V1
  BE --> V2
  BE --> V3
  OLLAMA --> V4
```

---

## Service Dependencies

```mermaid
flowchart LR
  OLLAMA["ollama:11434<br/>service_healthy"]
  BE["backend:8000<br/>depends_on ollama<br/>condition: service_healthy"]
  FE["frontend:80<br/>depends_on backend<br/>condition: service_healthy"]

  OLLAMA -->|"health → backend starts"| BE
  BE -->|"health → frontend starts"| FE

  subgraph "Startup Order"
    S1["1. ollama starts + health check"]
    S2["2. backend starts + health check"]
    S3["3. frontend starts + health check"]
  end

  S1 --> S2 --> S3
```

### Dependency Graph

```
ollama (no deps)
  └── backend (depends_on ollama: service_healthy)
        └── frontend (depends_on backend: service_healthy)
```

Each service uses `condition: service_healthy` to ensure the dependency is fully ready before starting.

---

## Volume Layout

```mermaid
graph TB
  subgraph "Docker Volumes"
    SQLITE["sqlite_data<br/>(named volume)"]
    UPLOADS["uploads<br/>(named volume)"]
    CHROMA["chroma_data<br/>(named volume)"]
    OLLAMA_MODELS["ollama_models<br/>(named volume)"]
  end

  subgraph "Container Mount Points"
    BE_MOUNT["/app (backend container)"]
    UPLOADS_MOUNT["/app/uploads (backend container)"]
    CHROMA_MOUNT["/app/chroma_data (backend container)"]
    OLLAMA_MOUNT["/root/.ollama (ollama container)"]
  end

  SQLITE --> BE_MOUNT
  UPLOADS --> UPLOADS_MOUNT
  CHROMA --> CHROMA_MOUNT
  OLLAMA_MODELS --> OLLAMA_MOUNT
```

### Volume Details

| Volume Name | Container Path | Purpose | Service |
|---|---|---|---|
| `sqlite_data` | `/app` (backend) | Persists `aeroassist.db` SQLite database file | backend |
| `uploads` | `/app/uploads` (backend) | Stores uploaded policy PDFs and passenger documents | backend |
| `chroma_data` | `/app/chroma_data` (backend) | Persists ChromaDB vector store (collections, indices) | backend |
| `ollama_models` | `/root/.ollama` (ollama) | Caches downloaded Ollama model weights | ollama |

---

## Health Checks

```mermaid
sequenceDiagram
  participant Docker as Docker Engine
  participant O as ollama
  participant B as backend
  participant F as frontend

  Note over Docker: Startup phase
  Docker->>O: docker-compose up
  loop every 30s (start_period: 40s)
    Docker->>O: HEALTHCHECK ollama list
    O-->>Docker: exit 0 (models available)
  end
  Note over O: service_healthy

  Docker->>B: docker-compose up (after ollama healthy)
  loop every 30s (start_period: 30s)
    Docker->>B: HEALTHCHECK curl -f http://localhost:8000/health
    B-->>Docker: 200 OK
  end
  Note over B: service_healthy

  Docker->>F: docker-compose up (after backend healthy)
  loop every 30s (start_period: 10s)
    Docker->>F: HEALTHCHECK curl -f http://localhost/health
    F-->>Docker: 200 OK
  end
  Note over F: service_healthy
```

### Health Check Configuration

| Service | Test Command | Interval | Timeout | Start Period | Retries |
|---|---|---|---|---|---|
| **ollama** | `ollama list` | 30s | 10s | 40s | 3 |
| **backend** | `curl -f http://localhost:8000/health` | 30s | 10s | 30s | 3 |
| **frontend** | `curl -f http://localhost/health` | 30s | 5s | 10s | 3 |

---

## Environment Configuration

```mermaid
flowchart LR
  ENV_FILE[".env file<br/>(project root)"]
  ENV_FILE --> BE
  ENV_FILE --> FE_BUILD

  subgraph "backend container"
    BE_ENV["Environment Variables<br/>OLLAMA_BASE_URL=http://ollama:11434<br/>DATABASE_URL=sqlite:///./aeroassist.db<br/>+ all .env vars"]
    BE_ENV --> BE_APP["app.core.config.Settings<br/>(Pydantic BaseSettings)"]
  end

  subgraph "frontend build"
    FE_BUILD["Build ARG<br/>VITE_API_BASE_URL=/api/v1"]
    FE_BUILD --> FE_APP["lib/env.ts<br/>import.meta.env.VITE_API_BASE_URL"]
  end
```

### Key Environment Variables

| Variable | Value | Service | Purpose |
|---|---|---|---|
| `OLLAMA_BASE_URL` | `http://ollama:11434` | backend | Ollama service hostname (Docker DNS) |
| `DATABASE_URL` | `sqlite:///./aeroassist.db` | backend | SQLite file path (in `/app` volume) |
| `CHROMA_PERSIST_DIR` | `./chroma_data` | backend | ChromaDB storage path |
| `OLLAMA_LLM_MODEL` | `qwen2.5:7b` | backend | LLM for eligibility assessment |
| `OLLAMA_EMBEDDING_MODEL` | `nomic-embed-text` | backend | Embedding model for RAG |
| `LOG_LEVEL` | `INFO` | backend | Application log level |
| `VITE_API_BASE_URL` | `/api/v1` | frontend (build arg) | Backend API base path |

---

## Container Configurations

### Frontend Dockerfile (Multi-stage)

```
Stage 1: node:20-alpine (builder)
  ├── npm ci → node_modules
  ├── npm run build → /build/dist
  └── VITE_API_BASE_URL build arg

Stage 2: nginx:alpine
  ├── nginx.conf → /etc/nginx/conf.d/default.conf
  ├── /build/dist → /usr/share/nginx/html
  ├── curl installed for healthcheck
  ├── EXPOSE 80
  └── CMD nginx -g "daemon off;"
```

### Backend Dockerfile

```
python:3.11-slim
├── apt: build-essential, gcc
├── appuser (uid/gid 1001)
├── mkdir /app/logs /app/uploads /app/chroma_data
├── pip install -r requirements.txt
├── COPY src/backend/
├── ENV PYTHONPATH=/app/src/backend
├── EXPOSE 8000
└── CMD uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Ollama Service

Uses the official `ollama/ollama:latest` image with no custom Dockerfile. Models are pulled on-demand at first `ollama list` or API call.

---

## Networking

```mermaid
graph LR
  subgraph "aeroassist-net (bridge)"
    F["frontend:80"]
    B["backend:8000"]
    O["ollama:11434"]
  end

  HOST["Host Machine"]
  HOST -->|":80"| F
  HOST -->|":8000"| B

  F -->|"HTTP API"| B
  B -->|"HTTP API"| O
```

| Service | Exposed Port | Internal Port | Network |
|---|---|---|---|
| frontend | `80:80` | 80 | aeroassist-net |
| backend | `8000:8000` | 8000 | aeroassist-net |
| ollama | — | 11434 | aeroassist-net |

Ollama is **not exposed** to the host — only accessible internally via Docker DNS (`http://ollama:11434`).

---

## CI/CD Pipeline

```mermaid
flowchart LR
  PUSH["git push<br/>main / master"]
  PR["Pull Request<br/>→ main / master"]

  PUSH --> CI
  PR --> CI

  subgraph "GitHub Actions CI"
    direction TB
    BACKEND_JOB["Job: backend<br/>runs-on: ubuntu-latest"]
    FRONTEND_JOB["Job: frontend<br/>runs-on: ubuntu-latest"]

    subgraph "Backend Steps"
      B1["Checkout v4"]
      B2["Setup Python 3.11"]
      B3["pip install -r requirements.txt"]
      B4["pytest src/backend/tests/<br/>DATABASE_URL=sqlite:///./test.db<br/>OLLAMA_BASE_URL=http://localhost:11434"]
    end

    subgraph "Frontend Steps"
      F1["Checkout v4"]
      F2["Setup Node 20"]
      F3["npm ci"]
      F4["npx tsc --noEmit<br/>(type check)"]
      F5["npm run build<br/>(production build)"]
    end

    BACKEND_JOB --> B1 --> B2 --> B3 --> B4
    FRONTEND_JOB --> F1 --> F2 --> F3 --> F4 --> F5
  end

  CI --> RESULT{"Both jobs pass?"}
  RESULT -- Yes --> MERGE["Ready to merge/deploy"]
  RESULT -- No --> FAIL["Block PR / Fix build"]
```

### CI Workflow (`ci.yml`)

| Trigger | Branches |
|---|---|
| `push` | `main`, `master` |
| `pull_request` | `main`, `master` |

#### Backend Job

| Step | Detail |
|---|---|
| Python | 3.11, pip cache |
| Install | `pip install -r requirements.txt` |
| Test | `PYTHONPATH=src/backend python -m pytest src/backend/tests/ -v --tb=short` |
| Env | `DATABASE_URL=sqlite:///./test.db`, `CHROMA_PERSIST_DIR=/tmp/chroma_test`, `SECRET_KEY=ci-test-key`, `OPENAI_API_KEY=ci-test-key`, `LOG_LEVEL=CRITICAL` |

#### Frontend Job

| Step | Detail |
|---|---|
| Node | 20, npm cache (`frontend-react/package-lock.json`) |
| Install | `npm ci` in `frontend-react/` |
| Type Check | `npx tsc --noEmit` |
| Build | `npm run build` with `VITE_API_BASE_URL=/api/v1` |

---

## Production Considerations

For production deployment beyond the current Docker Compose setup, recommended additions include:

```mermaid
graph TB
  subgraph "Current"
    DC["Docker Compose<br/>3 services<br/>4 volumes"]
  end

  subgraph "Recommended for Production"
    PG["PostgreSQL (replace SQLite)"]
    REV["Reverse Proxy (Traefik / Caddy)"]
    TLS["TLS termination"]
    MON["Monitoring (Prometheus + Grafana)"]
    ALEMBIC["Alembic migrations"]
    SMTP["Email service"]
    AUTH["Auth provider (OAuth2 / SSO)"]
  end

  DC --> PG
  DC --> REV
  DC --> TLS
  DC --> MON
  DC --> ALEMBIC
  DC --> SMTP
  DC --> AUTH
```
