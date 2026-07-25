# Documentation Standards

## Overview

This document defines the engineering standards for all technical work in the AeroAssist AI project. Standards are organized by discipline: backend, frontend, API, database, AI, logging, error handling, and documentation.

---

## Backend Standards

### Python
- Use **Python 3.11+** with type hints on all function signatures and class attributes
- Follow PEP 8 for code style (line length: 120 characters max)
- Use `from __future__ import annotations` at top of files using deferred annotations
- Prefer `pathlib.Path` over `os.path` for filesystem operations
- Use `datetime.now(UTC)` from `datetime` module, never naive datetimes

### Project Structure
```
src/backend/app/
├── api/v1/       — Route handlers (thin controllers)
├── core/          — Config, exceptions, logging, security, response helpers
├── database/      — Engine setup, session factory, seed data
├── middleware/     — Request context, logging middleware
├── models/        — SQLAlchemy ORM models, enums, mixins
├── repositories/  — Data access layer (CRUD operations)
├── schemas/       — Pydantic request/response models
└── services/      — Business logic layer
```

### Services
- Each service class inherits from `BaseService`
- Services are stateless or receive session via constructor injection
- Single-responsibility: one service per bounded context
- Business rules live in services, not repositories or routes

### Repositories
- Each repository inherits from `BaseRepository[ModelType]`
- Repositories encapsulate all SQLAlchemy queries
- No business logic in repositories
- Return ORM model instances, not dicts

### Schemas
- All request/response models use Pydantic v2 `BaseModel`
- Request schemas use `field_validator` for input normalization
- Response schemas set `model_config = ConfigDict(from_attributes=True)` for ORM compatibility
- Use `Decimal` for monetary fields, `datetime` for timestamps

### Imports
- Standard library → third-party → application (grouped and sorted)
- Avoid circular imports by using `TYPE_CHECKING` annotations where needed

---

## Frontend Standards

### Architecture
- Vanilla JavaScript (ES6+) with ES modules (`import`/`export`)
- No build tools, transpilers, or npm packages
- CSS custom properties for theming (defined in `styles.css`)
- Shared API client in `api.js` — all backend calls through single module

### File Organization
```
src/frontend/
├── index.html          — Landing page
├── pages/              — Feature pages
│   ├── dashboard.html
│   ├── refund-intake.html
│   ├── tracking.html
│   └── code-review.html
└── assets/
    ├── css/
    │   ├── styles.css       — Global styles, variables, layout
    │   ├── dashboard.css    — Dashboard-specific
    │   └── refund.css       — Refund form-specific
    └── js/
        ├── api.js           — API client, shared utilities
        ├── app.js           — Legacy SPA routing
        ├── dashboard.js     — Dashboard logic
        ├── refund.js        — Refund intake logic
        ├── tracking.js      — Case tracking logic
        └── code-review.js   — Code review UI logic
```

### Conventions
- Use `const` and `let`, never `var`
- Use arrow functions for callbacks and short functions
- Use template literals for string interpolation
- Use `async/await` for all async operations
- Fetch API for HTTP — no XMLHttpRequest
- CSS class names use kebab-case
- Semantic HTML5 elements (`<header>`, `<main>`, `<section>`, `<article>`)

---

## API Standards

### Response Envelope
All API responses use a standard envelope:

```json
{
  "success": true,
  "message": "Operation completed.",
  "data": { ... }
}
```

Error responses:
```json
{
  "success": false,
  "error_code": "VALIDATION_ERROR",
  "message": "Validation failed.",
  "details": null
}
```

### Versioning
- All routes under `/api/v1/` namespace
- Two router registrations: root-level and versioned prefix

### HTTP Methods
| Method | Purpose |
|--------|---------|
| GET | Read resources (list, retrieve) |
| POST | Create resources or trigger actions |
| PUT | Update existing resources |
| DELETE | Remove resources (not in current scope) |

### Status Codes
- `200` — Success
- `201` — Created
- `400` — Application error / bad request
- `422` — Validation error
- `404` — Resource not found
- `500` — Internal server error

### Error Codes
- `APPLICATION_ERROR` — General application error
- `DATABASE_ERROR` — Database operation failure
- `AI_SERVICE_ERROR` — AI service failure
- `VALIDATION_ERROR` — Input validation failure
- `FOLDER_NOT_FOUND` — Code review target not found
- `REFUND_NOT_FOUND` — Refund request not found
- `INTERNAL_SERVER_ERROR` — Unhandled exception

---

## Database Standards

### ORM
- SQLAlchemy 2.0 style: `Mapped` columns, `mapped_column()`, `relationship()`
- All models inherit from `Base` (DeclarativeBase) and use mixins

### Mixins
- `TimestampMixin` — `created_at`, `updated_at`
- `AuditMixin` — `created_by`, `updated_by`, `actor_role`
- `SoftDeleteMixin` — `is_deleted`, `deleted_at`, `deleted_by`

### Naming
- Tables: plural snake_case (`refund_requests`, `validation_results`)
- Columns: snake_case
- Indexes: `ix_{table}_{column}`
- Unique constraints: `uq_{table}_{column}`
- Check constraints: `ck_{table}_{description}`

### Schema Evolution
- Development only: auto-recreate on staleness detection (SQLite)
- Production: Alembic migrations (configured but not in active use)

### Seed Data
- 12 demo cases in SEED_CASES list
- Incremental seeding — skips existing request IDs
- Seeded data includes passengers, bookings, refund requests, and status history

---

## AI Standards

### Architecture
- AI is **advisory only** — never auto-decisioning
- Two AI providers: Google Gemini (assessment) and OpenAI-compatible (validation)
- Deterministic mock fallback when API keys are absent
- All AI outputs include provider identifier (`gemini`, `openai`, or `fallback`)

### Google Gemini (RefundAIService)
- Primary assessment provider
- Uses `google-genai` library
- Prompt includes: refund policy text, booking details, cancellation details, refund calculation
- Response parsed from structured JSON
- Falls back on any exception gracefully

### OpenAI-Compatible (ValidationService)
- Validation summary generation
- Uses `openai` library with configurable `base_url` and `model`
- System prompt instructs concise operational language
- Set to `temperature=0` for deterministic output
- Falls back silently on any exception

### Mock Fallback
- Deterministic logic based on validation results
- Does not require any API key or network access
- Provides consistent output for demo reliability

### Prompt Engineering Principles
- No markdown or explanation in structured JSON responses
- Explicit formatting instructions ("Return ONLY valid JSON")
- Context window managed — only relevant data included
- Temperature control for reproducibility
- Policy text loaded from file to ground responses

---

## Logging Standards

### Format
All logs use **JSON structured logging** for machine readability.

```json
{"level": "INFO", "logger": "app.refund_service", "message": "refund_created", "time": "2026-07-25 10:30:00"}
```

### Loggers
- Root logger: application-wide logging (console + file)
- `app.access`: HTTP access log (file only, not propagated)

### Log Files
- `logs/backend.log` — Application log (rotated, 1MB max, 3 backups)
- `logs/access.log` — Access log (rotated, 1MB max, 3 backups)

### Levels
| Level | Usage |
|-------|-------|
| ERROR | Application exceptions, AI failures, database errors |
| WARNING | Schema staleness, configuration issues |
| INFO | Startup/shutdown, database init, seed, refund operations |
| DEBUG | Detailed flow tracing (not configured by default) |

### Context
- Every log record includes `request_id` (injected via `RequestContextFilter`)
- Structured `extra` dict for machine-parseable metadata
- Exception info included via `exc_info` parameter

---

## Error Handling Standards

### Exception Hierarchy
```
Exception
└── ApplicationError (base)
    ├── DatabaseError
    └── AIServiceError
```

### Handler Registration
All handlers registered in `register_exception_handlers(app)`:
- `ApplicationError` → 400 response with error code
- `DatabaseError` → re-routed to SQLAlchemy handler → 500
- `AIServiceError` → 400 response with AI_SERVICE_ERROR
- `RequestValidationError` → 422 with field-level error details
- `HTTPException` → pass-through with original status code
- `SQLAlchemyError` → 500 with generic message
- `Exception` → 500 catch-all with generic message

### Principles
- Never expose internal error details to client
- Log all exceptions with context before returning response
- Validate at schema level (Pydantic) before service level
- Catch specific exceptions, never bare `except:`

---

## Documentation Standards

### Format
- All documentation in **Markdown** (.md)
- Use relative links between documents
- Code blocks with language annotation for examples

### ADR Format
Each ADR includes:
1. Title and ID
2. Status (Accepted / Proposed / Superseded / Deprecated)
3. Context — why the decision was needed
4. Decision — what was decided
5. Alternatives Considered — options weighed
6. Consequences — impact of the decision

### File Naming
- ADRs: `NNNN-title-with-dashes.md`
- Standards: descriptive names in `docs/standards/`
- SDLC: prefix with phase number (`phase-NN-description/`)

### Review Process
- All documentation reviewed against verified implementation
- No fabricated or speculative content
- Outdated documentation replaced, not amended
- Contradictions resolved in favor of actual implementation
