# Database Design and Data Model

## Document Metadata
- Document ID: DBD-001
- Version: 1.0.0
- AI Agent: Enterprise Database Architect AGT-003
- Prompt ID: PRM-004
- Generated Date: 2026-07-24
- Dependencies: [`00_PROJECT_CHARTER.md`](docs/sdlc/phase-00-project-initiation/00_PROJECT_CHARTER.md), [`01_FUNCTIONAL_REQUIREMENTS_DOCUMENT.md`](docs/sdlc/phase-01-requirement-engineering/01_FUNCTIONAL_REQUIREMENTS_DOCUMENT.md), [`02_APPLICATION_AND_TECHNICAL_ARCHITECTURE.md`](docs/sdlc/phase-03-architecture-design/02_APPLICATION_AND_TECHNICAL_ARCHITECTURE.md)
- Referenced Documents: [`00_PROJECT_CHARTER.md`](docs/sdlc/phase-00-project-initiation/00_PROJECT_CHARTER.md), [`01_FUNCTIONAL_REQUIREMENTS_DOCUMENT.md`](docs/sdlc/phase-01-requirement-engineering/01_FUNCTIONAL_REQUIREMENTS_DOCUMENT.md), [`02_APPLICATION_AND_TECHNICAL_ARCHITECTURE.md`](docs/sdlc/phase-03-architecture-design/02_APPLICATION_AND_TECHNICAL_ARCHITECTURE.md), [`README.md`](docs/sdlc/phase-04-database-design/README.md)
- Review Status: Draft

## 1. Executive Summary
This document defines the implementation-ready database design for AeroAssist AI using SQLite as the primary persistence engine and PostgreSQL as the future migration target. The design is derived exclusively from the approved charter, FRD, and application architecture and provides the authoritative baseline for backend models, SQLAlchemy ORM entities, migration planning, APIs, tests, and traceability.

The schema is structured to support the end-to-end refund workflow defined by `REQ-001` through `REQ-020`, including structured request intake, booking and passenger validation, missing information detection, policy evidence storage, eligibility assessment, AI-generated summary and reminder persistence, assignment, lifecycle management, prompt and AI execution auditability, review decision tracking, and enterprise-grade traceability.

## 2. Database Design Goals
| Goal ID | Goal | Related Requirements |
|---|---|---|
| DG-01 | Persist all operational refund workflow data in a normalized and implementation-ready schema | REQ-001 to REQ-019 |
| DG-02 | Support SQLAlchemy ORM implementation with SQLite compatibility and PostgreSQL migration readiness | REQ-003, REQ-017, REQ-020 |
| DG-03 | Preserve complete auditability for user actions, AI prompts, AI outputs, assignments, and status transitions | REQ-011, REQ-019 |
| DG-04 | Maintain end-to-end traceability across database entities, APIs, modules, screens, agents, and future tests | REQ-020 |
| DG-05 | Support QA validation through explicit constraints, referential integrity, and testable field definitions | REQ-004, REQ-005, REQ-009, REQ-019 |
| DG-06 | Enable responsible AI storage patterns including prompt provenance, evidence, confidence, recommendations, and review decisions | REQ-010 to REQ-015, REQ-019 |

## 3. Database Design Principles
| Principle ID | Principle | Rationale | Related Requirements |
|---|---|---|---|
| DP-01 | Normalize to at least third normal form | Reduce redundancy and improve integrity | REQ-003, REQ-020 |
| DP-02 | Use surrogate primary keys with stable business identifiers | Simplify joins and ORM mapping while preserving business traceability | REQ-003, REQ-017 |
| DP-03 | Separate transactional, audit, and AI evidence data | Improve maintainability and governance | REQ-011, REQ-019 |
| DP-04 | Store AI outputs with provenance and review linkage | Support explainability and human-in-the-loop control | REQ-013, REQ-014, REQ-015, REQ-019 |
| DP-05 | Design SQLite-compatible DDL and naming conventions aligned with SQLAlchemy and Alembic | Enable immediate implementation readiness | REQ-020 |
| DP-06 | Prefer explicit foreign keys, checks, defaults, and indexes | Improve reliability, testability, and performance | REQ-004, REQ-017, REQ-019 |
| DP-07 | Model lifecycle as auditable status events rather than a single opaque field history | Support tracking and governance review | REQ-017, REQ-019 |

## 4. Data Architecture
The data architecture is divided into six major domains:
- Party and booking data for passenger and reservation context
- Refund workflow data for requests, missing information, assignments, and status history
- Validation and assessment data for structured rule outcomes
- AI evidence and explainability data for prompts, executions, confidence, recommendations, and summaries
- Review governance data for human decisions and overrides
- Audit and traceability data for compliance, QA, and operational review

```mermaid
erDiagram
    PASSENGER ||--o{ BOOKING : owns
    PASSENGER ||--o{ REFUND_REQUEST : submits
    BOOKING ||--o{ REFUND_REQUEST : supports
    REFUND_REQUEST ||--o{ VALIDATION_RESULT : has
    REFUND_REQUEST ||--o{ MISSING_INFORMATION : has
    REFUND_REQUEST ||--o{ POLICY_REFERENCE : references
    REFUND_REQUEST ||--o{ POLICY_EVIDENCE : contains
    REFUND_REQUEST ||--o{ ELIGIBILITY_ASSESSMENT : produces
    REFUND_REQUEST ||--o{ AI_SUMMARY : produces
    REFUND_REQUEST ||--o{ REMINDER : generates
    REFUND_REQUEST ||--o{ ASSIGNMENT : routes
    REFUND_REQUEST ||--o{ STATUS_HISTORY : changes
    REFUND_REQUEST ||--o{ AUDIT_LOG : logs
    REFUND_REQUEST ||--o{ PROMPT_HISTORY : uses
    REFUND_REQUEST ||--o{ AI_AGENT_EXECUTION : invokes
    REFUND_REQUEST ||--o{ AI_EXECUTION_LOG : traces
    REFUND_REQUEST ||--o{ AI_CONFIDENCE_SCORE : scores
    REFUND_REQUEST ||--o{ AI_RECOMMENDATION : recommends
    REFUND_REQUEST ||--o{ REVIEW_DECISION : reviewed_by
    PROMPT_HISTORY ||--o{ AI_AGENT_EXECUTION : drives
    AI_AGENT_EXECUTION ||--o{ AI_EXECUTION_LOG : emits
    AI_AGENT_EXECUTION ||--o{ AI_CONFIDENCE_SCORE : records
    POLICY_REFERENCE ||--o{ POLICY_EVIDENCE : supports
    AI_RECOMMENDATION ||--o{ REVIEW_DECISION : evaluated_by
```

## 5. Logical Data Model
| Logical Entity | Description | Related Requirements | Related Modules |
|---|---|---|---|
| Passenger | Passenger master for refund request ownership and contact context | REQ-001, REQ-002 | MOD-001 |
| Booking | Booking and itinerary reference context | REQ-002, REQ-005, REQ-006 | MOD-001, MOD-002 |
| RefundRequest | Core case record and lifecycle anchor | REQ-001, REQ-003, REQ-017 | MOD-001, MOD-008 |
| ValidationResult | Validation findings and blockers | REQ-004 to REQ-009 | MOD-002 |
| MissingInformation | Explicit missing fields or required documents | REQ-007, REQ-008, REQ-015 | MOD-002, MOD-006 |
| PolicyReference | Policy source metadata used during evaluation | REQ-010, REQ-011 | MOD-003 |
| PolicyEvidence | Detailed policy evidence snippets and retrieval context | REQ-010, REQ-011 | MOD-003 |
| EligibilityAssessment | Advisory readiness and eligibility support result | REQ-012, REQ-013 | MOD-004 |
| AISummary | Reviewer-facing AI summary persistence | REQ-014 | MOD-005 |
| Reminder | Passenger reminder draft and delivery state | REQ-015 | MOD-006 |
| Assignment | Routing and ownership decision | REQ-016 | MOD-007 |
| StatusHistory | Lifecycle change history | REQ-017, REQ-019 | MOD-008 |
| AuditLog | User and system action evidence | REQ-019 | MOD-009 |
| PromptHistory | Prompt template and invocation context | REQ-013, REQ-014, REQ-015, REQ-019 | MOD-005, MOD-006, MOD-009 |
| AIAgentExecution | Agent run metadata and outcome | REQ-010 to REQ-015, REQ-019 | MOD-003 to MOD-009 |
| AIExecutionLog | Step-level AI execution events | REQ-019 | MOD-009 |
| AIConfidenceScore | Confidence and explainability metrics | REQ-012, REQ-013, REQ-014 | MOD-004, MOD-005 |
| AIRecommendation | Structured recommendation output | REQ-012, REQ-014, REQ-016 | MOD-004, MOD-005, MOD-007 |
| ReviewDecision | Human acceptance, adjustment, or rejection of AI-supported output | REQ-013, REQ-019 | MOD-004, MOD-009 |

## 6. Physical Data Model
Physical design assumptions:
- Use SQLite-compatible types such as `INTEGER`, `TEXT`, `REAL`, `NUMERIC`, and ISO timestamp text values.
- Use snake_case table and column names for SQLAlchemy and Alembic compatibility.
- Use surrogate integer primary keys named `<table>_id`.
- Preserve business identifiers such as `request_number` and `execution_reference` with unique constraints.
- Enforce enumerated values through `CHECK` constraints in SQLite and plan conversion to native enums in PostgreSQL.

## 7. ER Diagram
```mermaid
erDiagram
    PASSENGER {
        INTEGER passenger_id PK
        TEXT passenger_code UK
        TEXT full_name
        TEXT email
        TEXT phone
        TEXT data_classification
    }
    BOOKING {
        INTEGER booking_id PK
        INTEGER passenger_id FK
        TEXT pnr UK
        TEXT ticket_number UK
        TEXT route_origin
        TEXT route_destination
    }
    REFUND_REQUEST {
        INTEGER refund_request_id PK
        INTEGER passenger_id FK
        INTEGER booking_id FK
        TEXT request_number UK
        TEXT current_status
        TEXT refund_reason
        TEXT payment_method_status
    }
    VALIDATION_RESULT {
        INTEGER validation_result_id PK
        INTEGER refund_request_id FK
        TEXT validation_type
        TEXT validation_status
        TEXT severity
    }
    MISSING_INFORMATION {
        INTEGER missing_information_id PK
        INTEGER refund_request_id FK
        TEXT item_type
        TEXT item_name
        INTEGER is_resolved
    }
    POLICY_REFERENCE {
        INTEGER policy_reference_id PK
        INTEGER refund_request_id FK
        TEXT policy_code
        TEXT policy_source
        TEXT policy_version
    }
    POLICY_EVIDENCE {
        INTEGER policy_evidence_id PK
        INTEGER refund_request_id FK
        INTEGER policy_reference_id FK
        TEXT evidence_excerpt
        TEXT evidence_type
    }
    ELIGIBILITY_ASSESSMENT {
        INTEGER eligibility_assessment_id PK
        INTEGER refund_request_id FK
        TEXT readiness_status
        TEXT eligibility_outcome
        TEXT rationale_summary
    }
    AI_SUMMARY {
        INTEGER ai_summary_id PK
        INTEGER refund_request_id FK
        TEXT summary_type
        TEXT summary_text
    }
    REMINDER {
        INTEGER reminder_id PK
        INTEGER refund_request_id FK
        TEXT reminder_channel
        TEXT reminder_text
        TEXT reminder_status
    }
    ASSIGNMENT {
        INTEGER assignment_id PK
        INTEGER refund_request_id FK
        TEXT assigned_team
        TEXT assigned_queue
        TEXT assignment_status
    }
    STATUS_HISTORY {
        INTEGER status_history_id PK
        INTEGER refund_request_id FK
        TEXT from_status
        TEXT to_status
        TEXT changed_at
    }
    AUDIT_LOG {
        INTEGER audit_log_id PK
        INTEGER refund_request_id FK
        TEXT event_type
        TEXT actor_type
        TEXT event_timestamp
    }
    PROMPT_HISTORY {
        INTEGER prompt_history_id PK
        INTEGER refund_request_id FK
        TEXT prompt_id
        TEXT agent_code
        TEXT prompt_hash
    }
    AI_AGENT_EXECUTION {
        INTEGER ai_agent_execution_id PK
        INTEGER refund_request_id FK
        INTEGER prompt_history_id FK
        TEXT agent_code
        TEXT execution_reference UK
        TEXT execution_status
    }
    AI_EXECUTION_LOG {
        INTEGER ai_execution_log_id PK
        INTEGER refund_request_id FK
        INTEGER ai_agent_execution_id FK
        TEXT log_stage
        TEXT log_message
    }
    AI_CONFIDENCE_SCORE {
        INTEGER ai_confidence_score_id PK
        INTEGER refund_request_id FK
        INTEGER ai_agent_execution_id FK
        TEXT score_type
        REAL confidence_score
    }
    AI_RECOMMENDATION {
        INTEGER ai_recommendation_id PK
        INTEGER refund_request_id FK
        INTEGER ai_agent_execution_id FK
        TEXT recommendation_type
        TEXT recommendation_text
    }
    REVIEW_DECISION {
        INTEGER review_decision_id PK
        INTEGER refund_request_id FK
        INTEGER ai_recommendation_id FK
        TEXT reviewer_decision
        TEXT decision_reason
    }

    PASSENGER ||--o{ BOOKING : owns
    PASSENGER ||--o{ REFUND_REQUEST : submits
    BOOKING ||--o{ REFUND_REQUEST : supports
    REFUND_REQUEST ||--o{ VALIDATION_RESULT : has
    REFUND_REQUEST ||--o{ MISSING_INFORMATION : tracks
    REFUND_REQUEST ||--o{ POLICY_REFERENCE : uses
    REFUND_REQUEST ||--o{ POLICY_EVIDENCE : stores
    REFUND_REQUEST ||--o{ ELIGIBILITY_ASSESSMENT : generates
    REFUND_REQUEST ||--o{ AI_SUMMARY : has
    REFUND_REQUEST ||--o{ REMINDER : sends
    REFUND_REQUEST ||--o{ ASSIGNMENT : routes
    REFUND_REQUEST ||--o{ STATUS_HISTORY : records
    REFUND_REQUEST ||--o{ AUDIT_LOG : audits
    REFUND_REQUEST ||--o{ PROMPT_HISTORY : invokes
    REFUND_REQUEST ||--o{ AI_AGENT_EXECUTION : executes
    REFUND_REQUEST ||--o{ AI_EXECUTION_LOG : traces
    REFUND_REQUEST ||--o{ AI_CONFIDENCE_SCORE : scores
    REFUND_REQUEST ||--o{ AI_RECOMMENDATION : recommends
    REFUND_REQUEST ||--o{ REVIEW_DECISION : reviews
    POLICY_REFERENCE ||--o{ POLICY_EVIDENCE : substantiates
    PROMPT_HISTORY ||--o{ AI_AGENT_EXECUTION : drives
    AI_AGENT_EXECUTION ||--o{ AI_EXECUTION_LOG : emits
    AI_AGENT_EXECUTION ||--o{ AI_CONFIDENCE_SCORE : measures
    AI_AGENT_EXECUTION ||--o{ AI_RECOMMENDATION : produces
    AI_RECOMMENDATION ||--o{ REVIEW_DECISION : evaluated_by
```

## 8. Database Schema Overview
| Table ID | Table Name | ORM Class | Primary Business Purpose |
|---|---|---|---|
| DB-001 | passenger | Passenger | Store passenger identity and contact context |
| DB-002 | booking | Booking | Store booking and itinerary references |
| DB-003 | refund_request | RefundRequest | Store core refund request and lifecycle state |
| DB-004 | validation_result | ValidationResult | Store field and rule validation outcomes |
| DB-005 | missing_information | MissingInformation | Store unresolved and resolved missing items |
| DB-006 | policy_reference | PolicyReference | Store policy source references |
| DB-007 | policy_evidence | PolicyEvidence | Store policy excerpts and supporting evidence |
| DB-008 | eligibility_assessment | EligibilityAssessment | Store readiness and eligibility support result |
| DB-009 | ai_summary | AISummary | Store AI-generated reviewer summary |
| DB-010 | reminder | Reminder | Store reminder draft and communication state |
| DB-011 | assignment | Assignment | Store team routing and queue ownership |
| DB-012 | status_history | StatusHistory | Store request lifecycle transitions |
| DB-013 | audit_log | AuditLog | Store user and system audit events |
| DB-014 | prompt_history | PromptHistory | Store prompt invocation context |
| DB-015 | ai_agent_execution | AIAgentExecution | Store AI agent execution metadata |
| DB-016 | ai_execution_log | AIExecutionLog | Store AI execution step logs |
| DB-017 | ai_confidence_score | AIConfidenceScore | Store confidence and explainability metrics |
| DB-018 | ai_recommendation | AIRecommendation | Store AI recommendations |
| DB-019 | review_decision | ReviewDecision | Store human review and override outcomes |

## 9. Complete Table Definitions

### DB-001 Passenger
| Attribute | Definition |
|---|---|
| Table ID | DB-001 |
| Table Name | passenger |
| ORM Class | Passenger |
| Purpose | Store passenger identity and contact information supporting refund intake and reminder workflows |
| Primary Key | passenger_id |
| Foreign Keys | None |
| Unique Constraints | uq_passenger_code, uq_passenger_email |
| Check Constraints | ck_passenger_classification |
| Default Values | passenger_code generated by application, data_classification default Internal |
| Indexes | idx_passenger_email, idx_passenger_full_name |
| Expected Record Volume | Low to medium in hackathon scale, moderate in future production |
| Related REQ IDs | REQ-001, REQ-002, REQ-015 |
| Related BR IDs | BR-001, BR-009 |
| Related US IDs | US-001, US-005 |
| Related SCR IDs | SCR-002, SCR-005 |
| Related API IDs | API-001, API-007 |
| Related MOD IDs | MOD-001, MOD-006 |
| Related AGT IDs | AGT-009 |
| Future TC IDs | TC-DB-001, TC-DB-002 |
| SQLAlchemy Mapping Guidance | Map as `Passenger` with one-to-many relationships to [`Booking`](src/backend/app/domain) and [`RefundRequest`](src/backend/app/domain); repository owned by `MOD-001`; validation ownership in `MOD-001` |
| Columns | `passenger_id INTEGER PK`, `passenger_code TEXT NOT NULL`, `full_name TEXT NOT NULL`, `email TEXT NOT NULL`, `phone TEXT`, `preferred_contact_channel TEXT NOT NULL DEFAULT 'Email'`, `data_classification TEXT NOT NULL DEFAULT 'Internal'`, `created_at TEXT NOT NULL`, `updated_at TEXT NOT NULL` |

```sql
CREATE TABLE passenger (
    passenger_id INTEGER PRIMARY KEY AUTOINCREMENT,
    passenger_code TEXT NOT NULL,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL,
    phone TEXT,
    preferred_contact_channel TEXT NOT NULL DEFAULT 'Email',
    data_classification TEXT NOT NULL DEFAULT 'Internal',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    CONSTRAINT uq_passenger_code UNIQUE (passenger_code),
    CONSTRAINT uq_passenger_email UNIQUE (email),
    CONSTRAINT ck_passenger_classification CHECK (data_classification IN ('Public','Internal','Confidential','Sensitive'))
);
CREATE INDEX idx_passenger_email ON passenger(email);
CREATE INDEX idx_passenger_full_name ON passenger(full_name);
```

### DB-002 Booking
| Attribute | Definition |
|---|---|
| Table ID | DB-002 |
| Table Name | booking |
| ORM Class | Booking |
| Purpose | Store booking identifiers, itinerary, cancellation reason, and payment method status |
| Primary Key | booking_id |
| Foreign Keys | passenger_id references passenger.passenger_id |
| Unique Constraints | uq_booking_pnr, uq_booking_ticket_number |
| Check Constraints | ck_booking_payment_method_status |
| Default Values | payment_method_status default Missing |
| Indexes | idx_booking_passenger_id, idx_booking_route, idx_booking_pnr |
| Expected Record Volume | Low to medium |
| Related REQ IDs | REQ-002, REQ-005, REQ-006, REQ-007 |
| Related BR IDs | BR-001, BR-002, BR-005 |
| Related US IDs | US-001, US-002 |
| Related SCR IDs | SCR-002, SCR-003 |
| Related API IDs | API-001, API-003 |
| Related MOD IDs | MOD-001, MOD-002 |
| Related AGT IDs | AGT-004 |
| Future TC IDs | TC-DB-003, TC-DB-004 |
| SQLAlchemy Mapping Guidance | Map as `Booking` with many-to-one relationship to `Passenger`; repository in `MOD-001`; validation ownership in `MOD-002` |
| Columns | `booking_id INTEGER PK`, `passenger_id INTEGER NOT NULL`, `pnr TEXT NOT NULL`, `ticket_number TEXT NOT NULL`, `route_origin TEXT NOT NULL`, `route_destination TEXT NOT NULL`, `travel_date TEXT`, `cancellation_reason TEXT NOT NULL`, `payment_method_status TEXT NOT NULL DEFAULT 'Missing'`, `payment_method_value TEXT`, `created_at TEXT NOT NULL`, `updated_at TEXT NOT NULL` |

```sql
CREATE TABLE booking (
    booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
    passenger_id INTEGER NOT NULL,
    pnr TEXT NOT NULL,
    ticket_number TEXT NOT NULL,
    route_origin TEXT NOT NULL,
    route_destination TEXT NOT NULL,
    travel_date TEXT,
    cancellation_reason TEXT NOT NULL,
    payment_method_status TEXT NOT NULL DEFAULT 'Missing',
    payment_method_value TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    CONSTRAINT uq_booking_pnr UNIQUE (pnr),
    CONSTRAINT uq_booking_ticket_number UNIQUE (ticket_number),
    CONSTRAINT ck_booking_payment_method_status CHECK (payment_method_status IN ('Available','Missing','PendingValidation')),
    FOREIGN KEY (passenger_id) REFERENCES passenger(passenger_id)
);
CREATE INDEX idx_booking_passenger_id ON booking(passenger_id);
CREATE INDEX idx_booking_route ON booking(route_origin, route_destination);
CREATE INDEX idx_booking_pnr ON booking(pnr);
```

### DB-003 RefundRequest
| Attribute | Definition |
|---|---|
| Table ID | DB-003 |
| Table Name | refund_request |
| ORM Class | RefundRequest |
| Purpose | Store the core refund workflow record and current lifecycle state |
| Primary Key | refund_request_id |
| Foreign Keys | passenger_id references passenger.passenger_id, booking_id references booking.booking_id |
| Unique Constraints | uq_refund_request_number |
| Check Constraints | ck_refund_request_status, ck_refund_request_priority |
| Default Values | current_status default Draft, priority_level default Medium |
| Indexes | idx_refund_request_status, idx_refund_request_booking_id, idx_refund_request_passenger_id, idx_refund_request_created_at |
| Expected Record Volume | Low to medium hackathon scale, high in future production |
| Related REQ IDs | REQ-001, REQ-003, REQ-017, REQ-018, REQ-019 |
| Related BR IDs | BR-004, BR-010 |
| Related US IDs | US-001, US-006, US-007 |
| Related SCR IDs | SCR-001, SCR-002, SCR-006, SCR-007, SCR-008 |
| Related API IDs | API-001, API-002, API-008, API-009, API-010 |
| Related MOD IDs | MOD-001, MOD-007, MOD-008, MOD-009 |
| Related AGT IDs | AGT-008, AGT-011 |
| Future TC IDs | TC-DB-005, TC-DB-006, TC-DB-007 |
| SQLAlchemy Mapping Guidance | Map as `RefundRequest`; this is the aggregate root for most child entities; repository ownership in `MOD-001`; lifecycle validation ownership in `MOD-008` |
| Columns | `refund_request_id INTEGER PK`, `passenger_id INTEGER NOT NULL`, `booking_id INTEGER NOT NULL`, `request_number TEXT NOT NULL`, `current_status TEXT NOT NULL DEFAULT 'Draft'`, `priority_level TEXT NOT NULL DEFAULT 'Medium'`, `readiness_state TEXT`, `refund_reason TEXT NOT NULL`, `submission_channel TEXT NOT NULL DEFAULT 'AgentAssisted'`, `assigned_team_current TEXT`, `created_at TEXT NOT NULL`, `submitted_at TEXT`, `updated_at TEXT NOT NULL`, `closed_at TEXT` |

```sql
CREATE TABLE refund_request (
    refund_request_id INTEGER PRIMARY KEY AUTOINCREMENT,
    passenger_id INTEGER NOT NULL,
    booking_id INTEGER NOT NULL,
    request_number TEXT NOT NULL,
    current_status TEXT NOT NULL DEFAULT 'Draft',
    priority_level TEXT NOT NULL DEFAULT 'Medium',
    readiness_state TEXT,
    refund_reason TEXT NOT NULL,
    submission_channel TEXT NOT NULL DEFAULT 'AgentAssisted',
    assigned_team_current TEXT,
    created_at TEXT NOT NULL,
    submitted_at TEXT,
    updated_at TEXT NOT NULL,
    closed_at TEXT,
    CONSTRAINT uq_refund_request_number UNIQUE (request_number),
    CONSTRAINT ck_refund_request_status CHECK (current_status IN ('Draft','Submitted','Validation Pending','Waiting for Passenger','Ready for Review','Assigned','Under Review','Approved','Rejected','Refund Processed','Closed')),
    CONSTRAINT ck_refund_request_priority CHECK (priority_level IN ('Low','Medium','High','Critical')),
    FOREIGN KEY (passenger_id) REFERENCES passenger(passenger_id),
    FOREIGN KEY (booking_id) REFERENCES booking(booking_id)
);
CREATE INDEX idx_refund_request_status ON refund_request(current_status);
CREATE INDEX idx_refund_request_booking_id ON refund_request(booking_id);
CREATE INDEX idx_refund_request_passenger_id ON refund_request(passenger_id);
CREATE INDEX idx_refund_request_created_at ON refund_request(created_at);
```

### DB-004 ValidationResult
| Attribute | Definition |
|---|---|
| Table ID | DB-004 |
| Table Name | validation_result |
| ORM Class | ValidationResult |
| Purpose | Store validation outcomes for mandatory, regex, business, and AI-assisted validations |
| Primary Key | validation_result_id |
| Foreign Keys | refund_request_id references refund_request.refund_request_id |
| Unique Constraints | None |
| Check Constraints | ck_validation_type, ck_validation_status, ck_validation_severity |
| Default Values | validation_status default Pending |
| Indexes | idx_validation_result_request_id, idx_validation_result_type, idx_validation_result_status |
| Expected Record Volume | Medium, multiple records per request |
| Related REQ IDs | REQ-004, REQ-005, REQ-006, REQ-007, REQ-008, REQ-009 |
| Related BR IDs | BR-001, BR-002, BR-005, BR-006 |
| Related US IDs | US-002 |
| Related SCR IDs | SCR-003, SCR-009 |
| Related API IDs | API-003 |
| Related MOD IDs | MOD-002 |
| Related AGT IDs | AGT-004 |
| Future TC IDs | TC-DB-008, TC-DB-009 |
| SQLAlchemy Mapping Guidance | Map as `ValidationResult` child of `RefundRequest`; repository ownership in `MOD-002`; validation rule ownership in `MOD-002` |
| Columns | `validation_result_id INTEGER PK`, `refund_request_id INTEGER NOT NULL`, `validation_type TEXT NOT NULL`, `field_name TEXT`, `validation_status TEXT NOT NULL DEFAULT 'Pending'`, `severity TEXT NOT NULL`, `message_text TEXT NOT NULL`, `rule_reference TEXT`, `created_at TEXT NOT NULL` |

```sql
CREATE TABLE validation_result (
    validation_result_id INTEGER PRIMARY KEY AUTOINCREMENT,
    refund_request_id INTEGER NOT NULL,
    validation_type TEXT NOT NULL,
    field_name TEXT,
    validation_status TEXT NOT NULL DEFAULT 'Pending',
    severity TEXT NOT NULL,
    message_text TEXT NOT NULL,
    rule_reference TEXT,
    created_at TEXT NOT NULL,
    CONSTRAINT ck_validation_type CHECK (validation_type IN ('Mandatory','Regex','Business','AI')),
    CONSTRAINT ck_validation_status CHECK (validation_status IN ('Pending','Passed','Failed','Warning')),
    CONSTRAINT ck_validation_severity CHECK (severity IN ('Info','Low','Medium','High')),
    FOREIGN KEY (refund_request_id) REFERENCES refund_request(refund_request_id)
);
CREATE INDEX idx_validation_result_request_id ON validation_result(refund_request_id);
CREATE INDEX idx_validation_result_type ON validation_result(validation_type);
CREATE INDEX idx_validation_result_status ON validation_result(validation_status);
```

### DB-005 MissingInformation
| Attribute | Definition |
|---|---|
| Table ID | DB-005 |
| Table Name | missing_information |
| ORM Class | MissingInformation |
| Purpose | Store missing booking details and required documents |
| Primary Key | missing_information_id |
| Foreign Keys | refund_request_id references refund_request.refund_request_id |
| Unique Constraints | None |
| Check Constraints | ck_missing_information_type, ck_missing_information_resolution |
| Default Values | is_resolved default 0 |
| Indexes | idx_missing_information_request_id, idx_missing_information_resolution |
| Expected Record Volume | Medium |
| Related REQ IDs | REQ-007, REQ-008, REQ-015 |
| Related BR IDs | BR-005, BR-009 |
| Related US IDs | US-002, US-005 |
| Related SCR IDs | SCR-003, SCR-005 |
| Related API IDs | API-003, API-007 |
| Related MOD IDs | MOD-002, MOD-006 |
| Related AGT IDs | AGT-004, AGT-009 |
| Future TC IDs | TC-DB-010 |
| SQLAlchemy Mapping Guidance | Map as `MissingInformation`; repository ownership in `MOD-002`; reminder consumption in `MOD-006` |
| Columns | `missing_information_id INTEGER PK`, `refund_request_id INTEGER NOT NULL`, `item_type TEXT NOT NULL`, `item_name TEXT NOT NULL`, `item_description TEXT`, `is_resolved INTEGER NOT NULL DEFAULT 0`, `resolved_at TEXT`, `created_at TEXT NOT NULL` |

```sql
CREATE TABLE missing_information (
    missing_information_id INTEGER PRIMARY KEY AUTOINCREMENT,
    refund_request_id INTEGER NOT NULL,
    item_type TEXT NOT NULL,
    item_name TEXT NOT NULL,
    item_description TEXT,
    is_resolved INTEGER NOT NULL DEFAULT 0,
    resolved_at TEXT,
    created_at TEXT NOT NULL,
    CONSTRAINT ck_missing_information_type CHECK (item_type IN ('BookingDetail','SupportingDocument')),
    CONSTRAINT ck_missing_information_resolution CHECK (is_resolved IN (0,1)),
    FOREIGN KEY (refund_request_id) REFERENCES refund_request(refund_request_id)
);
CREATE INDEX idx_missing_information_request_id ON missing_information(refund_request_id);
CREATE INDEX idx_missing_information_resolution ON missing_information(is_resolved);
```

### DB-006 PolicyReference
| Attribute | Definition |
|---|---|
| Table ID | DB-006 |
| Table Name | policy_reference |
| ORM Class | PolicyReference |
| Purpose | Store policy source metadata retrieved for a request |
| Primary Key | policy_reference_id |
| Foreign Keys | refund_request_id references refund_request.refund_request_id |
| Unique Constraints | uq_policy_reference_code_per_request |
| Check Constraints | None |
| Default Values | retrieved_at current application timestamp |
| Indexes | idx_policy_reference_request_id, idx_policy_reference_code |
| Expected Record Volume | Low to medium |
| Related REQ IDs | REQ-010, REQ-011 |
| Related BR IDs | BR-007 |
| Related US IDs | US-003 |
| Related SCR IDs | SCR-004, SCR-009 |
| Related API IDs | API-004 |
| Related MOD IDs | MOD-003 |
| Related AGT IDs | AGT-005 |
| Future TC IDs | TC-DB-011 |
| SQLAlchemy Mapping Guidance | Map as `PolicyReference`; repository ownership in `MOD-003`; evidence expansion in `DB-007` |
| Columns | `policy_reference_id INTEGER PK`, `refund_request_id INTEGER NOT NULL`, `policy_code TEXT NOT NULL`, `policy_source TEXT NOT NULL`, `policy_version TEXT`, `airline_code TEXT`, `retrieved_at TEXT NOT NULL` |

```sql
CREATE TABLE policy_reference (
    policy_reference_id INTEGER PRIMARY KEY AUTOINCREMENT,
    refund_request_id INTEGER NOT NULL,
    policy_code TEXT NOT NULL,
    policy_source TEXT NOT NULL,
    policy_version TEXT,
    airline_code TEXT,
    retrieved_at TEXT NOT NULL,
    CONSTRAINT uq_policy_reference_code_per_request UNIQUE (refund_request_id, policy_code),
    FOREIGN KEY (refund_request_id) REFERENCES refund_request(refund_request_id)
);
CREATE INDEX idx_policy_reference_request_id ON policy_reference(refund_request_id);
CREATE INDEX idx_policy_reference_code ON policy_reference(policy_code);
```

### DB-007 PolicyEvidence
| Attribute | Definition |
|---|---|
| Table ID | DB-007 |
| Table Name | policy_evidence |
| ORM Class | PolicyEvidence |
| Purpose | Store policy excerpts, rationale snippets, and evidence fragments used in AI evaluation |
| Primary Key | policy_evidence_id |
| Foreign Keys | refund_request_id references refund_request.refund_request_id, policy_reference_id references policy_reference.policy_reference_id |
| Unique Constraints | None |
| Check Constraints | ck_policy_evidence_type |
| Default Values | None |
| Indexes | idx_policy_evidence_request_id, idx_policy_evidence_policy_reference_id |
| Expected Record Volume | Medium |
| Related REQ IDs | REQ-010, REQ-011, REQ-014 |
| Related BR IDs | BR-007, BR-008 |
| Related US IDs | US-003, US-004 |
| Related SCR IDs | SCR-004, SCR-005, SCR-009 |
| Related API IDs | API-004, API-006 |
| Related MOD IDs | MOD-003, MOD-005 |
| Related AGT IDs | AGT-005, AGT-007 |
| Future TC IDs | TC-DB-012 |
| SQLAlchemy Mapping Guidance | Map as `PolicyEvidence`; owned by policy repository and AI summary flows |
| Columns | `policy_evidence_id INTEGER PK`, `refund_request_id INTEGER NOT NULL`, `policy_reference_id INTEGER NOT NULL`, `evidence_type TEXT NOT NULL`, `evidence_excerpt TEXT NOT NULL`, `evidence_location TEXT`, `created_at TEXT NOT NULL` |

```sql
CREATE TABLE policy_evidence (
    policy_evidence_id INTEGER PRIMARY KEY AUTOINCREMENT,
    refund_request_id INTEGER NOT NULL,
    policy_reference_id INTEGER NOT NULL,
    evidence_type TEXT NOT NULL,
    evidence_excerpt TEXT NOT NULL,
    evidence_location TEXT,
    created_at TEXT NOT NULL,
    CONSTRAINT ck_policy_evidence_type CHECK (evidence_type IN ('Excerpt','Rule','Clause','SummarySupport')),
    FOREIGN KEY (refund_request_id) REFERENCES refund_request(refund_request_id),
    FOREIGN KEY (policy_reference_id) REFERENCES policy_reference(policy_reference_id)
);
CREATE INDEX idx_policy_evidence_request_id ON policy_evidence(refund_request_id);
CREATE INDEX idx_policy_evidence_policy_reference_id ON policy_evidence(policy_reference_id);
```

### DB-008 EligibilityAssessment
| Attribute | Definition |
|---|---|
| Table ID | DB-008 |
| Table Name | eligibility_assessment |
| ORM Class | EligibilityAssessment |
| Purpose | Store advisory readiness and eligibility outcomes |
| Primary Key | eligibility_assessment_id |
| Foreign Keys | refund_request_id references refund_request.refund_request_id |
| Unique Constraints | None |
| Check Constraints | ck_eligibility_readiness_status, ck_eligibility_outcome |
| Default Values | created_at application timestamp |
| Indexes | idx_eligibility_assessment_request_id, idx_eligibility_assessment_outcome |
| Expected Record Volume | Low to medium |
| Related REQ IDs | REQ-012, REQ-013 |
| Related BR IDs | BR-003, BR-006, BR-007 |
| Related US IDs | US-003 |
| Related SCR IDs | SCR-004, SCR-009 |
| Related API IDs | API-005 |
| Related MOD IDs | MOD-004 |
| Related AGT IDs | AGT-006 |
| Future TC IDs | TC-DB-013 |
| SQLAlchemy Mapping Guidance | Map as `EligibilityAssessment`; repository ownership in `MOD-004`; review validation in `MOD-009` |
| Columns | `eligibility_assessment_id INTEGER PK`, `refund