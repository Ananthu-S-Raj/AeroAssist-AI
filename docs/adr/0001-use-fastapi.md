# ADR 0001 - Use FastAPI as Backend Framework

## Status

Accepted

## Context

The project requires a modern, high-performance web framework for building RESTful APIs with automatic OpenAPI documentation. The framework must support async operations, strong type safety, and schema validation out of the box.

## Decision

We will use FastAPI as the primary web framework for the backend API.

## Alternatives Considered

- **Flask:** Mature but lacks built-in async support and automatic OpenAPI generation. Would require additional libraries (Flask-RESTful, marshmallow) for equivalent functionality.
- **Django REST Framework:** Full-featured but heavier and more opinionated. Excessive for a focused refund workflow application. Adds unnecessary ORM coupling.
- **Starlette:** Lower-level than FastAPI; would require manual OpenAPI integration and validation wiring.

## Consequences

- Automatic Swagger UI at `/docs` and ReDoc at `/redoc`
- Native async support for future scalability
- Strong type safety via Pydantic model integration
- Built-in validation with clear error messages
- Learning curve for team members unfamiliar with FastAPI
- Smaller community than Flask or Django for troubleshooting
