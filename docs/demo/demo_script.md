# Demo Script — Sarah Johnson Refund Scenario

**Total duration**: ~5 minutes
**Scenario**: Sarah Johnson, passenger PAX-SJ-2025-0001, cancelled her flight MAA→LHR due to a family medical emergency and is requesting a refund. We'll use the AeroAssist AI platform to assess her eligibility.

**Test data prerequisites**:
- Refund request ID: `1` (Sarah Johnson, voluntary cancellation, medical reason)
- At least 3 policy documents ingested, chunked, and embedded in ChromaDB
- Ollama running with `llama3.2:1b` and `nomic-embed-text` models loaded

---

## 0. Setup (Pre-Demo)

**Duration**: N/A (do before presenting)

**Narrator** (to self/assistant):
> Make sure everything is running before the audience joins.

**Checklist**:
- [ ] Backend running: `curl http://localhost:8000/health` → `{"status": "healthy"}`
- [ ] Frontend running: open `http://localhost:5173` → Dashboard loads
- [ ] Ollama running: `docker compose ps` shows `aeroassist-ollama` as `Up`
- [ ] Test data seeded: refund ID 1 exists with passenger "Sarah Johnson"
- [ ] Policies ingested: at least 3 policies in "Active" status
- [ ] Embeddings generated: chunks visible in Knowledge Base
- [ ] Browser window ready at `http://localhost:5173`

---

## 1. Dashboard Overview (30 seconds)

**Narrator**:
> "Welcome. This is the AeroAssist AI platform — an AI-powered system that automates airline refund eligibility assessment. Let me show you what it does.
>
> We start on the Dashboard, which gives us a real-time snapshot of all refund requests in the system."

**On screen**: `http://localhost:5173/dashboard`

**What to do**:
1. Ensure you're on the `/dashboard` page
2. Hover over the StatCards one by one as you name them

**What to highlight**:
- **StatCards**: Total Refunds, Pending Assessments, Approved, Rejected
- **DataTable**: Recent refund requests sorted by date
- **Status badges**: Green = Approved, Red = Rejected, Yellow = Under Review
- **Sidebar**: Navigation showing all available modules

**Expected screen output**:
```
┌──────────────────────────────────────────────────┐
│  [Logo]  AeroAssist AI            [User Avatar]  │
│                                                   │
│  ┌──────────┬──────────┬──────────┬──────────┐   │
│  │ 📊 Total │ ⏳ Pending │ ✅ Approved│ ❌ Reject │   │
│  │   47     │    12    │    28    │    7     │   │
│  └──────────┴──────────┴──────────┴──────────┘   │
│                                                   │
│  ┌──────────────────────────────────────────┐     │
│  │ Recent Refund Requests              [+ New] │   │
│  │ ID │ Passenger  │ Status     │ Amount │ │   │
│  │ 1  │ S. Johnson │ Under Rev. │ $420  │ │   │
│  │ 2  │ J. Smith   │ Approved   │ $230  │ │   │
│  │ 3  │ P. Kumar   │ Rejected   │ $150  │ │   │
│  └──────────────────────────────────────────┘     │
└──────────────────────────────────────────────────┘
```

**Narrator cue**: "Let's drill into Sarah Johnson's refund request — ID number 1."

**Mouse action**: Click "Eligibility" in the sidebar navigation.

---

## 2. Eligibility Assessment (90 seconds)

**Narrator**:
> "This is the heart of the platform. We enter the refund request ID and the AI assesses eligibility in seconds, using our RAG pipeline to search policy documents and generate a structured assessment."

**On screen**: `http://localhost:5173/eligibility`

**What to do**:

1. **Enter Refund ID**: Type `1` into the "Refund Request ID" input field
2. **Click "Assess"**: Click the primary "Run Assessment" button
3. **Wait for result**: The AI spinner should appear for 3–5 seconds while the pipeline runs

**Expected screen output** (after assessment completes):

```
┌──────────────────────────────────────────────────┐
│  Eligibility Assessment                          │
│                                                   │
│  Refund Request ID: [ 1 ]  [▶ Run Assessment]    │
│                                                   │
│  ┌──────────────────────────────────────────┐     │
│  │  Result                                   │     │
│  │                                           │     │
│  │  ┌──────┐                                 │     │
│  │  │  85% │  Confidence: HIGH              │     │
│  │  │ HIGH │                                 │     │
│  │  └──────┘                                 │     │
│  │                                           │     │
│  │  ✅ ELIGIBLE                              │     │
│  │                                           │     │
│  │  Reasoning:                               │     │
│  │  1. Medical emergencies qualify under     │     │
│  │     Policy REF-2024-001, Section 3.2      │     │
│  │  2. Cancellation occurred within 14 days  │     │
│  │     of departure, per policy terms        │     │
│  │  3. Supporting documentation verified     │     │
│  │                                           │     │
│  │  Policy References:                        │     │
│  │  📄 REF-2024-001 - Medical Cancellation   │     │
│  │     "Passengers may qualify for full       │     │
│  │      refund in case of medical emergency"  │     │
│  │  📄 REF-2024-003 - Refund Processing      │     │
│  │                                           │     │
│  │  Missing Information: None                │     │
│  │  Next Action: Process refund payment      │     │
│  └──────────────────────────────────────────┘     │
└──────────────────────────────────────────────────┘
```

**What to highlight** (as results appear):
- **Confidence meter**: The gauge fill animating to 85%
- **Eligibility badge**: Green "ELIGIBLE" badge
- **Reasoning steps**: Numbered list of 3–4 reasoning points
- **Policy references**: Cards showing cited policy sections with quoted text
- **Next action**: The recommended next step

**Narrator cue** (while results populate):
> "The AI retrieved three relevant policy documents from our vector database, constructed a prompt with Sarah's refund context, and generated this assessment — eligible, 85% confidence, with clear reasoning and cited policy references. No missing information, so the next action is to process the refund."

**Mouse action**: Click "Policies" in the sidebar.

---

## 3. Policy Management (60 seconds)

**Narrator**:
> "Behind every assessment is a set of policy documents. Let's look at how policies are managed."

**On screen**: `http://localhost:5173/policies`

**What to do**:

1. **Show policy cards**: Point to each card
2. **Highlight pipeline status**: Hover over the pipeline status indicator on one card
3. **Show upload**: Click "Upload New" to show the dialog (don't actually upload — just show the form)
4. **Cancel the dialog**: Press Escape or click Cancel

**Expected screen output**:

```
┌──────────────────────────────────────────────────┐
│  Policy Documents              [+ Upload New]    │
│                                                   │
│  ┌─────────────────┐ ┌─────────────────┐         │
│  │ Medical Cancel. │ │ Baggage Policy  │         │
│  │ REF-2024-001    │ │ BAG-2024-002    │         │
│  │ v1.2            │ │ v2.0            │         │
│  │ 📅 2024-01-15   │ │ 📅 2024-03-01   │         │
│  │ 🟢 Active       │ │ 🟢 Active       │         │
│  │ [████████] 4/4  │ │ [██████░░] 3/4  │         │
│  └─────────────────┘ └─────────────────┘         │
│  ┌─────────────────┐ ┌─────────────────┐         │
│  │ Refund Process. │ │ Cancellation    │         │
│  │ REF-2024-003    │ │ CAN-2024-004    │         │
│  │ v1.0            │ │ v1.5            │         │
│  │ 📅 2024-02-10   │ │ 📅 2024-01-20   │         │
│  │ 🟡 Processing   │ │ 🟢 Active       │         │
│  │ [██░░░░░░] 1/4  │ │ [████████] 4/4  │         │
│  └─────────────────┘ └─────────────────┘         │
└──────────────────────────────────────────────────┘
```

**What to highlight**:
- **PipelineStatus**: The progress bar showing 4 stages: Uploaded → Parsed → Chunked → Embedded
  - Full bar (4/4) = ready for search
  - Partial bar (1/4) = still processing
- **Category badges**: Different colored badges for Refund, Baggage, Cancellation
- **Status badges**: Active / Inactive / Processing
- **Upload dialog**: Shows the form with fields for title, category, file upload

**Narrator cue**:
> "When a new policy is uploaded, it goes through a four-stage pipeline: uploaded, parsed into text, chunked into sections, and embedded into our vector database. Only fully processed policies — those that have reached stage 4 — are used in AI assessments. The pipeline status is visible on each card."

**Mouse action**: Click "Retrieval" in the sidebar.

---

## 4. Semantic Retrieval (60 seconds)

**Narrator**:
> "The system's knowledge isn't just keyword search — it's semantic. Let me show you what that means."

**On screen**: `http://localhost:5173/retrieval`

**What to do**:

1. **Type a natural language query**: Enter `"What is the refund policy for medical emergencies?"` into the search bar
2. **Click Search**: Click the search button
3. **Review results**: Point to the similarity scores

**Expected screen output**:

```
┌──────────────────────────────────────────────────┐
│  Semantic Search                                  │
│                                                   │
│  [What is the refund policy for medical       ]  │
│  [emergencies?                               🔍] │
│                                                   │
│  Results (3 found in 0.34s)                       │
│                                                   │
│  ┌──────────────────────────────────────────┐     │
│  │ 92.4% match                              │     │
│  │ "Passengers may qualify for a full       │     │
│  │  refund of the base fare and taxes in    │     │
│  │  case of a medical emergency..."         │     │
│  │ 📄 REF-2024-001 · §3.2 · p.4            │     │
│  └──────────────────────────────────────────┘     │
│  ┌──────────────────────────────────────────┐     │
│  │ 78.1% match                              │     │
│  │ "Documentation requirements for medical  │     │
│  │  refund claims include a medical..."     │     │
│  │ 📄 REF-2024-001 · §4.1 · p.6            │     │
│  └──────────────────────────────────────────┘     │
│  ┌──────────────────────────────────────────┐     │
│  │ 45.3% match                              │     │
│  │ "Baggage allowance for international     │     │
│  │  flights is 2 pieces at 23kg each..."    │     │
│  │ 📄 BAG-2024-002 · §1.0 · p.2            │     │
│  └──────────────────────────────────────────┘     │
└──────────────────────────────────────────────────┘
```

**What to highlight**:
- **Similarity scores**: The percentage next to each result (92.4%, 78.1%, 45.3%)
- **Relevance ranking**: The most relevant result at the top
- **Score dropoff**: Point out that the third result (45%) is clearly less relevant — it's about baggage, not refunds
- **Source attribution**: Each result shows the policy code, section, and page number
- **Response time**: 0.34 seconds for semantic search across the entire knowledge base

**Narrator cue**:
> "Notice how the system understood the intent — 'medical emergencies' — even though the exact phrase might not appear in every document. The top result at 92% is exactly the policy we need. The third result at 45% is about baggage — semantically related to 'policies' but not relevant to refunds. This is the power of vector search over keyword search."

**Mouse action**: Click back to "Eligibility" in the sidebar.

---

## 5. AI Assessment Deep Dive (60 seconds)

**Narrator**:
> "Let's go back to Sarah's assessment and look more closely at how the AI arrived at its conclusion."

**On screen**: `http://localhost:5173/eligibility` (result still visible, or re-run)

**What to do**:

1. **If result expired**: Re-enter ID `1` and click "Assess"
2. **Focus on confidence meter**: Click on the confidence meter to show the tooltip or detail view
3. **Expand reasoning**: Click to expand the full reasoning text (if collapsible)
4. **Click a policy reference**: Click on one of the cited policy cards to show the full policy text

**What to highlight**:

**Confidence Meter Detail**:
```
┌──────────────────────────────────┐
│  Confidence Score: 85/100        │
│  Level: HIGH                     │
│                                  │
│  Factors affecting confidence:   │
│  ✅ Complete passenger data      │
│  ✅ Policy match found           │
│  ✅ No conflicting policies      │
│  ✅ Clear cancellation reason    │
│  ⚠️ Supporting docs not verified │
│                                  │
│  ──[████████░░░░░░]──            │
│    0%    50%   85%  100%         │
└──────────────────────────────────┘
```

**Reasoning Steps (expanded)**:
```
1. Medical emergencies qualify under Policy REF-2024-001, Section 3.2
   → The passenger's stated reason is "family medical emergency"
   → Policy REF-2024-001 Section 3.2 explicitly covers this case
   → Full refund of base fare and taxes is applicable

2. Cancellation occurred 14 days before departure
   → Per policy terms, cancellations >7 days qualify for full refund
   → No penalty deduction required

3. Supporting documentation is sufficient
   → Medical certificate provided matches the policy requirements
   → Certificate is dated within the required window
```

**Policy Reference (expanded)**:
```
📄 REF-2024-001 — Medical Cancellation Policy
   Version: 1.2 | Effective: 2024-01-15

   3.2 Medical Emergency Refund
   "Passengers may qualify for a full refund of the base fare
   and taxes in case of a medical emergency affecting the
   passenger or an immediate family member. A medical
   certificate from a licensed physician must be provided
   within 14 days of the cancellation request."
```

**Narrator cue**:
> "The confidence meter shows us not just a number, but the factors that influenced it. All data points are green except for document verification — a manual step that's pending. Each reasoning step references a specific policy section. And when we click a policy reference, we see the exact text the AI used to make its decision. This transparency is critical for compliance and auditability in the airline industry."

**Mouse action**: Click back to Dashboard.

---

## 6. Summary (30 seconds)

**Narrator**:
> "To summarize what you've seen today:
>
> **One**: The Dashboard gives real-time visibility into all refund requests.
>
> **Two**: The AI Eligibility Engine assesses refunds in seconds — not hours — using RAG to retrieve relevant policies, augment prompts, and generate structured, auditable results.
>
> **Three**: Policies are managed with a clear pipeline status showing exactly where each document is in the ingestion process.
>
> **Four**: Semantic search lets agents find policy information using natural language, with relevance scores that show how confident the system is in each result.
>
> **Five**: Every AI assessment is transparent — confidence factors, reasoning steps, and cited policy text are all visible and clickable.
>
> The result is faster refund processing, consistent policy application, and full auditability. Thank you."

**On screen**: `http://localhost:5173/dashboard`

**What to do**:
- Gesture broadly at the screen during the summary
- End with the Dashboard visible as a "home base"

**Expected audience reaction**: Questions about the RAG pipeline, AI confidence calibration, and integration with existing airline systems.

---

## Appendix: Troubleshooting During Demo

| Issue | Recovery |
|---|---|
| Ollama not responding | `docker compose restart ollama` (30s) |
| Backend health check failing | Check `docker compose logs backend` for errors |
| Refund ID 1 not found | Re-run seed script: `python scripts/seed_demo_data.py` |
| No policies visible | Upload a test PDF via Policies page |
| Assessment returns empty | Check ChromaDB has embeddings: visit `/embeddings` and trigger re-embed |
| Frontend shows blank page | Clear browser cache, hard refresh (Ctrl+Shift+R) |
| Network timeout | Ensure Docker network `aeroassist-net` exists |
| CORS errors | Check `CORS_ORIGINS` in `.env` includes `http://localhost:5173` |
