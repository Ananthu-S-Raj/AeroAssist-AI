# Screenshot Guide

This document describes the screenshots that should be captured for documentation, portfolio, and presentation use. Screenshots are not included in this repository — they must be captured manually from a running instance.

---

## 1. Dashboard Overview

| Field | Value |
|---|---|
| **Page** | Dashboard |
| **URL** | `http://localhost:5173/dashboard` (or deployed URL) |
| **Purpose** | Main landing page showing system overview |

**What to show:**
- The full dashboard view with the application shell (sidebar navigation, header)
- StatCards showing key metrics (total refunds, pending assessments, approved/rejected counts)
- DataTable displaying recent refund requests with columns (ID, passenger, status, amount, date)
- Status distribution chart or badge distribution (pie chart or bar chart of refund statuses)
- Any filter/search controls at the top of the table

**What to highlight:**
- Draw red rectangles or arrows around: StatCard values, the DataTable rows with different status badges
- Highlight the sidebar navigation with "Dashboard" active/in selected state
- Highlight the overall positive metrics (total processed, approval rate if available)

**Recommended crop/annotation:**
- Full-page screenshot (1280×1024 or wider)
- Add a title annotation: "Dashboard — Refund Request Overview"
- Number each StatCard 1–4 with callout boxes
- Add a shaded overlay on the DataTable header to show sortable columns

---

## 2. Policies Page

| Field | Value |
|---|---|
| **Page** | Policies |
| **URL** | `http://localhost:5173/policies` |
| **Purpose** | Policy document management and pipeline status |

**What to show:**
- PolicyCard components listing uploaded policy documents
- Each card showing: policy title, category badge, version, effective date, status badge
- PipelineStatus indicator for each policy (processing stages: uploaded → chunked → embedded → active)
- ActionToolbar with buttons (Upload New, Refresh, Filter by category)
- Upload dialog/modal (if triggered)

**What to highlight:**
- A single PolicyCard with all its metadata fields called out
- The PipelineStatus progress indicator (e.g., "3 of 4 stages complete")
- The "Upload New Policy" button in the ActionToolbar
- A policy card in "Active" status vs one in "Processing" status

**Recommended crop/annotation:**
- Crop to show 2–3 PolicyCards in a row
- Callout lines connecting labels to each element on one card
- Add a "Pipeline Stages" legend box in the corner

---

## 3. Knowledge Base

| Field | Value |
|---|---|
| **Page** | Knowledge Base |
| **URL** | `http://localhost:5173/knowledge` |
| **Purpose** | Browse all policy chunks in the vector database |

**What to show:**
- The chunk list display showing individual policy chunks
- Each chunk entry showing: chunk text (truncated), source policy title, page number, section title, chunk index
- Search/filter controls (search by text, filter by policy document)
- Pagination controls at the bottom

**What to highlight:**
- The chunk text preview with its truncation
- The metadata tags (source policy, page number, section)
- The search bar at the top
- The total chunk count statistic

**Recommended crop/annotation:**
- Medium-width screenshot showing the list view
- Annotate the metadata section of one chunk with a bracket
- Blur or truncate any sensitive or boilerplate text if needed
- Show "X chunks found" annotation on the search bar

---

## 4. Embeddings

| Field | Value |
|---|---|
| **Page** | Embeddings |
| **URL** | `http://localhost:5173/embeddings` |
| **Purpose** | Monitor embedding generation status and trigger re-embedding |

**What to show:**
- The embedding generation dashboard
- List of policy documents with their embedding status (pending, processing, completed, failed)
- "Generate Embeddings" or "Re-embed All" button
- Progress indicators for documents currently being embedded
- Statistics: total chunks, total embeddings, last embedding timestamp

**What to highlight:**
- A document with "completed" status (green checkmark)
- A document with "pending" or "processing" status (spinner or yellow indicator)
- The trigger button for generating embeddings
- The statistics summary section

**Recommended crop/annotation:**
- Full-page or medium screenshot
- Add green checkmark annotation for completed items
- Add a "Click here to generate" arrow annotation on the trigger button
- Include a tooltip-style note explaining what embedding does (converts text → vectors)

---

## 5. Retrieval (Semantic Search)

| Field | Value |
|---|---|
| **Page** | Retrieval |
| **URL** | `http://localhost:5173/retrieval` |
| **Purpose** | Demonstrate semantic search capabilities |

**What to show:**
- The search interface with a query already entered (e.g., "cancellation refund policy for involuntary cancellations")
- Search results ranked by similarity score
- Each result showing: chunk text, similarity score (percentage or decimal), source policy, page number
- A highlighted or expanded result showing the full chunk text
- The search duration/response time indicator

**What to highlight:**
- The similarity score for the top result (e.g., "92.4% match")
- The query input field with the example query
- The difference in scores between the top result and lower results
- Policy source attribution for each result

**Recommended crop/annotation:**
- Full-width screenshot showing query + results
- Annotate the similarity scores with colored badges (green for >80%, yellow for 60–80%, gray for <60%)
- Add a "Semantic Search" title annotation
- Show an arrow from query to top result to illustrate the retrieval flow

---

## 6. Eligibility Assessment

| Field | Value |
|---|---|
| **Page** | Eligibility Assessment |
| **URL** | `http://localhost:5173/eligibility` (with refund ID selected, e.g., `?id=1`) |
| **Purpose** | Show the AI assessment result — the core feature |

**What to show:**
- The assessment input area with refund ID field (populated with example ID)
- The assessment results panel displaying:
  - **Confidence Meter**: Visual gauge (low/medium/high) with percentage
  - **Eligibility Verdict**: Eligible / Ineligible / Manual Review
  - **Reasoning Steps**: Numbered list of reasoning steps from the LLM
  - **Policy References**: Cited policy sections with direct quotes
  - **Missing Information**: Any data gaps identified by the AI
  - **Next Action**: Recommended next step
- The "Run Assessment" button

**What to highlight:**
- The confidence meter with its current value (e.g., 85% — High)
- The eligibility verdict badge (green for eligible, red for ineligible, yellow for manual review)
- The numbered reasoning steps with expandable details
- Each policy reference with a clickable link or expandable quote
- The "New Assessment" or "Run Again" button after results are displayed

**Recommended crop/annotation:**
- Split screenshot into two sections: input (top) and results (bottom)
- Add colored border around the confidence meter matching its level
- Annotate reasoning steps with "Step 1", "Step 2" labels
- Draw connecting lines from policy references in reasoning to the cited policy text
- Add a "RAG Pipeline: Retrieval → Augmentation → Generation" flow diagram in a corner overlay

---

## 7. Swagger API Documentation

| Field | Value |
|---|---|
| **Page** | Swagger UI |
| **URL** | `http://localhost:8000/docs` |
| **Purpose** | Show auto-generated API documentation |

**What to show:**
- The full Swagger UI page with the list of API endpoints grouped by tag
- Expanded view of one endpoint (e.g., `POST /api/v1/eligibility/assess`)
- The request schema and response schema for the expanded endpoint
- The "Try it out" button and example curl command
- The server URL and any global parameters

**What to highlight:**
- The endpoint tags sidebar (Eligibility, Policies, Refunds, Retrieval, etc.)
- The expanded endpoint with its schema details
- The "Try it out" / "Execute" buttons
- Response status codes and example values

**Recommended crop/annotation:**
- Full-page screenshot showing the left sidebar and one expanded endpoint
- Blur or redact any real data in example responses
- Add a "FastAPI generates this automatically from Pydantic schemas" callout
- Highlight the `/api/v1/eligibility/assess` endpoint as the core feature

---

## 8. Docker Services

| Field | Value |
|---|---|
| **Page** | Terminal output |
| **Command** | `docker compose ps` and `docker compose logs` |
| **Purpose** | Show the running containerized architecture |

### Screenshot 8a: `docker compose ps`

**What to show:**
- The output of `docker compose ps` showing three services: `aeroassist-ollama`, `aeroassist-backend`, `aeroassist-frontend`
- Each service showing: container ID, image, command, created date, status (Up), ports

**What to highlight:**
- The "Up" status for all three services (green)
- The port mappings (ollama internal, backend :8000, frontend :80)
- The dependency order (frontend → backend → ollama)

**Recommended crop/annotation:**
- Crop to just the table output
- Add green checkmarks next to each "Up" status
- Add a title: "Docker Compose — 3 Services Running"

### Screenshot 8b: `docker compose logs`

**What to show:**
- The last 10–15 lines of `docker compose logs` showing:
  - Backend startup messages (uvicorn, routes loaded, database initialized)
  - Frontend Nginx startup
  - Ollama model loaded message
  - A health check passing log line

**What to highlight:**
- The "Application startup complete" or "Uvicorn running on" line for backend
- The health check pass messages
- Any startup duration timestamps

**Recommended crop/annotation:**
- Crop to show the startup sequence in chronological order
- Annotate each service's log lines with colored brackets (blue = backend, green = frontend, orange = ollama)
- Add a "Startup Sequence" timeline arrow on the side

---

## Screenshot Capture Checklist

| # | Screenshot | Priority | Captured? |
|---|---|---|---|
| 1 | Dashboard | P0 — Must-have | ☐ |
| 2 | Policies | P0 — Must-have | ☐ |
| 3 | Knowledge Base | P1 — Important | ☐ |
| 4 | Embeddings | P1 — Important | ☐ |
| 5 | Retrieval | P0 — Must-have | ☐ |
| 6 | Eligibility Assessment | P0 — Must-have | ☐ |
| 7 | Swagger API Docs | P1 — Important | ☐ |
| 8a | Docker `ps` | P2 — Nice-to-have | ☐ |
| 8b | Docker `logs` | P2 — Nice-to-have | ☐ |

## Image Storage Convention

Save screenshots in this directory with the following naming convention:

```
docs/images/screenshot-{page}-{variant}.png
```

Examples:
- `docs/images/screenshot-dashboard-overview.png`
- `docs/images/screenshot-eligibility-assessment.png`
- `docs/images/screenshot-retrieval-search-results.png`
- `docs/images/screenshot-docker-ps.png`

## Usage in Documentation

Screenshots are referenced in markdown using relative paths:

```markdown
![Dashboard Overview](../images/screenshot-dashboard-overview.png)
```
