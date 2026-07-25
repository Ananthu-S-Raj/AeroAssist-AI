# Application and Technical Architecture

## Document Metadata
- Document ID: ARD-001
- Version: 1.0.0
- AI Agent: Enterprise Architecture Agent AGT-002
- Prompt ID: PRM-003
- Generated Date: 2026-07-24
- Dependencies: [`00_PROJECT_CHARTER.md`](docs/sdlc/phase-00-project-initiation/00_PROJECT_CHARTER.md), [`01_FUNCTIONAL_REQUIREMENTS_DOCUMENT.md`](docs/sdlc/phase-01-requirement-engineering/01_FUNCTIONAL_REQUIREMENTS_DOCUMENT.md)
- Referenced Documents: [`00_PROJECT_CHARTER.md`](docs/sdlc/phase-00-project-initiation/00_PROJECT_CHARTER.md), [`01_FUNCTIONAL_REQUIREMENTS_DOCUMENT.md`](docs/sdlc/phase-01-requirement-engineering/01_FUNCTIONAL_REQUIREMENTS_DOCUMENT.md), [`README.md`](docs/sdlc/phase-03-architecture-design/README.md)
- Review Status: Draft

## 1 Executive Summary
This document defines the application and technical architecture for AeroAssist AI, based exclusively on the approved Project Charter and Functional Requirements Document. The architecture translates the functional scope represented by `REQ-001` through `REQ-020` into an implementation-ready target structure for architects, developers, QA engineers, and hackathon evaluators.

The solution architecture adopts Clean Architecture and layered separation to support maintainability, testability, traceability, and responsible AI controls. The design emphasizes implementation readiness by clearly mapping user-facing screens, backend modules, AI agents, future APIs, future data entities, and quality concerns into a coherent solution baseline. The architecture supports the charter objectives for intake, validation, policy retrieval, eligibility support, summary generation, reminder drafting, assignment, lifecycle tracking, auditability, and traceability while preserving human decision accountability for `REQ-013`.

## 2 Architecture Goals
| Goal ID | Architecture Goal | Supporting Requirements |
|---|---|---|
| AG-01 | Provide a modular solution structure that supports all core refund workflow functions | REQ-001 to REQ-018 |
| AG-02 | Ensure clean separation between UI, application orchestration, business rules, integrations, and AI services | REQ-004, REQ-010, REQ-012, REQ-016, REQ-020 |
| AG-03 | Make the solution implementation-ready for developers through explicit module and API boundaries | REQ-001, REQ-003, REQ-017, REQ-020 |
| AG-04 | Make the solution testable for QA through traceable flows, deterministic service boundaries, and audit support | REQ-009, REQ-019, REQ-020 |
| AG-05 | Support responsible AI usage with explainability, traceability, and human override controls | REQ-011, REQ-013, REQ-014, REQ-015, REQ-019 |
| AG-06 | Provide a deployable architecture that works locally, in hackathon settings, and in production-oriented evolution | REQ-018, REQ-019, REQ-020 |

## 3 Architecture Principles
| Principle ID | Principle | Requirement References |
|---|---|---|
| AP-01 | Business-driven architecture with direct requirement traceability | REQ-020 |
| AP-02 | Clean dependency direction from outer layers toward inner domain abstractions | REQ-004, REQ-012, REQ-020 |
| AP-03 | AI as bounded decision support, not autonomous approval | REQ-013, REQ-014, REQ-015 |
| AP-04 | Policy-aware processing with traceable knowledge references | REQ-010, REQ-011 |
| AP-05 | Human-in-the-loop review for eligibility and workflow progression | REQ-012, REQ-013 |
| AP-06 | Secure-by-design and auditable interactions across all major flows | REQ-019 |
| AP-07 | Testability and observability designed as first-class architectural concerns | REQ-009, REQ-018, REQ-019 |
| AP-08 | Implementation-ready modularity that aligns frontend, backend, AI, and data responsibilities | REQ-001 to REQ-020 |

## 4 Architectural Drivers
| Driver Type | Driver | Related Requirements |
|---|---|---|
| Business Driver | Reduce manual refund preparation effort | REQ-001, REQ-004, REQ-014, REQ-015 |
| Business Driver | Improve consistency of eligibility preparation | REQ-010, REQ-011, REQ-012 |
| Business Driver | Improve routing and lifecycle transparency | REQ-016, REQ-017, REQ-018 |
| Functional Driver | Support full request flow from intake to tracking | REQ-001 to REQ-018 |
| Quality Driver | Preserve auditability and traceability across workflows | REQ-019, REQ-020 |
| Governance Driver | Keep AI explainable and non-autonomous | REQ-013, REQ-019 |
| Delivery Driver | Enable rapid hackathon implementation with controlled scope | REQ-001, REQ-018, REQ-020 |
| Testing Driver | Define explicit interfaces for unit, integration, system, and UAT validation | REQ-009, REQ-019, REQ-020 |

## 5 Quality Attributes
| Quality Attribute | Architectural Response | Related Requirements |
|---|---|---|
| Maintainability | Clean Architecture with modular services and repositories | REQ-020 |
| Testability | Separated orchestration, domain logic, ports, and adapters | REQ-009, REQ-019, REQ-020 |
| Auditability | Dedicated audit logging, AI trace context, and lifecycle history | REQ-011, REQ-019 |
| Explainability | Policy references and AI rationale are stored and exposed to review flows | REQ-010, REQ-011, REQ-013, REQ-014 |
| Reliability | Request state management and rule-based transitions prevent inconsistent progression | REQ-003, REQ-017 |
| Performance | Lightweight local stack with bounded agent responsibilities | REQ-004, REQ-018 |
| Security | Least-privilege design, secret isolation, and protected audit data | REQ-019 |
| Scalability | Modular components and replaceable integration adapters | REQ-010, REQ-018, REQ-020 |

## 6 Technology Stack Justification
| Layer | Technology Direction | Justification | Related Requirements |
|---|---|---|---|
| Frontend | HTML, CSS, JavaScript | Already aligned with repository scaffolding and suitable for hackathon-ready rapid interface assembly with low operational overhead. Supports quick implementation of `SCR-001` to `SCR-009`. | REQ-001, REQ-009, REQ-018 |
| Backend | Python service layer | Matches repository structure and is well-suited for orchestration-heavy workflows, validation logic, AI integration, and testability. Python accelerates development of service, repository, and agent adapters. | REQ-004, REQ-010, REQ-012, REQ-019 |
| API Style | RESTful HTTP APIs | Provides simple, testable, implementation-ready contracts between frontend and backend. Allows clear mapping from screens to endpoints and straightforward QA coverage. | REQ-001 to REQ-018 |
| Database | SQLite | Appropriate for local and hackathon deployment because it is lightweight, low-friction, file-based, and sufficient for request lifecycle, audit, and traceability persistence. | REQ-003, REQ-017, REQ-019 |
| AI Runtime | LLM integration behind backend AI orchestration | Centralizing AI access behind backend services enforces prompts, policy context injection, traceability, and human-in-the-loop controls. | REQ-010, REQ-012, REQ-013, REQ-014, REQ-015 |
| Knowledge Storage | Repository-hosted Markdown and structured assets | Supports controlled policy, prompt, and case-study assets under source control, enabling traceability and reviewability. | REQ-010, REQ-011, REQ-020 |
| Testing | Repository-based unit, integration, system, UAT structure | Already defined in repository and aligned for QA implementation planning with traceable coverage. | REQ-019, REQ-020 |
| Logging | Structured application logging | Supports auditability, debugging, test evidence, and AI review traceability. | REQ-019 |
| Configuration | Environment-driven configuration via controlled config files and environment variables | Supports safe separation of runtime concerns such as secrets, database path, and LLM endpoint configuration. | REQ-019, REQ-020 |

## 7 Logical Architecture
The logical architecture groups the system into interacting domains that correspond to the approved requirements and screens.

```mermaid
flowchart LR
    UI[Presentation Layer]
    APP[Application Services]
    DOM[Domain Model]
    AI[AI Orchestration]
    KB[Knowledge Services]
    INF[Infrastructure Adapters]
    DB[(SQLite Data Store)]
    EXT[External Services]

    UI --> APP
    APP --> DOM
    APP --> AI
    APP --> KB
    APP --> INF
    INF --> DB
    INF --> EXT
    AI --> KB
    AI --> INF
```

Logical domains:
- Request Intake Domain for `REQ-001`, `REQ-002`, and `REQ-003`
- Validation Domain for `REQ-004` to `REQ-009`
- Policy and Eligibility Domain for `REQ-010` to `REQ-013`
- Summary and Reminder Domain for `REQ-014` and `REQ-015`
- Assignment and Tracking Domain for `REQ-016` to `REQ-019`
- Traceability Domain for `REQ-020`

## 8 Physical Architecture
```mermaid
flowchart TD
    Browser[User Browser]
    Frontend[Static Frontend App]
    Backend[Python Backend Service]
    SQLite[(SQLite Database)]
    PolicyRepo[Policy Repository]
    PromptRepo[Prompt Repository]
    MockBooking[Mock Booking System]
    LLM[LLM Service]
    Logs[Application Logs]

    Browser --> Frontend
    Frontend --> Backend
    Backend --> SQLite
    Backend --> PolicyRepo
    Backend --> PromptRepo
    Backend --> MockBooking
    Backend --> LLM
    Backend --> Logs
```

The physical design is intentionally lightweight for hackathon execution while still preserving production-oriented component separation for later evolution.

## 9 Layered Architecture
| Layer | Responsibilities | Candidate Modules | Related Requirements |
|---|---|---|---|
| Presentation | Screens, form handling, user actions, display of validation and AI outputs | Dashboard UI, Request UI, Validation UI, Eligibility UI, Summary UI, Assignment UI, Tracking UI, Reports UI, AI Review UI | REQ-001, REQ-009, REQ-018 |
| Application | Orchestrate use cases, manage transactions, invoke domain services and agents | RequestService, ValidationService, PolicyService, EligibilityService, SummaryService, ReminderService, AssignmentService, TrackingService, TraceabilityService | REQ-001 to REQ-020 |
| Domain | Entities, value objects, business policies, lifecycle rules | RefundRequest, PassengerProfile, BookingReference, ValidationResult, PolicyReference, EligibilityAssessment, ReminderDraft, AssignmentDecision, LifecycleEvent | REQ-003, REQ-012, REQ-017 |
| Infrastructure | Persistence, external connectors, repositories, audit logging, LLM gateway | SQLite repositories, BookingAdapter, PolicyRepositoryAdapter, LLMAdapter, AuditLogger | REQ-010, REQ-011, REQ-019 |
| Database | Persistent storage for requests, policies, audit, and trace context | request, passenger, booking, validation_result, policy_reference, eligibility_assessment, reminder_draft, assignment_log, lifecycle_event, audit_event | REQ-003, REQ-017, REQ-019 |
| AI | Prompt composition, context assembly, output parsing, confidence capture, review metadata | ValidationAgent, PolicyRetrievalAgent, EligibilityAgent, SummaryAgent, AssignmentAgent, ReminderAgent, TestingAgent, TraceabilityAgent, ReviewAgent | REQ-010 to REQ-015, REQ-019, REQ-020 |

## 10 Clean Architecture
The architecture follows inward dependency direction to ensure frameworks and adapters do not control business policy. This directly supports maintainability and QA isolation for `REQ-020`.

```mermaid
flowchart TD
    P[Presentation]
    A[Application]
    D[Domain]
    I[Infrastructure]
    X[External Systems]

    P --> A
    A --> D
    I --> D
    I --> A
    X --> I
```

Dependency rule:
- Domain depends on no outer layer
- Application depends only on domain abstractions
- Infrastructure implements interfaces defined by application or domain
- Presentation interacts only with application services

## 11 Component Diagram
```mermaid
flowchart LR
    UI[Frontend UI]
    API[API Controllers]
    RS[Request Service]
    VS[Validation Service]
    PS[Policy Service]
    ES[Eligibility Service]
    SS[Summary Service]
    RMS[Reminder Service]
    AS[Assignment Service]
    TS[Tracking Service]
    TRS[Traceability Service]
    REPO[Repository Layer]
    AGENTS[AI Agent Orchestrator]
    EXT[External Adapters]

    UI --> API
    API --> RS
    API --> VS
    API --> PS
    API --> ES
    API --> SS
    API --> RMS
    API --> AS
    API --> TS
    API --> TRS
    RS --> REPO
    VS --> AGENTS
    PS --> AGENTS
    ES --> AGENTS
    SS --> AGENTS
    RMS --> AGENTS
    AS --> AGENTS
    TS --> REPO
    TRS --> REPO
    REPO --> EXT
    AGENTS --> EXT
```

## 12 Module Diagram
| Module ID | Module Name | Responsibility | Related Requirements | Candidate Folder |
|---|---|---|---|---|
| MOD-001 | Request Management Module | Create, update, retrieve refund requests | REQ-001, REQ-002, REQ-003 | [`application`](src/backend/app/application) |
| MOD-002 | Validation Module | Perform mandatory, format, and consistency validation | REQ-004, REQ-005, REQ-006, REQ-007, REQ-008, REQ-009 | [`application`](src/backend/app/application), [`domain`](src/backend/app/domain) |
| MOD-003 | Policy Retrieval Module | Retrieve policy context and references | REQ-010, REQ-011 | [`agents`](src/backend/app/agents), [`infrastructure`](src/backend/app/infrastructure) |
| MOD-004 | Eligibility Module | Generate eligibility readiness support outcome | REQ-012, REQ-013 | [`agents`](src/backend/app/agents), [`domain`](src/backend/app/domain) |
| MOD-005 | Summary Module | Generate reviewer-oriented summaries | REQ-014 | [`agents`](src/backend/app/agents) |
| MOD-006 | Reminder Module | Generate reminder drafts | REQ-015 | [`agents`](src/backend/app/agents) |
| MOD-007 | Assignment Module | Determine routing decision and ownership | REQ-016 | [`application`](src/backend/app/application), [`agents`](src/backend/app/agents) |
| MOD-008 | Tracking Module | Manage lifecycle status and history | REQ-017, REQ-018 | [`application`](src/backend/app/application), [`domain`](src/backend/app/domain) |
| MOD-009 | Audit and Traceability Module | Log activities and preserve traceable references | REQ-019, REQ-020 | [`core`](src/backend/app/core), [`infrastructure`](src/backend/app/infrastructure) |
| MOD-010 | API Module | Expose request, validation, AI, assignment, and reporting endpoints | REQ-001 to REQ-019 | [`api`](src/backend/app/api) |
| MOD-011 | Frontend Experience Module | Implement screens `SCR-001` to `SCR-009` | REQ-001 to REQ-018 | [`frontend`](src/frontend) |

## 13 AI Agent Architecture
The AI architecture uses task-bounded agents coordinated by backend orchestration. Each agent is constrained to a business function, reinforcing `REQ-013` and `REQ-019`.

```mermaid
flowchart TD
    ORCH[AI Orchestrator]
    VA[Validation Agent]
    PRA[Policy Retrieval Agent]
    EA[Eligibility Agent]
    SA[Summary Agent]
    AA[Assignment Agent]
    RA[Reminder Agent]
    TA[Testing Agent]
    TRA[Traceability Agent]
    RVA[Review Agent]
    LLM[LLM Gateway]
    KB[Knowledge Base]
    AUD[Audit Context]

    ORCH --> VA
    ORCH --> PRA
    ORCH --> EA
    ORCH --> SA
    ORCH --> AA
    ORCH --> RA
    ORCH --> TA
    ORCH --> TRA
    ORCH --> RVA
    VA --> LLM
    PRA --> LLM
    EA --> LLM
    SA --> LLM
    AA --> LLM
    RA --> LLM
    PRA --> KB
    EA --> KB
    SA --> KB
    TRA --> AUD
    RVA --> AUD
```

| Agent | Role in Architecture | Related Requirements |
|---|---|---|
| Validation Agent | Produces structured validation findings and missing item analysis | REQ-004 to REQ-009 |
| Policy Retrieval Agent | Retrieves policy excerpts and traceable policy source references | REQ-010, REQ-011 |
| Eligibility Agent | Produces advisory readiness result with rationale | REQ-012, REQ-013 |
| Summary Agent | Produces structured case summary for reviewer use | REQ-014 |
| Assignment Agent | Produces routing recommendation consistent with rules | REQ-016 |
| Reminder Agent | Produces passenger reminder draft based on missing items | REQ-015 |
| Testing Agent | Supports downstream test generation and coverage mapping | REQ-020 |
| Traceability Agent | Maintains requirement-to-architecture and architecture-to-test mappings | REQ-020 |
| Review Agent | Reviews AI outputs for quality, provenance, and explainability | REQ-013, REQ-019 |

## 14 Sequence Diagram
```mermaid
sequenceDiagram
    participant User as Customer Service Agent
    participant UI as Frontend
    participant API as Backend API
    participant VAL as Validation Service
    participant POL as Policy Service
    participant ELI as Eligibility Service
    participant SUM as Summary Service
    participant ASN as Assignment Service
    participant TRK as Tracking Service
    participant DB as SQLite

    User->>UI: Create refund request
    UI->>API: Submit request
    API->>DB: Save request
    API->>VAL: Validate request
    VAL->>DB: Store validation results
    API->>POL: Retrieve policy context
    POL->>DB: Store policy references
    API->>ELI: Evaluate readiness
    ELI->>DB: Store assessment
    API->>SUM: Generate summary
    SUM->>DB: Store summary and reminder context
    API->>ASN: Determine assignment
    ASN->>DB: Store assignment
    API->>TRK: Update lifecycle status
    TRK->>DB: Store lifecycle event
    API-->>UI: Return consolidated case view
```

## 15 Data Flow Diagram
```mermaid
flowchart LR
    INP[User Input] --> CAP[Request Capture]
    CAP --> VAL[Validation Processing]
    VAL --> MISS[Missing Info Model]
    MISS --> POL[Policy Retrieval]
    POL --> ELI[Eligibility Evaluation]
    ELI --> SUM[Summary Generation]
    MISS --> REM[Reminder Generation]
    SUM --> ASN[Assignment]
    ASN --> TRK[Tracking and Audit]
    CAP --> DB[(SQLite)]
    VAL --> DB
    POL --> DB
    ELI --> DB
    SUM --> DB
    REM --> DB
    ASN --> DB
    TRK --> DB
```

## 16 Integration Architecture
| Integration | Purpose | Direction | Related Requirements |
|---|---|---|---|
| Frontend to Backend | User interaction and workflow orchestration | Synchronous HTTP | REQ-001 to REQ-018 |
| Backend to Mock Booking System | Validate or enrich booking context in future mock integration path | Adapter-based request | REQ-005, REQ-006 |
| Backend to Policy Repository | Retrieve policy knowledge and source references | Read-oriented integration | REQ-010, REQ-011 |
| Backend to LLM | Execute bounded AI tasks | Controlled prompt-based invocation | REQ-012, REQ-014, REQ-015 |
| Backend to SQLite | Persist requests, state, and audit context | Repository pattern | REQ-003, REQ-017, REQ-019 |

```mermaid
flowchart TD
    FE[Frontend] --> BE[Backend API]
    BE --> MB[Mock Booking System]
    BE --> PR[Policy Repository]
    BE --> LLM[LLM Service]
    BE --> DB[(SQLite)]
```

## 17 Security Architecture
| Security Area | Architectural Approach | Related Requirements |
|---|---|---|
| Authentication | Session or token-based authentication boundary for operational users | REQ-017, REQ-019 |
| Authorization | Role-aware access to dashboard, review, and administrative views | REQ-018, REQ-019 |
| Audit | Immutable event-oriented audit records for key actions | REQ-019 |
| Secrets | Isolate LLM keys and runtime settings from source content | REQ-019 |
| Logging | Structured, privacy-aware log events with request correlation IDs | REQ-019 |

```mermaid
flowchart TD
    U[User] --> AUTH[Authentication Layer]
    AUTH --> AUTHZ[Authorization Rules]
    AUTHZ --> APP[Application Services]
    APP --> AUD[Audit Log]
    APP --> SEC[Secret-backed Integrations]
```

## 18 Deployment Architecture
| Environment | Deployment Shape | Intent | Related Requirements |
|---|---|---|---|
| Local | Static frontend plus local Python backend and local SQLite | Developer productivity and unit testing | REQ-001 to REQ-020 |
| Hackathon | Lightweight single-host or local-network deployment | Demo readiness and judge evaluation | REQ-018, REQ-019 |
| Production Ready | Split frontend, application service, managed database, managed secret store, managed observability | Future operationalization path | REQ-019, REQ-020 |

```mermaid
flowchart LR
    subgraph Local
        LF[Frontend]
        LB[Backend]
        LDB[(SQLite)]
        LF --> LB --> LDB
    end

    subgraph Hackathon
        HF[Frontend]
        HB[Backend]
        HDB[(SQLite)]
        HLLM[LLM]
        HF --> HB --> HDB
        HB --> HLLM
    end

    subgraph ProductionReady
        PF[Frontend Web]
        PB[Backend Service]
        PDB[(Managed DB)]
        POBS[Observability]
        PSEC[Secrets]
        PLLM[LLM]
        PF --> PB
        PB --> PDB
        PB --> POBS
        PB --> PSEC
        PB --> PLLM
    end
```

## 19 Error Handling Architecture
| Error Class | Architectural Handling | Related Requirements |
|---|---|---|
| Validation Error | Return field-level error responses and preserve unresolved state | REQ-004, REQ-005, REQ-009 |
| Policy Retrieval Error | Record controlled exception and allow review visibility | REQ-010, REQ-011 |
| AI Output Error | Capture generation failure, preserve audit context, allow retry | REQ-014, REQ-015, REQ-019 |
| Assignment Error | Prevent invalid routing and log attempted transition | REQ-016, REQ-017 |
| Persistence Error | Fail safely with correlation logging and non-destructive retry path | REQ-003, REQ-019 |

## 20 Logging Architecture
| Log Type | Contents | Consumer | Related Requirements |
|---|---|---|---|
| Request Log | Request creation, update, identifiers, status transitions | Developers, QA, operations | REQ-003, REQ-017 |
| Validation Log | Validation rules executed, failures, blockers | Developers, QA | REQ-004 to REQ-009 |
| AI Log | Prompt reference, knowledge source reference, output type, correlation ID | Governance reviewers, QA | REQ-010 to REQ-015, REQ-019 |
| Assignment Log | Routing decision, rationale, target queue | Operations, QA | REQ-016 |
| Audit Log | Cross-cutting workflow evidence | Reviewers, auditors | REQ-019, REQ-020 |

```mermaid
flowchart LR
    APP[Application Services] --> LOG[Structured Logger]
    AGT[AI Agents] --> LOG
    API[API Layer] --> LOG
    LOG --> FILE[Runtime Log Store]
    LOG --> AUD[(Audit Events)]
```

## 21 Configuration Architecture
Configuration is externalized to support environment-specific behavior without code changes.

| Configuration Area | Purpose | Related Requirements |
|---|---|---|
| Database Path | Select runtime database location | REQ-003, REQ-017 |
| LLM Endpoint | Select AI provider or mocked runtime | REQ-012, REQ-014, REQ-015 |
| Policy Repository Path | Configure policy source location | REQ-010, REQ-011 |
| Logging Level | Control verbosity for development and testing | REQ-019 |
| Feature Toggles | Enable or disable selected AI-assisted flows for demonstration control | REQ-013, REQ-018 |

```mermaid
flowchart TD
    CFG[Configuration Sources]
    ENV[Environment Variables]
    FILE[Config Files]
    APP[Backend Runtime]
    AGT[AI Orchestrator]
    DB[(SQLite)]

    CFG --> ENV
    CFG --> FILE
    ENV --> APP
    FILE --> APP
    APP --> AGT
    APP --> DB
```

## 22 AI Architecture
The AI architecture is organized as controlled prompt and context pipelines around business workflows.

### Prompt Flow
```mermaid
flowchart LR
    PRM[Prompt Template] --> CTX[Context Builder]
    CTX --> GATE[LLM Gateway]
    GATE --> PARSE[Response Parser]
    PARSE --> OUT[Structured Output]
```

### Knowledge Flow
```mermaid
flowchart LR
    REQCTX[Request Context] --> KSEL[Knowledge Selector]
    KSEL --> POLSRC[Policy Repository]
    KSEL --> CASESRC[Case Study Repository]
    POLSRC --> CTXBLD[Prompt Context Builder]
    CASESRC --> CTXBLD
    CTXBLD --> LLMX[LLM Invocation]
```

### Reasoning Flow
```mermaid
flowchart TD
    RV[Validation Findings] --> RC[Reasoning Context]
    PC[Policy Context] --> RC
    MC[Missing Items] --> RC
    RC --> EL[Eligibility Reasoning]
    EL --> SUM[Summary Reasoning]
    EL --> ASN[Assignment Recommendation]
```

### Human-in-the-loop
```mermaid
flowchart TD
    AIRES[AI Output] --> REV[Human Review Step]
    REV --> ACC[Accept]
    REV --> ADJ[Adjust]
    REV --> REJ[Reject]
    ACC --> NEXT[Workflow Progression]
    ADJ --> NEXT
    REJ --> HOLD[Case Held for Clarification]
```

These patterns directly support `REQ-013`, `REQ-014`, `REQ-015`, and `REQ-019`.

## 23 Knowledge Base Architecture
| Knowledge Source | Purpose | Related Requirements |
|---|---|---|
| Policy Repository | Airline refund policy source content for retrieval and traceability | REQ-010, REQ-011 |
| Prompt Repository | Controlled prompt templates for AI tasks | REQ-013, REQ-014, REQ-015 |
| Case Study Repository | Provides governed scenario context such as Sarah Johnson example | REQ-012, REQ-014 |

```mermaid
flowchart LR
    POL[Policy Repository] --> KB[Knowledge Access Layer]
    PRM[Prompt Repository] --> KB
    CASE[Case Study Repository] --> KB
    KB --> AI[AI Orchestrator]
    KB --> APP[Application Services]
```

## 24 Database Interaction
| Database Concern | Architectural Design | Related Requirements |
|---|---|---|
| Request Storage | Persist request core fields and status | REQ-003, REQ-017 |
| Validation Storage | Store field-level and business validation outcomes | REQ-004 to REQ-009 |
| Policy Reference Storage | Preserve policy source mapping | REQ-010, REQ-011 |
| Assessment Storage | Persist readiness and eligibility support result | REQ-012, REQ-013 |
| Summary and Reminder Storage | Store AI artifacts linked to request | REQ-014, REQ-015 |
| Assignment and Tracking Storage | Store routing and lifecycle events | REQ-016, REQ-017 |
| Audit Storage | Store full workflow evidence and correlation metadata | REQ-019, REQ-020 |

Candidate database entities:
- DB-001 request
- DB-002 passenger_profile
- DB-003 booking_reference
- DB-004 validation_result
- DB-005 missing_item
- DB-006 policy_reference
- DB-007 eligibility_assessment
- DB-008 summary_record
- DB-009 reminder_draft
- DB-010 assignment_record
- DB-011 lifecycle_event
- DB-012 audit_event

## 25 API Architecture
| API ID | Endpoint Intent | Method | Related Modules | Related Requirements | Related Screens |
|---|---|---|---|---|---|
| API-001 | Create refund request | POST | MOD-001, MOD-010 | REQ-001, REQ-002, REQ-003 | SCR-002 |
| API-002 | Retrieve request details | GET | MOD-001, MOD-010 | REQ-003, REQ-017 | SCR-001, SCR-007 |
| API-003 | Validate request | POST | MOD-002, MOD-010 | REQ-004 to REQ-009 | SCR-003 |
| API-004 | Retrieve policy context | POST | MOD-003, MOD-010 | REQ-010, REQ-011 | SCR-004, SCR-009 |
| API-005 | Evaluate eligibility readiness | POST | MOD-004, MOD-010 | REQ-012, REQ-013 | SCR-004 |
| API-006 | Generate AI summary | POST | MOD-005, MOD-010 | REQ-014 | SCR-005, SCR-009 |
| API-007 | Generate reminder draft | POST | MOD-006, MOD-010 | REQ-015 | SCR-005, SCR-009 |
| API-008 | Assign case | POST | MOD-007, MOD-010 | REQ-016 | SCR-006 |
| API-009 | Update and view tracking | GET and POST | MOD-008, MOD-010 | REQ-017, REQ-019 | SCR-007 |
| API-010 | Retrieve reports and AI review data | GET | MOD-009, MOD-010 | REQ-018, REQ-019, REQ-020 | SCR-008, SCR-009 |

## 26 Folder Structure
| Folder | Architectural Role |
|---|---|
| [`src/backend/app/api`](src/backend/app/api) | Controllers, request handlers, API contracts |
| [`src/backend/app/application`](src/backend/app/application) | Use cases, orchestration services, transaction boundaries |
| [`src/backend/app/domain`](src/backend/app/domain) | Entities, value objects, business policies |
| [`src/backend/app/infrastructure`](src/backend/app/infrastructure) | Repositories, adapters, gateways, persistence |
| [`src/backend/app/agents`](src/backend/app/agents) | AI agent implementations and orchestrators |
| [`src/backend/app/core`](src/backend/app/core) | Cross-cutting concerns such as config, logging, and security helpers |
| [`src/backend/app/schemas`](src/backend/app/schemas) | API and internal DTO schemas |
| [`src/frontend`](src/frontend) | User experience assets and page-level interactions |
| [`tests`](tests) | QA-aligned validation across unit, integration, system, and UAT levels |
| [`knowledge-base`](knowledge-base) | Policy, prompt, and case study knowledge assets |
| [`traceability`](traceability) | Cross-artifact mappings and evidence |

## 27 Design Patterns
| Pattern | Architectural Use | Related Requirements |
|---|---|---|
| Repository | Abstract database persistence from application services | REQ-003, REQ-019 |
| Service | Encapsulate use case orchestration and domain coordination | REQ-001 to REQ-018 |
| Dependency Injection | Improve testability and replaceable adapters | REQ-020 |
| Factory | Create agent invocations, prompt builders, and assessment objects consistently | REQ-012, REQ-014, REQ-015 |
| Strategy | Support alternate validation, assignment, and policy retrieval behaviors | REQ-005, REQ-010, REQ-016 |

## 28 Scalability Considerations
| Area | Consideration | Related Requirements |
|---|---|---|
| AI Processing | Keep agent responsibilities separate so heavier flows can be distributed later | REQ-012, REQ-014, REQ-015 |
| Persistence | Replace SQLite with managed relational storage when case volume grows | REQ-003, REQ-017 |
| Integration | Maintain adapter abstractions so mock services can be replaced by enterprise systems | REQ-010, REQ-020 |
| Frontend | Separate page modules for future richer client frameworks if needed | REQ-018 |
| Reporting | Move aggregated metrics into dedicated reporting services if operational scale expands | REQ-018, REQ-019 |

## 29 Performance Considerations
| Area | Consideration | Related Requirements |
|---|---|---|
| Validation | Perform deterministic validation before invoking AI to minimize unnecessary LLM calls | REQ-004 to REQ-009 |
| Policy Retrieval | Cache repository lookups where appropriate for repetitive policy access | REQ-010, REQ-011 |
| Summary Generation | Generate summaries only after key validation and policy steps complete | REQ-014 |
| Reporting | Derive dashboard summaries from indexed or pre-aggregated request state where possible | REQ-018 |
| Logging | Use structured but bounded logging payloads with correlation IDs | REQ-019 |

## 30 Responsible AI Architecture
| AI Control Area | Architectural Control | Related Requirements |
|---|---|---|
| Explainability | Attach policy references and rationale summaries to AI outputs | REQ-011, REQ-014 |
| Confidence | Represent output certainty as advisory metadata rather than decision authority | REQ-012, REQ-013 |
| Auditability | Log prompt references, source context, output type, and request correlation | REQ-019 |
| Human Override | Require explicit human review for workflow progression and approval-relevant actions | REQ-013 |
| Scope Control | Limit each agent to a bounded, business-specific task | REQ-013, REQ-020 |

## 31 Architecture Decisions ADR
| ADR ID | Decision | Rationale | Related Requirements |
|---|---|---|---|
| ADR-001 | Use Clean Architecture | Improves maintainability, testability, and dependency control | REQ-020 |
| ADR-002 | Use layered separation between UI, application, domain, infrastructure, and AI | Makes implementation responsibilities explicit for developers and QA | REQ-001 to REQ-020 |
| ADR-003 | Keep frontend lightweight using repository-aligned web assets | Fits hackathon scope and accelerates screen delivery | REQ-001, REQ-018 |
| ADR-004 | Use Python backend orchestration | Supports rapid service development and AI integration patterns | REQ-004, REQ-010, REQ-019 |
| ADR-005 | Expose RESTful APIs