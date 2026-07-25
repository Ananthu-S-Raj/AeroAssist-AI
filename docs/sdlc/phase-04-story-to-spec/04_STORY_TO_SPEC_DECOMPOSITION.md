# Story to Spec Decomposition

## Document Metadata
- Document ID: SSD-001
- Version: 1.0.0
- AI Agent: Story Decomposition and Specification Architect AGT-004
- Prompt ID: PRM-005
- Generated Date: 2026-07-24
- Dependencies: [`00_PROJECT_CHARTER.md`](docs/sdlc/phase-00-project-initiation/00_PROJECT_CHARTER.md), [`01_FUNCTIONAL_REQUIREMENTS_DOCUMENT.md`](docs/sdlc/phase-01-requirement-engineering/01_FUNCTIONAL_REQUIREMENTS_DOCUMENT.md), [`02_APPLICATION_AND_TECHNICAL_ARCHITECTURE.md`](docs/sdlc/phase-03-architecture-design/02_APPLICATION_AND_TECHNICAL_ARCHITECTURE.md), [`03_DATABASE_DESIGN_AND_DATA_MODEL.md`](docs/sdlc/phase-04-database-design/03_DATABASE_DESIGN_AND_DATA_MODEL.md)
- Review Status: Draft

## 1. Executive Summary
This Story-to-Spec Decomposition converts the approved business, functional, architectural, and data baselines into implementation-ready specification units for AeroAssist AI. The document bridges business analysis and software development by decomposing approved user stories, requirements, rules, modules, APIs, screens, database entities, AI agents, and workflow states into actionable units that developers, testers, and AI delivery agents can implement without ambiguity.

The SSD is intentionally oriented toward developer handoff and implementation sequencing. It defines how the approved capabilities should be split into delivery modules, epics, workflow slices, validation logic, API contracts, database touchpoints, UI behaviors, exception handling, test scopes, and traceability structures so subsequent implementation and testing phases can proceed in a controlled manner.

## 2. SSD Objectives
| Objective ID | Objective | Related Artifacts |
|---|---|---|
| SSD-OBJ-01 | Decompose approved requirements into implementation-ready modules and stories | REQ-001 to REQ-020 |
| SSD-OBJ-02 | Define clear handoff boundaries between backend, frontend, AI, and QA teams | MOD-001 to MOD-010 |
| SSD-OBJ-03 | Specify detailed workflows, validations, exceptions, and states for each business capability | BR-001 to BR-011 |
| SSD-OBJ-04 | Map implementation work to screens, APIs, database entities, and AI agents | SCR-001 to SCR-009, API-001 to API-010, DB-001 to DB-019 |
| SSD-OBJ-05 | Establish a sequencing model that supports iterative development and verification | US-001 to US-008 |
| SSD-OBJ-06 | Preserve full SDLC traceability for implementation and QA readiness | REQ-020 |

## 3. Module Decomposition
| Module | Purpose | Related REQ IDs | Related BR IDs | Related US IDs | Related SCR IDs | Related DB IDs | Related AI Agents |
|---|---|---|---|---|---|---|---|
| MOD-001 Request Intake | Capture passenger, booking, and refund request data and create the case anchor | REQ-001, REQ-002, REQ-003 | BR-001, BR-004 | US-001 | SCR-001, SCR-002 | DB-001, DB-002, DB-003 | AGT-001 |
| MOD-002 Validation | Validate mandatory data, formats, cross-field consistency, and missing information | REQ-004, REQ-005, REQ-006, REQ-007, REQ-008, REQ-009 | BR-001, BR-002, BR-005, BR-006 | US-002 | SCR-003, SCR-009 | DB-004, DB-005, DB-013 | AGT-004 |
| MOD-003 Policy Retrieval | Retrieve and persist policy context, source references, and evidence fragments | REQ-010, REQ-011 | BR-007 | US-003 | SCR-004, SCR-009 | DB-006, DB-007, DB-014, DB-015 | AGT-005 |
| MOD-004 Eligibility Assessment | Produce advisory readiness and eligibility outcome with rationale | REQ-012, REQ-013 | BR-003, BR-006, BR-007, BR-008 | US-003 | SCR-004, SCR-009 | DB-008, DB-017, DB-018, DB-019 | AGT-006 |
| MOD-005 AI Summary | Generate reviewer summary and persist explainable AI output | REQ-014 | BR-007, BR-008 | US-004 | SCR-005, SCR-009 | DB-007, DB-009, DB-014, DB-015, DB-017, DB-018 | AGT-007 |
| MOD-006 Reminder | Produce personalized reminder drafts based on unresolved missing items | REQ-015 | BR-005, BR-009 | US-005 | SCR-005, SCR-009 | DB-005, DB-010, DB-014, DB-015 | AGT-009 |
| MOD-007 Assignment | Route ready or conditionally ready cases to the proper queue or team | REQ-016 | BR-010 | US-006 | SCR-006, SCR-007 | DB-011, DB-012, DB-013, DB-018 | AGT-008 |
| MOD-008 Tracking | Maintain request lifecycle, status history, and operational visibility | REQ-017, REQ-018 | BR-004, BR-010 | US-006, US-007 | SCR-001, SCR-007, SCR-008 | DB-003, DB-011, DB-012, DB-013 | AGT-011 |
| MOD-009 Audit and Review | Preserve audit trail, AI review evidence, prompt context, and human review decisions | REQ-019, REQ-020 | BR-008, BR-011 | US-004, US-008 | SCR-007, SCR-009 | DB-013, DB-014, DB-015, DB-016, DB-017, DB-018, DB-019 | AGT-011, AGT-012 |
| MOD-010 Dashboard and Reporting | Present status summaries, queue metrics, operational KPIs, and AI review visibility | REQ-018, REQ-019, REQ-020 | BR-010, BR-011 | US-007, US-008 | SCR-001, SCR-008, SCR-009 | DB-003, DB-011, DB-012, DB-013, DB-018, DB-019 | AGT-011, AGT-012 |

## 4. Epic Breakdown
| Epic ID | Epic Name | Delivery Intent | Primary Modules | Sequence Priority |
|---|---|---|---|---|
| EPIC-001 | Request Capture Foundation | Establish case creation, request persistence, and base identifiers | MOD-001 | 1 |
| EPIC-002 | Validation and Missing Data Control | Introduce validation engine and missing information model | MOD-002 | 2 |
| EPIC-003 | Policy Intelligence Foundation | Introduce policy retrieval and evidence persistence | MOD-003 | 3 |
| EPIC-004 | Eligibility Advisory Engine | Add advisory eligibility assessment with human-in-the-loop controls | MOD-004 | 4 |
| EPIC-005 | AI Summary and Reminder Generation | Generate explainable summaries and reminder drafts | MOD-005, MOD-006 | 5 |
| EPIC-006 | Assignment and Lifecycle Management | Route cases and track lifecycle progression | MOD-007, MOD-008 | 6 |
| EPIC-007 | Auditability and AI Governance | Persist prompt history, execution traces, and review decisions | MOD-009 | 7 |
| EPIC-008 | Dashboard and Reporting | Deliver operational visibility and evaluation metrics | MOD-010 | 8 |
| EPIC-009 | Traceability and QA Readiness | Close traceability and testing coverage across all modules | MOD-009, MOD-010 | 9 |

## 5. User Story Decomposition

### US-001 Passenger Refund Submission
| Attribute | Detail |
|---|---|
| Story Goal | Create a refund request with core passenger and booking details |
| Preconditions | User has access to request intake flow; passenger and booking data are available in whole or part |
| Trigger | Agent opens new request screen |
| Main Flow | Open request form → enter passenger details → enter booking details → enter refund reason → save request → receive request number |
| Alternate Flow | Save as draft with partial data when non-blocking fields are missing |
| Exception Flow | Duplicate request detected or mandatory fields absent |
| Business Rules | BR-001, BR-004 |
| Validation Rules | Mandatory field presence, duplicate request check |
| Success Outcome | Request is stored and available for downstream validation |
| Failure Outcome | Request remains unsaved or saved as draft with blockers highlighted |
| Linked APIs | API-001, API-002 |
| Linked Database Tables | DB-001, DB-002, DB-003 |
| Linked Screens | SCR-002, SCR-001 |
| Linked AI Agents | AGT-001 |

### US-002 Agent Validation Guidance
| Attribute | Detail |
|---|---|
| Story Goal | Surface validation issues before review |
| Preconditions | Refund request exists |
| Trigger | Agent submits request for validation |
| Main Flow | Execute mandatory validation → execute format validation → execute cross-field validation → persist results → display blockers and warnings |
| Alternate Flow | Only warnings are present and case can proceed conditionally |
| Exception Flow | Invalid booking identifiers or inconsistent route data cause blocking failure |
| Business Rules | BR-001, BR-002, BR-005, BR-006 |
| Validation Rules | Mandatory, regex, business, AI-assisted missing item checks |
| Success Outcome | Validation results clearly indicate next actions |
| Failure Outcome | Case remains in validation pending or waiting for passenger |
| Linked APIs | API-003 |
| Linked Database Tables | DB-004, DB-005, DB-013 |
| Linked Screens | SCR-003, SCR-009 |
| Linked AI Agents | AGT-004 |

### US-003 Policy-Aware Evaluation
| Attribute | Detail |
|---|---|
| Story Goal | Ground assessment in traceable policy evidence and readiness logic |
| Preconditions | Validation is complete enough to proceed; request and booking exist |
| Trigger | Reviewer or system workflow requests policy-aware evaluation |
| Main Flow | Retrieve policy references → persist policy evidence → evaluate readiness → generate advisory outcome |
| Alternate Flow | No direct policy match found and fallback review path is used |
| Exception Flow | Policy retrieval failure or unsupported itinerary prevents evaluation |
| Business Rules | BR-003, BR-006, BR-007, BR-008 |
| Validation Rules | Policy availability, evidence sufficiency, readiness gating |
| Success Outcome | Request receives an advisory readiness result with traceable policy support |
| Failure Outcome | Request remains in exception or manual review state |
| Linked APIs | API-004, API-005 |
| Linked Database Tables | DB-006, DB-007, DB-008, DB-017, DB-018 |
| Linked Screens | SCR-004, SCR-009 |
| Linked AI Agents | AGT-005, AGT-006 |

### US-004 AI Summary for Reviewer Triage
| Attribute | Detail |
|---|---|
| Story Goal | Produce a concise, explainable case summary for reviewer use |
| Preconditions | Validation and policy-aware evaluation completed |
| Trigger | User opens summary flow or backend invokes summary generation |
| Main Flow | Build prompt context → generate summary → persist AI output and confidence → expose summary to reviewer |
| Alternate Flow | Summary regenerated after additional passenger information is received |
| Exception Flow | AI generation failure requires retry or manual note workflow |
| Business Rules | BR-007, BR-008 |
| Validation Rules | Summary requires linked request, evidence, and advisory context |
| Success Outcome | Reviewer receives structured case summary and recommended next step |
| Failure Outcome | Summary screen displays controlled failure state with audit record |
| Linked APIs | API-006 |
| Linked Database Tables | DB-007, DB-009, DB-014, DB-015, DB-016, DB-017, DB-018, DB-019 |
| Linked Screens | SCR-005, SCR-009 |
| Linked AI Agents | AGT-007, AGT-012 |

### US-005 Reminder Draft Support
| Attribute | Detail |
|---|---|
| Story Goal | Draft passenger reminders for unresolved missing items |
| Preconditions | Missing information exists and is unresolved |
| Trigger | Agent selects reminder generation |
| Main Flow | Read unresolved missing items → assemble prompt context → generate reminder → persist draft → display for review |
| Alternate Flow | Reminder regenerated after missing item list changes |
| Exception Flow | No unresolved item exists or AI reminder generation fails |
| Business Rules | BR-005, BR-009 |
| Validation Rules | Missing item list must be non-empty |
| Success Outcome | Reminder draft is available for human review and follow-up |
| Failure Outcome | Reminder generation blocked or retried with controlled error |
| Linked APIs | API-007 |
| Linked Database Tables | DB-005, DB-010, DB-014, DB-015, DB-016 |
| Linked Screens | SCR-005, SCR-009 |
| Linked AI Agents | AGT-009 |

### US-006 Automated Routing
| Attribute | Detail |
|---|---|
| Story Goal | Route the case to the correct queue and owner |
| Preconditions | Case has a valid readiness state and assignment inputs |
| Trigger | Assignment step invoked after evaluation and summary |
| Main Flow | Read readiness state → apply assignment logic → persist assignment → append status history |
| Alternate Flow | Manual reassignment occurs after human review |
| Exception Flow | No valid routing rule is available |
| Business Rules | BR-004, BR-010 |
| Validation Rules | Routing target must match status and readiness state |
| Success Outcome | Case appears in the correct queue with visible ownership |
| Failure Outcome | Case remains unassigned with logged routing exception |
| Linked APIs | API-008, API-009 |
| Linked Database Tables | DB-011, DB-012, DB-013, DB-018, DB-019 |
| Linked Screens | SCR-006, SCR-007 |
| Linked AI Agents | AGT-008, AGT-011 |

### US-007 Lifecycle Monitoring
| Attribute | Detail |
|---|---|
| Story Goal | Provide clear operational visibility into the state of all requests |
| Preconditions | Requests and status history exist |
| Trigger | User opens dashboard or reporting views |
| Main Flow | Query request metrics → aggregate status data → display queue and KPI summaries |
| Alternate Flow | Filter by status, team, or readiness state |
| Exception Flow | Reporting query or data source failure |
| Business Rules | BR-004, BR-010 |
| Validation Rules | Reporting filters must be valid |
| Success Outcome | Users can monitor progress, bottlenecks, and queue distribution |
| Failure Outcome | Controlled reporting error with retry path |
| Linked APIs | API-002, API-009, API-010 |
| Linked Database Tables | DB-003, DB-011, DB-012, DB-013 |
| Linked Screens | SCR-001, SCR-007, SCR-008 |
| Linked AI Agents | AGT-011 |

### US-008 Traceability Governance
| Attribute | Detail |
|---|---|
| Story Goal | Preserve mapping across requirements, APIs, modules, screens, agents, and future tests |
| Preconditions | Implementation artifacts are defined |
| Trigger | Governance review or traceability capture event |
| Main Flow | Capture trace context → persist audit and AI references → expose review evidence |
| Alternate Flow | Traceability updated after module or API refinement |
| Exception Flow | Missing linkage is detected during QA or review |
| Business Rules | BR-011 |
| Validation Rules | Every implementation unit must link to upstream requirements |
| Success Outcome | Traceability evidence supports QA, review, and SDLC continuity |
| Failure Outcome | Traceability defect raised for remediation |
| Linked APIs | API-010 |
| Linked Database Tables | DB-013, DB-014, DB-015, DB-016, DB-019 |
| Linked Screens | SCR-008, SCR-009 |
| Linked AI Agents | AGT-011, AGT-012 |

## 6. Workflow Specifications

### New Refund Request Workflow
```mermaid
flowchart TD
    A[Open SCR-002] --> B[Capture Passenger Data]
    B --> C[Capture Booking Data]
    C --> D[Capture Refund Reason]
    D --> E[Persist Request via API-001]
    E --> F[Create DB-001 DB-002 DB-003 records]
    F --> G[Show Request Number on SCR-001]
```

### Validation Workflow
```mermaid
flowchart TD
    A[Trigger API-003] --> B[Run Mandatory Validation]
    B --> C[Run Format Validation]
    C --> D[Run Cross Field Validation]
    D --> E[Run Missing Info Detection]
    E --> F[Persist DB-004 and DB-005]
    F --> G{Blocking Issues Present}
    G -->|Yes| H[Stay in Validation Pending or Waiting for Passenger]
    G -->|No| I[Proceed to Policy Retrieval]
```

### Policy Retrieval Workflow
```mermaid
flowchart TD
    A[Validation Complete] --> B[Invoke API-004]
    B --> C[Read Policy Repository]
    C --> D[Create DB-006 PolicyReference]
    D --> E[Create DB-007 PolicyEvidence]
    E --> F[Expose Evidence on SCR-004 and SCR-009]
```

### Eligibility Workflow
```mermaid
flowchart TD
    A[Policy and Validation Context Ready] --> B[Invoke API-005]
    B --> C[Evaluate Readiness State]
    C --> D[Generate Advisory Recommendation]
    D --> E[Persist DB-008 DB-017 DB-018]
    E --> F[Display on SCR-004]
```

### Assignment Workflow
```mermaid
flowchart TD
    A[Eligibility and Summary Complete] --> B[Invoke API-008]
    B --> C[Apply Routing Rules]
    C --> D[Persist DB-011 Assignment]
    D --> E[Append DB-012 StatusHistory]
    E --> F[Update DB-003 Current Status]
    F --> G[Display on SCR-006 and SCR-007]
```

### Reminder Workflow
```mermaid
flowchart TD
    A[Missing Items Exist] --> B[Invoke API-007]
    B --> C[Load DB-005 MissingInformation]
    C --> D[Generate Reminder Draft]
    D --> E[Persist DB-010 Reminder]
    E --> F[Display Draft on SCR-005]
```

### Tracking Workflow
```mermaid
flowchart TD
    A[Open SCR-007] --> B[Read DB-003 Current Status]
    B --> C[Read DB-011 Assignment]
    C --> D[Read DB-012 StatusHistory]
    D --> E[Read DB-013 AuditLog]
    E --> F[Display Timeline and Ownership]
```

## 7. Business Rule Specifications
| Business Rule | Implementation Logic |
|---|---|
| BR-001 | `MOD-001` and `MOD-002` must reject progression if mandatory passenger, PNR, ticket, and refund reason fields are not available for required stages. |
| BR-002 | `MOD-002` must validate PNR and ticket number against configured format patterns before downstream evaluation. |
| BR-003 | `MOD-004` must mark all eligibility outcomes as advisory; `MOD-009` must require human decision capture for overrides or approvals. |
| BR-004 | `MOD-008` must enforce valid state transitions and append every transition to `DB-012`. |
| BR-005 | `MOD-002` must create unresolved `DB-005` records for missing booking details or documents; `MOD-006` may only generate reminders from unresolved records. |
| BR-006 | `MOD-002` and `MOD-004` must prevent movement to Ready for Review when blocking validation issues remain. |
| BR-007 | `MOD-003` must persist `DB-006` and `DB-007` evidence before `MOD-004` or `MOD-005` rely on policy context. |
| BR-008 | `MOD-005` and `MOD-009` must persist AI provenance in `DB-014`, `DB-015`, `DB-016`, `DB-017`, and `DB-018`. |
| BR-009 | `MOD-006` reminder content must map only to unresolved missing items and must be human-reviewable before use. |
| BR-010 | `MOD-007` and `MOD-008` must route cases based on readiness state and update ownership and status consistently. |
| BR-011 | `MOD-009` and `MOD-010` must preserve mappings across REQ, BR, US, SCR, API, DB, AGT, and future tests. |

## 8. Validation Specifications
| Validation Category | Specification | Owning Module | Related REQ |
|---|---|---|---|
| Mandatory | Passenger name, PNR, ticket number, refund reason, and request context must exist | MOD-002 | REQ-004 |
| Format | PNR must be six-character alphanumeric; ticket number must match configured ticket format | MOD-002 | REQ-005 |
| Business | Payment method status and booking context must satisfy readiness rules | MOD-002 | REQ-006, REQ-007 |
| AI | Missing-information relevance and policy retrieval alignment may be enriched by AI but not replace deterministic validation | MOD-002, MOD-003 | REQ-007, REQ-010 |
| Cross-field | Route, cancellation reason, and booking context must not contradict each other | MOD-002 | REQ-006 |
| Duplicate | Same passenger, PNR, and ticket combination must be checked before request creation | MOD-001 | REQ-003 |
| Review Gate | Cases with blocking validations cannot transition to Ready for Review | MOD-008 | REQ-017 |

## 9. API Specification Mapping
| Module | Planned APIs | Specification Intent |
|---|---|---|
| MOD-001 | API-001, API-002 | Create and retrieve refund requests |
| MOD-002 | API-003 | Run validation and missing-information detection |
| MOD-003 | API-004 | Retrieve policy references and evidence |
| MOD-004 | API-005 | Evaluate eligibility readiness and advisory outcome |
| MOD-005 | API-006 | Generate and retrieve AI summary |
| MOD-006 | API-007 | Generate and retrieve reminder drafts |
| MOD-007 | API-008 | Assign case and expose routing rationale |
| MOD-008 | API-009 | Retrieve and update tracking and lifecycle state |
| MOD-009 | API-010 | Retrieve AI review, audit, and traceability evidence |
| MOD-010 | API-002, API-009, API-010 | Compose dashboard and reporting views |

## 10. Database Mapping
| Workflow | Database Entities |
|---|---|
| Request Intake | DB-001, DB-002, DB-003 |
| Validation | DB-004, DB-005, DB-013 |
| Policy Retrieval | DB-006, DB-007, DB-014, DB-015 |
| Eligibility | DB-008, DB-017, DB-018, DB-019 |
| AI Summary | DB-007, DB-009, DB-014, DB-015, DB-016, DB-017, DB-018 |
| Reminder | DB-005, DB-010, DB-014, DB-015 |
| Assignment | DB-011, DB-012, DB-013, DB-018 |
| Tracking | DB-003, DB-011, DB-012, DB-013 |
| Audit and Review | DB-013, DB-014, DB-015, DB-016, DB-017, DB-018, DB-019 |
| Reporting | DB-003, DB-011, DB-012, DB-013 |

## 11. Screen Behaviour Specifications
| Screen | Entry Conditions | Exit Conditions | UI Behaviour | Validation Behaviour | AI Behaviour | Error Handling | Success Behaviour |
|---|---|---|---|---|---|---|---|
| SCR-001 Dashboard | User authenticated and requests exist | User navigates to request, tracking, or reports | Show queue and status summary | Filter inputs validated | None required directly | Display controlled reporting errors | Show up-to-date request list and KPIs |
| SCR-002 New Request | User opens intake flow | Request saved or cancelled | Present structured form with clear sections | Field validation before save and submit | None direct | Duplicate or missing mandatory data surfaced inline | Request number displayed and request becomes visible in dashboard |
| SCR-003 Validation | Request exists | User resolves issues or proceeds | Show blockers, warnings, and missing items grouped by type | Mandatory, format, business, AI-enriched checks | Missing-item detection support | Validation failure stays on screen with actionable feedback | Case either progresses or moves to waiting state |
| SCR-004 Eligibility | Validation context exists | User views summary or exits | Display readiness result, policy evidence, and disclaimer | Eligibility gated by validation completeness | Eligibility agent output displayed as advisory | Policy retrieval or assessment failure shown with fallback | Advisory result ready for summary or review |
| SCR-005 AI Summary | Request has evaluation context | User moves to assignment or reminder flow | Show summary plus reminder preview | Summary tied to valid request and evidence | Summary and reminder generation visible | AI output failures allow retry | Reviewer-ready summary and reminder draft available |
| SCR-006 Assignment | Readiness state exists | Assignment confirmed or revised | Show team and queue recommendation | Routing constraints enforced | Assignment recommendation visible if generated | Invalid routing state blocks confirmation | Case ownership updated |
| SCR-007 Tracking | Request exists | User returns to dashboard or reports | Display timeline, owner, and audit history | State history must be valid | None primary | Missing tracking data surfaced as audit defect | Full lifecycle and ownership view available |
| SCR-008 Reports | Sufficient request data exists | User exports or navigates away | Show aggregated metrics and filters | Report filters validated | None primary | Query or data aggregation issues surfaced gracefully | KPI and trend views available |
| SCR-009 AI Review | AI outputs exist | User returns to eligibility, summary, or tracking | Show output, evidence, provenance, confidence, and decisions | Audit linkage required | Full AI review and governance view | Missing provenance treated as review defect | Governance-ready explainability evidence shown |

## 12. AI Agent Behaviour Specifications
| Agent | Inputs | Outputs | Prompt Context | Decision Logic | Confidence Handling | Human Override | Failure Handling | Audit Logging |
|---|---|---|---|---|---|---|---|---|
| AGT-004 Validation Agent | Request data, booking data | Validation findings | Request context and validation rules | Detect missing and inconsistent data | Low-confidence outcomes treated as warnings | Agent cannot override deterministic rules | Return structured failure with retry marker | Persist prompt and execution metadata |
| AGT-005 Policy Retrieval Agent | Booking context, route, refund reason | Policy references and evidence | Policy repository and request context | Select best matching policy content | Confidence derived from evidence match quality | Human can reject policy match | Retrieval failure triggers fallback review path | Persist policy source and execution trace |
| AGT-006 Eligibility Agent | Validation results, policy evidence | Advisory readiness outcome | Policy evidence plus request completeness | Determine ready, conditional, or incomplete | Confidence stored in DB-017 | Human must approve any downstream action | Failure returns manual review state | Persist recommendation and assessment logs |
| AGT-007 Summary Agent | Request context, policy evidence, assessment | AI summary | Consolidated request, evidence, and status context | Summarize issues and next step | Confidence exposed on AI review screen | Human may reject or regenerate summary | Failure logs exception and allows retry | Prompt and output logging mandatory |
| AGT-008 Assignment Agent | Readiness state, business routing inputs | Assignment recommendation | Readiness state and routing policies | Recommend target team or queue | Confidence optional advisory metadata | Human can reassign | Failure leaves case unassigned with logged issue | Persist recommendation and assignment rationale |
| AGT-009 Reminder Agent | Missing items, passenger context | Reminder draft | Unresolved missing info and passenger communication context | Draft concise and contextual reminder | Confidence stored as communication quality signal | Human reviews draft before use | Failure leaves manual follow-up path | Persist prompt reference and reminder output |
| AGT-010 Testing Agent | Requirements, APIs, workflows | Future test mapping | REQ, API, DB, workflow traces | Suggest coverage strategy | Confidence not operationally critical | QA retains full control | Failure creates no production impact | Traceability only |
| AGT-011 Traceability Agent | REQ, BR, US, API, DB, SCR, MOD links | Traceability evidence | Approved artifact references | Validate mapping completeness | Confidence treated as review indicator | Humans resolve mapping gaps | Failure raises traceability defect | Store audit of linkage checks |
| AGT-012 Review Agent | AI outputs, audit data, review metadata | Review findings and decisions | AI outputs plus provenance | Flag explainability or governance issues | Confidence measures review certainty | Human finalizes review decision | Failure blocks governance completion only | Persist review decisions and timestamps |

## 13. State Machine
```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Submitted
    Submitted --> ValidationPending
    ValidationPending --> WaitingForPassenger
    ValidationPending --> ReadyForReview
    WaitingForPassenger --> ValidationPending
    ReadyForReview --> Assigned
    Assigned --> UnderReview
    UnderReview --> Approved
    UnderReview --> Rejected
    Approved --> RefundProcessed
    RefundProcessed --> Closed
    Rejected --> Closed
```

## 14. Sequence Specifications

### End-to-End Request Processing Sequence
```mermaid
sequenceDiagram
    participant Agent as Customer Service Agent
    participant UI as Frontend
    participant API as Backend API
    participant Intake as MOD-001
    participant Validation as MOD-002
    participant Policy as MOD-003
    participant Eligibility as MOD-004
    participant Summary as MOD-005
    participant Assignment as MOD-007
    participant Tracking as MOD-008
    participant DB as Database

    Agent->>UI: Create request
    UI->>API: API-001 create request
    API->>Intake: Persist request entities
    Intake->>DB: Write DB-001 DB-002 DB-003
    API->>Validation: API-003 validate request
    Validation->>DB: Write DB-004 DB-005
    API->>Policy: API-004 retrieve policy
    Policy->>DB: Write DB-006 DB-007
    API->>Eligibility: API-005 evaluate readiness
    Eligibility->>DB: Write DB-008 DB-017 DB-018
    API->>Summary: API-006 generate summary
    Summary->>DB: Write DB-009 DB-014 DB-015 DB-016
    API->>Assignment: API-008 assign case
    Assignment->>DB: Write DB-011 DB-012
    API->>Tracking: API-009 update tracking
    Tracking->>DB: Write DB-013 and update DB-003
    API-->>UI: Return consolidated case state
```

### Reminder and Waiting-for-Passenger Sequence
```mermaid
sequenceDiagram
    participant Agent as Customer Service Agent
    participant UI as Frontend
    participant API as Backend API
    participant Validation as MOD-002
    participant Reminder as MOD-006
    participant Tracking as MOD-008
    participant DB as Database

    Agent->>UI: Review validation blockers
    UI->>API: API-003 validation details
    API->>Validation: Load missing items
    Validation->>DB: Read DB-004 DB-005
    Agent->>UI: Request reminder draft
    UI->>API: API-007 generate reminder
    API->>Reminder: Build reminder context
    Reminder->>DB: Write DB-010 and AI provenance data
    API->>Tracking: Update status to Waiting for Passenger
    Tracking->>DB: Write DB-012 and update DB-003
    API-->>UI: Return reminder draft and updated status
```

## 15. Exception Catalogue
| Exception | Detection Point | Handling Strategy | Owning Modules |
|---|---|---|---|
| Missing PNR | Intake and validation | Block progression, create missing-info record, show actionable validation error | MOD-001, MOD-002 |
| Missing Ticket | Intake and validation | Block progression, create missing-info record, generate reminder path | MOD-001, MOD-002, MOD-006 |
| Missing Payment Method | Validation and eligibility gate | Mark case incomplete and route to Waiting for Passenger | MOD-002, MOD-004, MOD-008 |
| Non-refundable Ticket | Policy retrieval and eligibility | Persist policy evidence, show advisory non-eligible outcome, require human review | MOD-003, MOD-004 |
| Invalid Booking | Validation | Flag blocking validation defect and prevent further progression | MOD-002 |
| Duplicate Request | Intake | Reject duplicate create or convert to tracked existing request view | MOD-001 |
| AI Failure | Any AI module | Persist failure log, expose retry option, do not corrupt case state | MOD-003 to MOD-009 |
| Policy Retrieval Failure | Policy retrieval | Persist exception and require manual review path | MOD-003, MOD-009 |
| Database Failure | Any persistence operation | Roll back unit of work, show controlled error, log failure | MOD-001 to MOD-009 |

## 16. Implementation Units
| Unit ID | Module | Implementation Unit | Complexity | Sequencing Guidance |
|---|---|---|---|---|
| IU-001 | MOD-001 | Request DTOs, create request API, request number generation | Medium | Build first because all other flows depend on request existence |
| IU-002 | MOD-001 | Passenger and booking persistence repositories | Medium | Implement alongside request creation |
| IU-003 | MOD-002 | Mandatory and format validation engine | Medium | Implement after request persistence |
| IU-004 | MOD-002 | Cross-field and missing-info detection rules | High | Implement once base validation engine is stable |
| IU-005 | MOD-003 | Policy repository access and policy reference persistence | Medium | Start after validation outputs are available |
| IU-006 | MOD-003 | Policy evidence extraction and storage | Medium | Implement before eligibility and summary |
| IU-007 | MOD-004 | Eligibility rule service and advisory result model | High | Depends on validation and policy modules |
| IU-008 | MOD-005 | Summary prompt builder and summary persistence | High | Depends on eligibility and policy evidence |
| IU-009 | MOD-006 | Reminder context builder and reminder draft flow | Medium | Depends on missing-information model |
| IU-010 | MOD-007 | Assignment rule engine and queue persistence | Medium | Depends on eligibility and summary state |
| IU-011 | MOD-008 | Status transition service and history persistence | Medium | Implement before assignment finalization |
| IU-012 | MOD-009 | Audit logger, prompt history, AI execution logging | High | Implement as shared infrastructure before full AI rollout |
| IU-013 | MOD-010 | Dashboard aggregation queries and reporting endpoints | Medium | Implement after request and tracking modules stabilize |
| IU-014 | MOD-009 | AI review and human decision persistence | Medium | Implement before governance and QA completion |
| IU-015 | All | Traceability annotations and QA hooks | Medium | Apply across implementation as a continuous activity |

## 17. QA Readiness
| Workflow | Unit Test | Integration Test | System Test | UAT | AI Output Validation |
|---|---|---|---|---|---|
| Request Intake | Validate DTOs, duplicate logic | API-001 with DB-001 to DB-003 | Create full request from UI | Agent creates case successfully | Not primary |
| Validation | Field, regex, and rule engine checks | API-003 with DB-004 and DB-005 | Validation screen end-to-end | Agent sees blockers and next actions | Validate missing-item relevance |
| Policy Retrieval | Repository selection logic | API-004 with DB-006 and DB-007 | Eligibility screen evidence visibility | Reviewer sees policy evidence | Validate source and evidence linkage |
| Eligibility | Readiness rules | API-005 with DB-008 DB-017 DB-018 | Advisory outcome end-to-end | Reviewer sees correct advisory state | Validate rationale and confidence |
| Summary | Summary construction logic | API-006 with AI provenance tables | Summary flow end-to-end | Reviewer consumes usable summary | Validate summary completeness and explainability |
| Reminder | Draft generation logic | API-007 with DB-010 | Reminder draft end-to-end | Agent can send or