# Database Architecture

## Overview

AeroAssist uses **SQLite** via **SQLAlchemy 2.x ORM** with a single-bind engine. The schema contains **17 tables** across 5 domains: passengers, bookings, refunds, policies, and AI artifacts. The database is file-based (`aeroassist.db`) with automatic schema migration via `_reset_sqlite_database_if_schema_stale()`.

---

## Entity Relationship Diagram

```mermaid
erDiagram
  Passenger ||--o{ Booking : "has"
  Passenger ||--o{ RefundRequest : "submits"
  Booking ||--o{ RefundRequest : "has"

  RefundRequest ||--o{ ValidationResult : "has"
  RefundRequest ||--o{ MissingInformation : "has"
  RefundRequest ||--o{ PolicyReference : "has"
  RefundRequest ||--o{ EligibilityAssessment : "has"
  RefundRequest ||--o{ AISummary : "has"
  RefundRequest ||--o{ Reminder : "has"
  RefundRequest ||--o{ Assignment : "has"
  RefundRequest ||--o{ StatusHistory : "has"
  RefundRequest ||--o{ AuditLog : "has"
  RefundRequest ||--o{ PromptHistory : "has"
  RefundRequest ||--o{ AIAgentExecution : "has"
  RefundRequest ||--o{ Document : "has"

  PromptHistory ||--o{ AIAgentExecution : "has"

  PolicyDocument ||--o{ PolicyChunk : "contains"

  Passenger {
    int id PK
    string passenger_code UK "PAX-XXXX-0000"
    string full_name
    string email NULL "indexed"
    string phone NULL
    string data_classification "default: confidential"
    datetime created_at "TimestampMixin"
    datetime updated_at "TimestampMixin"
    string created_by NULL "AuditMixin"
    string updated_by NULL "AuditMixin"
    string actor_role NULL "AuditMixin"
    bool is_deleted "SoftDeleteMixin"
    datetime deleted_at NULL "SoftDeleteMixin"
    string deleted_by NULL "SoftDeleteMixin"
  }

  Booking {
    int id PK
    int passenger_id FK "CASCADE"
    string pnr UK "6 chars"
    string ticket_number UK "10-14 digits"
    string route_origin
    string route_destination "CK: <> origin"
    string cancellation_reason
    decimal original_ticket_fare
    decimal base_fare
    decimal airport_taxes
    decimal fuel_surcharge
    decimal convenience_fee
    decimal seat_selection_fee
    decimal meal_charges
    decimal baggage_charges
    decimal insurance_fee
    decimal processing_fee
    datetime booking_date
    datetime departure_date
    datetime cancellation_date
    string currency "default: INR"
    string booking_channel
    string fare_class
    string fare_type
    string airline NULL
    string ticket_status NULL
    string refund_status NULL "deprecated"
    string payment_method NULL "deprecated"
    datetime created_at "TimestampMixin"
    datetime updated_at "TimestampMixin"
    string created_by NULL "AuditMixin"
    string updated_by NULL "AuditMixin"
    string actor_role NULL "AuditMixin"
    bool is_deleted "SoftDeleteMixin"
    datetime deleted_at NULL "SoftDeleteMixin"
    string deleted_by NULL "SoftDeleteMixin"
  }

  RefundRequest {
    int id PK
    string request_id UK "REQ-PNR-XXXX-0001"
    int passenger_id FK "RESTRICT"
    int booking_id FK "RESTRICT"
    enum status "RefundStatus"
    enum readiness_state "EligibilityStatus"
    string payment_method_status NULL
    string payment_method_value NULL
    string comments NULL
    string refund_reason
    decimal original_fare NULL
    decimal base_fare NULL
    decimal taxes NULL
    decimal penalty_amount NULL
    decimal processing_fee NULL
    decimal refundable_amount NULL
    decimal non_refundable_amount NULL
    decimal final_refund NULL
    string policy_applied NULL
    string ai_summary NULL
    int confidence_score NULL
    string policy_used NULL
    int days_before_departure NULL
    datetime calculation_timestamp NULL
    string currency NULL
    datetime created_at "TimestampMixin"
    datetime updated_at "TimestampMixin"
    string created_by NULL "AuditMixin"
    string updated_by NULL "AuditMixin"
    string actor_role NULL "AuditMixin"
    bool is_deleted "SoftDeleteMixin"
    datetime deleted_at NULL "SoftDeleteMixin"
    string deleted_by NULL "SoftDeleteMixin"
  }

  ValidationResult {
    int id PK
    int refund_request_id FK "CASCADE"
    string validation_status
    int blocker_count
    int warning_count
    datetime validated_at
    datetime created_at "TimestampMixin"
    datetime updated_at "TimestampMixin"
    string created_by NULL "AuditMixin"
    string updated_by NULL "AuditMixin"
    string actor_role NULL "AuditMixin"
  }

  MissingInformation {
    int id PK
    int refund_request_id FK "CASCADE"
    string item_type
    string item_name
    string severity
    bool resolved
    datetime detected_at
    datetime created_at "TimestampMixin"
    datetime updated_at "TimestampMixin"
    string created_by NULL "AuditMixin"
    string updated_by NULL "AuditMixin"
    string actor_role NULL "AuditMixin"
  }

  PolicyReference {
    int id PK
    int refund_request_id FK "CASCADE"
    string policy_code
    string policy_title
    string source_uri
    datetime retrieved_at
    datetime created_at "TimestampMixin"
    datetime updated_at "TimestampMixin"
    string created_by NULL "AuditMixin"
    string updated_by NULL "AuditMixin"
    string actor_role NULL "AuditMixin"
  }

  EligibilityAssessment {
    int id PK
    int refund_request_id FK "CASCADE"
    enum assessment_outcome "EligibilityStatus"
    string rationale_summary
    bool advisory_only "default: true"
    enum confidence_level "AIConfidence"
    datetime assessed_at
    datetime created_at "TimestampMixin"
    datetime updated_at "TimestampMixin"
    string created_by NULL "AuditMixin"
    string updated_by NULL "AuditMixin"
    string actor_role NULL "AuditMixin"
  }

  AISummary {
    int id PK
    int refund_request_id FK "CASCADE"
    string summary_text
    datetime generated_at
    datetime created_at "TimestampMixin"
    datetime updated_at "TimestampMixin"
    string created_by NULL "AuditMixin"
    string updated_by NULL "AuditMixin"
    string actor_role NULL "AuditMixin"
  }

  Reminder {
    int id PK
    int refund_request_id FK "CASCADE"
    string reminder_text
    enum reminder_status "ReminderStatus"
    enum created_for_role "UserRole"
    datetime created_at "TimestampMixin"
    datetime updated_at "TimestampMixin"
    string created_by NULL "AuditMixin"
    string updated_by NULL "AuditMixin"
    string actor_role NULL "AuditMixin"
  }

  Assignment {
    int id PK
    int refund_request_id FK "CASCADE"
    string target_team
    string assigned_to NULL
    enum assignment_state "AssignmentStatus"
    datetime assigned_at
    datetime created_at "TimestampMixin"
    datetime updated_at "TimestampMixin"
    string created_by NULL "AuditMixin"
    string updated_by NULL "AuditMixin"
    string actor_role NULL "AuditMixin"
  }

  StatusHistory {
    int id PK
    int refund_request_id FK "CASCADE"
    enum from_status NULL "RefundStatus"
    enum to_status "RefundStatus"
    datetime changed_at
    string change_reason NULL
    datetime created_at "TimestampMixin"
    datetime updated_at "TimestampMixin"
    string created_by NULL "AuditMixin"
    string updated_by NULL "AuditMixin"
    string actor_role NULL "AuditMixin"
  }

  AuditLog {
    int id PK
    int refund_request_id FK NULL "SET NULL"
    string event_type
    string event_payload
    string event_actor NULL
    datetime created_at "TimestampMixin"
    datetime updated_at "TimestampMixin"
    string created_by NULL "AuditMixin"
    string updated_by NULL "AuditMixin"
    string actor_role NULL "AuditMixin"
  }

  PromptHistory {
    int id PK
    int refund_request_id FK NULL "SET NULL"
    string agent_id
    string prompt_id
    string prompt_text
    datetime created_at "TimestampMixin"
    datetime updated_at "TimestampMixin"
    string created_by NULL "AuditMixin"
    string updated_by NULL "AuditMixin"
    string actor_role NULL "AuditMixin"
  }

  AIAgentExecution {
    int id PK
    int refund_request_id FK NULL "SET NULL"
    int prompt_history_id FK NULL "SET NULL"
    string agent_id
    string execution_reference UK
    string execution_status
    datetime execution_started_at
    datetime execution_completed_at NULL
    datetime created_at "TimestampMixin"
    datetime updated_at "TimestampMixin"
    string created_by NULL "AuditMixin"
    string updated_by NULL "AuditMixin"
    string actor_role NULL "AuditMixin"
  }

  Document {
    int id PK
    int refund_request_id FK "CASCADE"
    enum document_type "DocumentType"
    string original_filename
    string stored_filename
    string storage_path
    string mime_type
    int file_size
    string sha256_hash
    enum upload_status "UploadStatus"
    enum validation_status "ValidationStatus"
    datetime uploaded_at
    string uploaded_by
    string notes NULL
    datetime created_at "TimestampMixin"
    datetime updated_at "TimestampMixin"
    string created_by NULL "AuditMixin"
    string updated_by NULL "AuditMixin"
    string actor_role NULL "AuditMixin"
  }

  PolicyDocument {
    int id PK
    string policy_code UK "(code, version)"
    string title
    enum category "PolicyCategory"
    string version UK "(code, version)"
    string description NULL
    datetime effective_date
    datetime uploaded_at
    string uploaded_by
    string original_filename
    string stored_filename
    string storage_path
    string mime_type
    int file_size
    string sha256_hash
    enum status "PolicyStatus"
    string notes NULL
    string knowledge_base_status NULL
    int chunk_count NULL
    string embedding_status NULL
    datetime last_indexed_at NULL
    datetime last_embedded_at NULL
    datetime created_at "TimestampMixin"
    datetime updated_at "TimestampMixin"
    string created_by NULL "AuditMixin"
    string updated_by NULL "AuditMixin"
    string actor_role NULL "AuditMixin"
  }

  PolicyChunk {
    int id PK
    int policy_document_id FK "CASCADE"
    int chunk_index UK "(doc_id, index)"
    int page_number NULL
    string section_title NULL
    string chunk_text
    int character_count
    int token_estimate
    string chunk_hash "indexed"
    datetime created_at "TimestampMixin"
    datetime updated_at "TimestampMixin"
  }
```

---

## Table Summary

| # | Table | Domain | Key FK | Unique Constraint | Parent |
|---|---|---|---|---|---|
| 1 | `passengers` | Core | — | `passenger_code` | — |
| 2 | `bookings` | Core | `passenger_id` → passengers (CASCADE) | `pnr`, `ticket_number` | Passenger |
| 3 | `refund_requests` | Core | `passenger_id` → passengers (RESTRICT), `booking_id` → bookings (RESTRICT) | `request_id` | Passenger, Booking |
| 4 | `validation_results` | Validation | `refund_request_id` → refund_requests (CASCADE) | — | RefundRequest |
| 5 | `missing_information` | Validation | `refund_request_id` → refund_requests (CASCADE) | — | RefundRequest |
| 6 | `policy_references` | Policy | `refund_request_id` → refund_requests (CASCADE) | — | RefundRequest |
| 7 | `eligibility_assessments` | AI | `refund_request_id` → refund_requests (CASCADE) | — | RefundRequest |
| 8 | `ai_summaries` | AI | `refund_request_id` → refund_requests (CASCADE) | — | RefundRequest |
| 9 | `reminders` | Workflow | `refund_request_id` → refund_requests (CASCADE) | — | RefundRequest |
| 10 | `assignments` | Workflow | `refund_request_id` → refund_requests (CASCADE) | — | RefundRequest |
| 11 | `status_history` | Audit | `refund_request_id` → refund_requests (CASCADE) | — | RefundRequest |
| 12 | `audit_logs` | Audit | `refund_request_id` → refund_requests (SET NULL) | — | RefundRequest |
| 13 | `prompt_history` | AI | `refund_request_id` → refund_requests (SET NULL) | — | RefundRequest |
| 14 | `ai_agent_executions` | AI | `refund_request_id` → refund_requests (SET NULL), `prompt_history_id` → prompt_history (SET NULL) | `execution_reference` | RefundRequest, PromptHistory |
| 15 | `documents` | Storage | `refund_request_id` → refund_requests (CASCADE) | — | RefundRequest |
| 16 | `policy_documents` | Policy | — | `(policy_code, version)` | — |
| 17 | `policy_chunks` | Knowledge | `policy_document_id` → policy_documents (CASCADE) | `(policy_document_id, chunk_index)` | PolicyDocument |

---

## Mixins

### TimestampMixin

```mermaid
flowchart LR
  TM["TimestampMixin"]
  TM --> CREATED["created_at: DateTime<br/>server_default=func.now()<br/>timezone=True"]
  TM --> UPDATED["updated_at: DateTime<br/>server_default=func.now()<br/>onupdate=func.now()<br/>timezone=True"]
```

Used by: **all 17 tables**

### AuditMixin

```mermaid
flowchart LR
  AM["AuditMixin"]
  AM --> CB["created_by: String(120) NULL"]
  AM --> UB["updated_by: String(120) NULL"]
  AM --> AR["actor_role: String(50) NULL"]
```

Used by: **all tables except PolicyChunk** (16 tables)

### SoftDeleteMixin

```mermaid
flowchart LR
  SD["SoftDeleteMixin"]
  SD --> IS_DEL["is_deleted: Boolean<br/>default=False"]
  SD --> DEL_AT["deleted_at: DateTime NULL"]
  SD --> DEL_BY["deleted_by: String(120) NULL"]
```

Used by: **Passenger, Booking, RefundRequest** (3 core tables)
Not used by: ValidationResult, MissingInformation, PolicyReference, EligibilityAssessment, AISummary, Reminder, Assignment, StatusHistory, AuditLog, PromptHistory, AIAgentExecution, Document, PolicyDocument, PolicyChunk

---

## Enum Types

| Enum | Values | Used By |
|---|---|---|
| `RefundStatus` | Draft, Submitted, Validation Pending, Waiting for Passenger, Ready for Review, Assigned, Under Review, Approved, Rejected, Refund Processed, Closed | RefundRequest, StatusHistory |
| `EligibilityStatus` | not_started, incomplete, ready, advisory_eligible, advisory_ineligible, manual_review_required | RefundRequest, EligibilityAssessment |
| `AssignmentStatus` | pending, assigned, reassigned, completed | Assignment |
| `ReminderStatus` | draft, approved, sent, failed | Reminder |
| `UserRole` | passenger, customer_service_agent, refund_reviewer, refund_team_lead, administrator | Reminder |
| `AIConfidence` | low, medium, high | EligibilityAssessment |
| `DocumentType` | ticket, payment_proof, passport, medical_certificate, other | Document |
| `UploadStatus` | pending, uploaded, failed | Document |
| `ValidationStatus` | pending, passed, failed, not_applicable | Document |
| `PolicyCategory` | refund, cancellation, baggage, travel, general, other | PolicyDocument |
| `PolicyStatus` | active, inactive, archived | PolicyDocument |

---

## Key Relationships (RefundRequest Hub)

`RefundRequest` is the central hub table, connected to 12 child tables:

```mermaid
graph TB
  PASS["Passenger"] -- "1:N" --> REFUND["RefundRequest"]
  BOOK["Booking"] -- "1:N" --> REFUND

  REFUND -- "1:N" --> VR["ValidationResult"]
  REFUND -- "1:N" --> MI["MissingInformation"]
  REFUND -- "1:N" --> PR["PolicyReference"]
  REFUND -- "1:N" --> EA["EligibilityAssessment"]
  REFUND -- "1:N" --> AIS["AISummary"]
  REFUND -- "1:N" --> REM["Reminder"]
  REFUND -- "1:N" --> ASG["Assignment"]
  REFUND -- "1:N" --> SH["StatusHistory"]
  REFUND -- "1:N" --> AL["AuditLog"]
  REFUND -- "1:N" --> PH["PromptHistory"]
  REFUND -- "1:N" --> AIE["AIAgentExecution"]
  REFUND -- "1:N" --> DOC["Document"]

  PH -- "1:N" --> AIE
```

---

## Schema Migration Strategy

SQLite's schema is managed via **automatic reset** rather than formal migrations:

```python
def initialize_database():
    _reset_sqlite_database_if_schema_stale()  # → detects missing columns
    Base.metadata.create_all(bind=engine)     # → create tables
    seed_database(session)                    # → seed test data
```

The `_reset_sqlite_database_if_schema_stale()` function:
1. Compares expected column sets against actual columns via SQLAlchemy `inspect()`
2. If columns are missing (schema drift), the old database file is **deleted**
3. A fresh database is created with `Base.metadata.create_all()`
4. Seed data is re-inserted

This is suitable for development/demo but **not production** — a proper migration tool (Alembic) would be needed for production deployments.

---

## Database Connection Configuration

```python
engine = create_engine(
    settings.database_url,                # "sqlite:///./aeroassist.db"
    connect_args={"check_same_thread": False},  # Required for multithreaded access
    future=True,                          # 2.x style API
    pool_pre_ping=True,                   # Connection health check
)
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
    class_=Session,
)
```
