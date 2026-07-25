# AeroAssist AI - Agent Context

## Testing

### Running Tests
```bash
# Activate venv first
source .venv/bin/activate

# Run all tests
PYTHONPATH=src/backend python -m pytest src/backend/tests/

# Run specific categories
PYTHONPATH=src/backend python -m pytest src/backend/tests/unit/    # 101 tests
PYTHONPATH=src/backend python -m pytest src/backend/tests/integration/  # 38 tests
PYTHONPATH=src/backend python -m pytest src/backend/tests/e2e/         # 4 tests
PYTHONPATH=src/backend python -m pytest src/backend/tests/database/    # 4 tests

# Run with coverage
PYTHONPATH=src/backend python -m pytest src/backend/tests/ --cov=app --cov-report=term-missing
```

### Test Architecture (147 tests total)

#### Directory Layout
```
src/backend/tests/
  conftest.py            # Shared fixtures, factories, AI mocks
  unit/                  # 101 tests - isolated service/repo/utility tests
  integration/           # 38 tests - API endpoints via TestClient
  e2e/                   # 4 tests - full user workflow scenarios
  database/              # 4 tests - seed data verification
```

#### Conftest Key Behaviors
- **File-based SQLite**: `DATABASE_URL` points to a temp file (not `:memory:`) so data is visible across threads (TestClient runs requests in worker threads).
- **`db_session` fixture**: drops + recreates all tables before each test, drops after cleanup. Uses `app.database.database.engine` (single shared engine).
- **`client` fixture**: FastAPI TestClient with `get_database_session` overridden to use `db_session`. Patches `initialize_database` to skip seeding during tests.
- **`_patch_ai_deps` (autouse)**: Patches `OllamaLLMProvider`, `OllamaEmbeddingProvider`, `ChromaVectorStore` at ALL import paths (source modules + service + API modules) to prevent real connection attempts.
- **Factory helpers**: `make_passenger()`, `make_booking()`, `make_refund_request()`, `make_policy_document()`, `make_policy_chunk()`
- **Seeded fixtures**: `seeded_passenger`, `seeded_booking`, `seeded_refund`, `seeded_policy`, `seeded_chunk`

### Key Lessons
1. **SQLite `:memory:` + threading**: `SingletonThreadPool` creates a separate in-memory database per thread. TestClient runs requests in worker threads, so `:memory:` causes "no such table" errors. Use file-based SQLite instead.
2. **AI dependency mocking**: Must patch at BOTH the source module AND all importing modules, because module-level `from ... import ...` copies the reference at import time.
3. **`initialize_database` seeding**: The app's startup event seeds test data that conflicts with fixture defaults. Keep it patched out during tests.
4. **`ApplicationError.match`**: Error codes live in `exc.error_code`, not in `str(exc)`. Use `pytest.raises(ApplicationError) as exc_info; assert exc_info.value.error_code == "CODE"` instead of `match="CODE"`.
