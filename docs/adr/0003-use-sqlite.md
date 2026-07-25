# ADR 0003 - Use SQLite as Database Engine

## Status

Accepted

## Context

The project requires a lightweight, zero-configuration database solution for storing application data including passengers, bookings, refund requests, validation results, eligibility assessments, audit logs, and AI execution history. The solution must support ACID transactions, standard SQL, and easy setup without a separate database server.

## Decision

We will use SQLite as the database engine, accessed through SQLAlchemy 2.0 ORM.

## Alternatives Considered

- **PostgreSQL:** More feature-rich but requires a separate database server, installation, and ongoing administration. Overkill for a hackathon demo.
- **MySQL:** Similar overhead to PostgreSQL. Adds deployment complexity.
- **MongoDB:** NoSQL document store. Would require different data modeling and lack SQL-based reporting and joins used in the current schema.

## Consequences

- Self-contained, serverless, zero-configuration database
- No separate database process to manage
- Easy setup — database file created automatically on application startup
- ACID-compliant transactions
- Limited concurrent write scalability (not an issue for hackathon scope)
- Automatic schema re-creation on staleness detection (demo-friendly)
- Database file tracked in repository (convenience for demo, not production practice)
