# Developer Getting Started Guide

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose (optional, for containerized deployment)
- Git

### Clone the Repository

```bash
git clone <repository-url>
cd AeroAssist AI
```

### Set Up Python Virtual Environment

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

### Configure Environment

```bash
cp .env.example .env
```

Edit `.env` with your settings. Key variables:

| Variable | Description | Default |
|---|---|---|
| `DATABASE_URL` | SQLite database path | `sqlite:///./aeroassist.db` |
| `OLLAMA_BASE_URL` | Ollama server URL | `http://localhost:11434` |
| `OLLAMA_LLM_MODEL` | LLM model name | `llama3.2:1b` |
| `OLLAMA_EMBEDDING_MODEL` | Embedding model name | `nomic-embed-text` |
| `CHROMA_PERSIST_DIR` | ChromaDB storage path | `./chroma_data` |
| `SECRET_KEY` | JWT signing key | *(auto-generated)* |

### Start the Backend

```bash
source .venv/bin/activate
cd src/backend
uvicorn app.main:app --reload --port 8000
```

The API is available at `http://localhost:8000`. Swagger docs at `http://localhost:8000/docs`.

### Start the Frontend

```bash
cd frontend-react
npm install
npm run dev
```

The frontend is available at `http://localhost:5173`.

### Run with Docker Compose

```bash
docker compose up --build
```

This starts three services: `ollama` (AI models), `backend` (FastAPI), and `frontend` (React + Nginx).

### Verify Installation

```bash
curl http://localhost:8000/health
```

Expected response: `{"status": "healthy"}`

---

## Project Structure

```
AeroAssist AI/
├── src/
│   ├── backend/                  # FastAPI Python backend
│   │   ├── app/
│   │   │   ├── ai/               # AI abstractions (LLM, embeddings, vector stores, pipelines)
│   │   │   │   ├── embeddings/   # Embedding providers and utilities
│   │   │   │   ├── llm/          # LLM provider implementations (OllamaLLMProvider)
│   │   │   │   ├── pipelines/    # RAG pipeline orchestration
│   │   │   │   ├── prompts/      # Prompt templates and PromptBuilder
│   │   │   │   ├── providers/    # Provider interfaces and base classes
│   │   │   │   ├── retrievers/   # Retrieval strategies
│   │   │   │   ├── utils/        # AI utility functions (ResponseValidator)
│   │   │   │   └── vectorstores/ # Vector store implementations (ChromaVectorStore)
│   │   │   ├── api/              # Route definitions
│   │   │   │   └── v1/           # API version 1 endpoints
│   │   │   ├── application/      # Application service layer
│   │   │   ├── core/             # Config, dependencies, middleware
│   │   │   ├── database/         # SQLAlchemy engine, session, Base
│   │   │   ├── domain/           # Domain logic and business rules
│   │   │   ├── infrastructure/   # External integrations (email, storage, etc.)
│   │   │   ├── middleware/       # ASGI middleware (CORS, logging, etc.)
│   │   │   ├── models/           # SQLAlchemy ORM models
│   │   │   ├── repositories/     # Data access layer (repository pattern)
│   │   │   ├── schemas/          # Pydantic request/response schemas
│   │   │   ├── services/         # Business logic service layer
│   │   │   ├── static/           # Static assets
│   │   │   ├── templates/        # Jinja2 templates
│   │   │   ├── utils/            # Shared utilities
│   │   │   └── main.py           # FastAPI application entry point
│   │   ├── tests/
│   │   │   ├── conftest.py       # Shared fixtures, mocks, factories
│   │   │   ├── unit/             # 101 isolated unit tests
│   │   │   ├── integration/      # 38 API endpoint tests
│   │   │   ├── e2e/              # 4 end-to-end workflow tests
│   │   │   ├── database/         # 4 seed data verification tests
│   │   │   └── fixtures/         # Test data fixtures
│   │   └── Dockerfile
│   └── frontend/                 # (deprecated — use frontend-react)
├── frontend-react/               # React + TypeScript frontend
│   ├── src/
│   │   ├── api/                  # API client and endpoint helpers
│   │   ├── app/                  # App-level configuration
│   │   ├── components/           # Shared UI components
│   │   │   ├── layout/           # Header, Sidebar, Layout wrappers
│   │   │   ├── shared/           # Reusable components (StatCard, DataTable, etc.)
│   │   │   └── ui/               # shadcn/ui primitives (Button, Card, Dialog, etc.)
│   │   ├── features/             # Feature modules
│   │   │   ├── documents/        # Document management
│   │   │   ├── eligibility/      # AI eligibility assessment
│   │   │   ├── embeddings/       # Embedding generation UI
│   │   │   ├── knowledge/        # Knowledge base browser
│   │   │   ├── policies/         # Policy CRUD and pipeline status
│   │   │   ├── refunds/          # Refund request management
│   │   │   └── retrieval/        # Semantic search UI
│   │   ├── lib/                  # Utility functions and hooks
│   │   ├── types/                # TypeScript type definitions
│   │   ├── index.css             # Global styles
│   │   ├── main.tsx              # Entry point
│   │   └── App.tsx               # Root component with routing
│   ├── Dockerfile                # Multi-stage build (Vite + Nginx)
│   └── nginx.conf                # Nginx config for SPA routing
├── backend/                      # Backend auxiliary files
│   ├── prompts/                  # External prompt template files
├── config/                       # Configuration files
├── scripts/                      # Utility scripts
├── docs/                         # Documentation
├── knowledge-base/               # Policy PDF uploads
├── uploads/                      # User file uploads
├── chroma_data/                  # ChromaDB persistent storage
├── logs/                         # Application logs
├── traceability/                 # Requirements traceability
├── docker-compose.yml            # Multi-service orchestration
├── requirements.txt              # Production dependencies
├── requirements-dev.txt          # Development dependencies
├── pytest.ini                    # Pytest configuration
├── AGENTS.md                     # Agent context file
└── CHANGELOG.md                  # Release changelog
```

---

## Coding Standards

### Python 3.11+ Type Hints

All Python code uses modern type hint syntax:

```python
from collections.abc import Sequence
from datetime import datetime
from decimal import Decimal
from typing import Annotated

from fastapi import Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session


def get_refund_history(
    passenger_id: int,
    db: Annotated[Session, Depends(get_database_session)],
) -> Sequence[RefundRequest]:
    ...
```

- Use `list[X]` over `List[X]`, `dict[K, V]` over `Dict[K, V]`
- Use `Sequence[T]` for read-only collections
- Use `Annotated` with `Depends` for FastAPI dependency injection
- Use `| None` over `Optional[T]`

### Pydantic Schemas

Request and response models use Pydantic v2:

```python
from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints


class RefundRequestCreate(BaseModel):
    passenger_id: int = Field(..., gt=0)
    booking_id: int = Field(..., gt=0)
    reason: Annotated[str, StringConstraints(max_length=500)]


class RefundRequestResponse(BaseModel):
    id: int
    request_id: str
    status: str
    refundable_amount: Decimal | None
    created_at: datetime
    model_config = {"from_attributes": True}
```

- Use `from_attributes = True` for ORM-to-schema conversion
- Use `Field` for validation constraints
- Use `StringConstraints` for string validation

### Repository Pattern

Repositories encapsulate data access:

```python
class RefundRepository(BaseRepository[RefundRequest]):
    def get_by_request_id(self, request_id: str) -> RefundRequest | None:
        return self.db.query(RefundRequest).filter(
            RefundRequest.request_id == request_id
        ).first()

    def get_by_status(self, status: RefundStatus) -> Sequence[RefundRequest]:
        return self.db.query(RefundRequest).filter(
            RefundRequest.status == status
        ).all()
```

- All repositories inherit from `BaseRepository[T]`
- Repositories return domain models, never ORM objects directly
- Repositories are stateless (injected with a Session)

### Service Layer

Services contain business logic, orchestrating repositories and external providers:

```python
class EligibilityService:
    def __init__(
        self,
        db: Session,
        refund_repo: RefundRepository,
        policy_repo: PolicyRepository,
        llm_provider: LLMProvider,
        vector_store: VectorStore,
    ) -> None:
        ...

    def assess(self, refund_id: int) -> EligibilityResult:
        refund = self.refund_repo.get_by_id(refund_id)
        if not refund:
            raise ApplicationError("Refund not found", error_code="NOT_FOUND")
        context = self._build_context(refund)
        policies = self._retrieve_policies(context)
        prompt = self._build_prompt(context, policies)
        result = self.llm_provider.generate(prompt)
        return self._parse_and_validate(result)
```

- Services receive dependencies through constructor injection
- Services raise `ApplicationError` with error codes for known failure modes
- Services are tested with mocked repositories and AI providers

---

## Naming Conventions

| Language | Convention | Example |
|---|---|---|
| Python (variables/functions) | `snake_case` | `get_refund_by_id()`, `refund_amount` |
| Python (classes) | `PascalCase` | `EligibilityService`, `RefundRepository` |
| Python (modules/files) | `snake_case` | `eligibility_service.py`, `policy_repository.py` |
| Python (constants) | `UPPER_SNAKE_CASE` | `MAX_RETRY_COUNT`, `DEFAULT_PAGE_SIZE` |
| TypeScript/JS (variables/functions) | `camelCase` | `getRefundById()`, `refundAmount` |
| TypeScript/JS (classes/components) | `PascalCase` | `EligibilityPage`, `StatCard` |
| TypeScript/JS (files) | `kebab-case` | `eligibility-page.tsx`, `stat-card.tsx` |
| TypeScript (types/interfaces) | `PascalCase` | `RefundRequest`, `EligibilityResult` |
| Database tables | `snake_case` plural | `refund_requests`, `policy_documents` |
| API routes | `kebab-case` | `/api/v1/refund-requests`, `/api/v1/policy-documents` |
| Enum values | `UPPER_SNAKE_CASE` (Python) | `RefundStatus.APPROVED` |
| Enum values | `PascalCase` (Python str enum) | `RefundStatus.REFUND_PROCESSED` |

---

## Testing Guide

### Running Tests

Activate the virtual environment and use pytest:

```bash
source .venv/bin/activate

# Run all tests
PYTHONPATH=src/backend python -m pytest src/backend/tests/

# Run specific categories
PYTHONPATH=src/backend python -m pytest src/backend/tests/unit/
PYTHONPATH=src/backend python -m pytest src/backend/tests/integration/
PYTHONPATH=src/backend python -m pytest src/backend/tests/e2e/
PYTHONPATH=src/backend python -m pytest src/backend/tests/database/

# Run with coverage
PYTHONPATH=src/backend python -m pytest src/backend/tests/ \
  --cov=app --cov-report=term-missing

# Run a specific test file
PYTHONPATH=src/backend python -m pytest src/backend/tests/unit/test_eligibility_service.py -v

# Run a specific test by name
PYTHONPATH=src/backend python -m pytest src/backend/tests/ -k "test_assess_eligible"
```

### Writing Tests

Tests follow the Arrange-Act-Assert pattern:

```python
def test_assess_eligible(
    db_session: Session,
    seeded_refund: RefundRequest,
    mock_llm_provider: MagicMock,
) -> None:
    # Arrange
    mock_llm_provider.generate.return_value = json.dumps({
        "eligibility": "eligible",
        "confidence": 85,
        "reasoning": "Passenger meets policy requirements.",
        "policy_references": [{"policy_id": 1}],
        "missing_information": [],
        "next_action": "Process refund.",
    })
    service = EligibilityService(
        db=db_session,
        refund_repo=RefundRepository(db_session),
        policy_repo=PolicyRepository(db_session),
        llm_provider=mock_llm_provider,
        vector_store=MagicMock(),
    )

    # Act
    result = service.assess(seeded_refund.id)

    # Assert
    assert result.eligibility == "eligible"
    assert result.confidence == 85
```

### Test Structure

```
tests/
├── conftest.py              # Global fixtures, factories, AI mocks
├── unit/                    # Isolated service/repository/utility tests
│   ├── test_eligibility_service.py
│   ├── test_refund_service.py
│   ├── test_policy_repository.py
│   └── ...
├── integration/             # API endpoint tests via TestClient
│   ├── test_eligibility_api.py
│   ├── test_policies_api.py
│   └── ...
├── e2e/                     # Full user workflow scenarios
│   └── test_full_workflow.py
└── database/                # Seed data verification
    └── test_seed_data.py
```

### Mocking Strategy with `_patch_ai_deps`

The `conftest.py` file provides an **autouse** fixture `_patch_ai_deps` that patches all AI dependencies across every import path where they are referenced:

```python
@pytest.fixture(autouse=True)
def _patch_ai_deps(mock_llm_provider, mock_embedding_provider, mock_vector_store):
    with (
        patch("app.ai.llm.ollama_llm_provider.OllamaLLMProvider", return_value=mock_llm_provider),
        patch("app.services.eligibility_service.OllamaLLMProvider", return_value=mock_llm_provider),
        patch("app.api.v1.eligibility.OllamaLLMProvider", return_value=mock_llm_provider),
        patch("app.ai.providers.ollama_embedding_provider.OllamaEmbeddingProvider", ...),
        patch("app.services.eligibility_service.OllamaEmbeddingProvider", ...),
        patch("app.api.v1.retrieval.OllamaEmbeddingProvider", ...),
        patch("app.api.v1.embeddings.OllamaEmbeddingProvider", ...),
        patch("app.ai.vectorstores.chroma_vector_store.ChromaVectorStore", ...),
        patch("app.services.eligibility_service.ChromaVectorStore", ...),
        patch("app.api.v1.retrieval.ChromaVectorStore", ...),
        patch("app.api.v1.embeddings.ChromaVectorStore", ...),
    ):
        yield
```

**Why multiple patch paths?** When a module uses `from ... import ...` at the top level, it creates a local reference at import time. Patching only the source module is insufficient — you must patch at every import site.

The three mock fixtures return pre-configured `MagicMock` instances:

- `mock_llm_provider`: Returns a JSON eligibility assessment string
- `mock_embedding_provider`: Returns a dummy vector `[[0.1] * 4]`
- `mock_vector_store`: Returns empty search results by default

Override mock return values in individual tests:

```python
def test_empty_search(db_session, mock_vector_store):
    mock_vector_store.similarity_search.return_value = []
    ...

def test_found_results(db_session, mock_vector_store):
    mock_vector_store.similarity_search.return_value = [
        {"text": "Full refund policy", "score": 0.95}
    ]
    ...
```

### Key Testing Patterns

**Error code assertions**: Use `pytest.raises` with `ApplicationError`:

```python
with pytest.raises(ApplicationError) as exc_info:
    service.assess(9999)
assert exc_info.value.error_code == "NOT_FOUND"
```

Do NOT use `match="NOT_FOUND"` on `pytest.raises` — error codes live in `exc.value.error_code`, not in `str(exc)`.

**File-based SQLite**: The test database uses a temporary file (not `:memory:`) because `SingletonThreadPool` creates separate in-memory databases per thread, causing "no such table" errors when `TestClient` runs requests in worker threads.

---

## Adding New APIs

Follow these steps to add a new API endpoint:

### 1. Define Pydantic Schema

Create a schema in `src/backend/app/schemas/`:

```python
# src/backend/app/schemas/widget.py
from pydantic import BaseModel


class WidgetCreate(BaseModel):
    name: str
    description: str | None = None


class WidgetResponse(BaseModel):
    id: int
    name: str
    description: str | None
    model_config = {"from_attributes": True}
```

Register it in `schemas/__init__.py` if needed.

### 2. Add ORM Model (if new entity)

Define the SQLAlchemy model in `src/backend/app/models/`:

```python
# src/backend/app/models/widget.py
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.database import Base


class Widget(Base):
    __tablename__ = "widgets"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)
```

Update `models/__init__.py` to export the new model.

### 3. Create Repository

Add a repository in `src/backend/app/repositories/`:

```python
# src/backend/app/repositories/widget_repository.py
from app.models.widget import Widget
from app.repositories.base import BaseRepository


class WidgetRepository(BaseRepository[Widget]):
    def get_by_name(self, name: str) -> list[Widget]:
        return self.db.query(Widget).filter(Widget.name == name).all()
```

### 4. Implement Service

Add business logic in `src/backend/app/services/`:

```python
# src/backend/app/services/widget_service.py
from sqlalchemy.orm import Session

from app.repositories.widget_repository import WidgetRepository
from app.schemas.widget import WidgetCreate, WidgetResponse


class WidgetService:
    def __init__(self, db: Session) -> None:
        self.repo = WidgetRepository(db)

    def create_widget(self, data: WidgetCreate) -> WidgetResponse:
        widget = self.repo.create(**data.model_dump())
        return WidgetResponse.model_validate(widget)

    def list_widgets(self) -> list[WidgetResponse]:
        widgets = self.repo.get_all()
        return [WidgetResponse.model_validate(w) for w in widgets]
```

### 5. Define Route

Create a router in `src/backend/app/api/v1/`:

```python
# src/backend/app/api/v1/widgets.py
from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_database_session
from app.schemas.widget import WidgetCreate, WidgetResponse
from app.services.widget_service import WidgetService

router = APIRouter(prefix="/widgets", tags=["Widgets"])


@router.post("/", response_model=WidgetResponse)
def create_widget(
    data: WidgetCreate,
    db: Annotated[Session, Depends(get_database_session)],
) -> WidgetResponse:
    return WidgetService(db).create_widget(data)


@router.get("/", response_model=Sequence[WidgetResponse])
def list_widgets(
    db: Annotated[Session, Depends(get_database_session)],
) -> Sequence[WidgetResponse]:
    return WidgetService(db).list_widgets()
```

### 6. Register Router

Add the router to `src/backend/app/api/v1/router.py`:

```python
from app.api.v1.widgets import router as widgets_router

api_router.include_router(widgets_router)
```

### 7. Write Tests

Create tests in `tests/unit/` and `tests/integration/`:

```python
# tests/unit/test_widget_service.py

def test_create_widget(db_session):
    service = WidgetService(db_session)
    result = service.create_widget(WidgetCreate(name="Test"))
    assert result.name == "Test"
    assert result.id is not None


# tests/integration/test_widgets_api.py

def test_create_widget_api(client, db_session):
    response = client.post("/api/v1/widgets/", json={"name": "Test"})
    assert response.status_code == 200
    assert response.json()["name"] == "Test"
```

---

## Adding AI Providers

Follow these steps to integrate a new AI provider (e.g., OpenAI, Anthropic, Gemini):

### 1. Implement Provider Class

Create a provider in the appropriate `src/backend/app/ai/` subdirectory:

```python
# src/backend/app/ai/llm/openai_llm_provider.py
from app.ai.providers.base import LLMProvider


class OpenAILLMProvider(LLMProvider):
    def __init__(self, model: str = "gpt-4o", api_key: str | None = None) -> None:
        self._model = model
        self._api_key = api_key or os.getenv("OPENAI_API_KEY")

    def generate(self, prompt: str, **kwargs: dict) -> str:
        from openai import OpenAI
        client = OpenAI(api_key=self._api_key)
        response = client.chat.completions.create(
            model=self._model,
            messages=[{"role": "user", "content": prompt}],
            **kwargs,
        )
        return response.choices[0].message.content

    @property
    def model(self) -> str:
        return self._model
```

For embedding providers:

```python
# src/backend/app/ai/providers/openai_embedding_provider.py
from app.ai.providers.base import EmbeddingProvider


class OpenAIEmbeddingProvider(EmbeddingProvider):
    def __init__(self, model: str = "text-embedding-3-small", api_key: str | None = None) -> None:
        self._model = model
        self._api_key = api_key or os.getenv("OPENAI_API_KEY")

    def generate(self, texts: list[str]) -> list[list[float]]:
        from openai import OpenAI
        client = OpenAI(api_key=self._api_key)
        response = client.embeddings.create(model=self._model, input=texts)
        return [item.embedding for item in response.data]

    @property
    def model(self) -> str:
        return self._model

    @property
    def dimension(self) -> int:
        return 1536
```

### 2. Register in Service

Update `src/backend/app/services/eligibility_service.py` (or the relevant service) to support the new provider:

```python
class EligibilityService:
    def __init__(
        self,
        db: Session,
        refund_repo: RefundRepository,
        policy_repo: PolicyRepository,
        llm_provider: LLMProvider | None = None,
        embedding_provider: EmbeddingProvider | None = None,
        vector_store: VectorStore | None = None,
    ) -> None:
        provider_type = os.getenv("LLM_PROVIDER", "ollama")
        if provider_type == "ollama":
            self.llm = llm_provider or OllamaLLMProvider(...)
        elif provider_type == "openai":
            self.llm = llm_provider or OpenAILLMProvider(...)
        ...
```

### 3. Configure Environment Variable

Add the provider choice and credentials to `.env`:

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
OPENAI_LLM_MODEL=gpt-4o
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
```

Update `src/backend/app/core/config.py` to read the new variables.

### 4. Update Mock Patches

Add the new provider's import paths to `_patch_ai_deps` in `conftest.py`:

```python
patch("app.ai.llm.openai_llm_provider.OpenAILLMProvider", return_value=mock_llm_provider),
patch("app.services.eligibility_service.OpenAILLMProvider", return_value=mock_llm_provider),
patch("app.api.v1.eligibility.OpenAILLMProvider", return_value=mock_llm_provider),
```

---

## Adding New Prompt Templates

### 1. Create Template File

Add a template to `src/backend/app/ai/prompts/` or `backend/prompts/`:

```python
# src/backend/app/ai/prompts/eligibility_refund.py
ELIGIBILITY_REFUND_PROMPT = """
You are an airline refund eligibility assessor. Analyze the following refund request
and determine eligibility based on the provided policy documents.

## Refund Request Context
{refund_context}

## Applicable Policies
{policy_context}

## Instructions
1. Determine if the passenger is eligible for a refund.
2. Provide a confidence score (0-100).
3. Cite specific policy references that support your decision.
4. List any missing information that would affect the assessment.
5. Recommend the next action.

## Output Format
{output_format}
"""
```

### 2. Update PromptBuilder

Add a method to `PromptBuilder` (in `src/backend/app/ai/prompts/__init__.py` or a dedicated builder):

```python
class PromptBuilder:
    ...

    def build_eligibility_prompt(
        self,
        refund_context: dict,
        policy_context: str,
    ) -> str:
        return ELIGIBILITY_REFUND_PROMPT.format(
            refund_context=json.dumps(refund_context, indent=2),
            policy_context=policy_context,
            output_format=ELIGIBILITY_OUTPUT_FORMAT,
        )
```

### 3. Test with ResponseValidator

Create or update tests to validate the prompt output:

```python
# tests/unit/test_prompt_builder.py
def test_eligibility_prompt_builds_correctly():
    builder = PromptBuilder()
    prompt = builder.build_eligibility_prompt(
        refund_context={"passenger": "John Doe", "amount": 500.00},
        policy_context="Full refund within 24 hours of booking.",
    )
    assert "John Doe" in prompt
    assert "Full refund within 24 hours" in prompt
    assert json.loads(prompt.split("{")[-1].rstrip("}"))  # validates JSON format
```

Update `ResponseValidator` to handle the new prompt output:

```python
# tests/unit/test_response_validator.py
def test_validates_eligibility_response():
    validator = ResponseValidator()
    result = validator.validate_eligibility(
        '{"eligibility": "eligible", "confidence": 85, ...}'
    )
    assert result.is_valid
    assert result.data["eligibility"] == "eligible"
```

---

## Adding New Policy Types

### 1. Add Enum Value

Add the new category to `src/backend/app/models/enums.py`:

```python
class PolicyCategory(str, Enum):
    REFUND = "refund"
    CANCELLATION = "cancellation"
    BAGGAGE = "baggage"
    TRAVEL = "travel"
    GENERAL = "general"
    DELAY = "delay"            # new
    UPGRADE = "upgrade"        # new
    OTHER = "other"
```

### 2. Handle in Service Logic

Update the relevant service (e.g., `PolicyService`, `EligibilityService`) to handle the new category:

```python
class PolicyService:
    def get_policies_by_category(self, category: PolicyCategory) -> list[PolicyDocument]:
        return self.repo.get_by_category(category)

    def apply_policy_rules(self, refund: RefundRequest, policies: list[PolicyDocument]) -> PolicyResult:
        for policy in policies:
            if policy.category == PolicyCategory.DELAY:
                return self._apply_delay_policy(refund, policy)
            elif policy.category == PolicyCategory.UPGRADE:
                return self._apply_upgrade_policy(refund, policy)
            ...
```

### 3. Update Tests

Add test coverage for the new policy type:

```python
# tests/unit/test_policy_service.py
def test_apply_delay_policy(db_session, seeded_refund):
    policy = make_policy_document(category=PolicyCategory.DELAY)
    db_session.add(policy)
    db_session.commit()
    service = PolicyService(db_session)
    result = service.apply_policy_rules(seeded_refund, [policy])
    assert result is not None


# tests/integration/test_policies_api.py
def test_create_delay_policy(client, db_session):
    response = client.post("/api/v1/policies/", json={
        "title": "Delay Compensation Policy",
        "category": "delay",
        ...
    })
    assert response.status_code == 200
    assert response.json()["category"] == "delay"
```

Update factory helpers in `conftest.py` if the new policy type requires additional fields.

---

## Troubleshooting

### Database Issues

| Symptom | Cause | Solution |
|---|---|---|
| `no such table` in tests | In-memory SQLite with threaded TestClient | Use file-based SQLite (already configured in `conftest.py`) |
| `database is locked` | Concurrent write access | Use WAL mode or single-writer pattern |
| Migrations not applied | Missing Alembic run | Currently using `Base.metadata.create_all()` — ensure it runs on startup |
| Test data conflicts | Seed data vs fixture data | `initialize_database` is patched out in tests |

### AI Connection Issues

| Symptom | Cause | Solution |
|---|---|---|
| `Connection refused` to Ollama | Ollama not running | `ollama serve` or `docker compose up ollama` |
| Model not found | Model not pulled | `ollama pull llama3.2:1b` |
| Timeout in tests | Real AI provider called | Ensure `_patch_ai_deps` autouse fixture is active |
| Embedding dimension mismatch | Model changed | Clear `chroma_data/` and re-ingest |

### Test Failures

| Symptom | Cause | Solution |
|---|---|---|
| `ApplicationError` not raised | Wrong error code assertion | Use `exc_info.value.error_code`, not `match=` |
| Mock not patched | Import path mismatch | Add patch path for all modules that import the mocked class |
| `TestClient` returns 422 | Schema validation error | Check request body matches Pydantic schema |
| `db_session` fixture error | Engine disposed | Check `pytest_unconfigure` cleanup — engine is disposed once |
| Tests pass in isolation, fail in suite | Shared state leak | Ensure each test uses fresh `db_session` |

### Docker Issues

| Symptom | Cause | Solution |
|---|---|---|
| Container exits immediately | Port conflict | Change port mapping in `docker-compose.yml` |
| Ollama healthcheck failing | Model not ready | Increase `start_period` — pulling models can take minutes |
| Backend can't connect to Ollama | Network mismatch | Both services must be on `aeroassist-net` |
| Frontend shows blank page | Nginx proxy misconfig | Check `nginx.conf` for correct `proxy_pass` to backend |
| Volume permission denied | UID mismatch | Ensure `uploads/` and `chroma_data/` directories exist and are writable |
