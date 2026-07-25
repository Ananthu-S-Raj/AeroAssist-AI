const API_BASE_URL = "http://127.0.0.1:8000/api/v1";

const refundForm = document.getElementById("refundForm");
const loadCaseStudyButton = document.getElementById("loadCaseStudy");
const loadDashboardButton = document.getElementById("loadDashboard");
const statusBadge = document.getElementById("statusBadge");
const assignedTeam = document.getElementById("assignedTeam");
const currentOwner = document.getElementById("currentOwner");
const policyOutcome = document.getElementById("policyOutcome");
const nextAction = document.getElementById("nextAction");
const missingInfo = document.getElementById("missingInfo");
const requiredDocs = document.getElementById("requiredDocs");
const aiSummary = document.getElementById("aiSummary");
const advisoryDisclaimer = document.getElementById("advisoryDisclaimer");
const validationIssues = document.getElementById("validationIssues");
const rationaleCategories = document.getElementById("rationaleCategories");
const policyId = document.getElementById("policyId");
const policyName = document.getElementById("policyName");
const policySource = document.getElementById("policySource");
const policyReference = document.getElementById("policyReference");
const reminderSubject = document.getElementById("reminderSubject");
const reminderMessage = document.getElementById("reminderMessage");
const auditTrail = document.getElementById("auditTrail");
const metricTotal = document.getElementById("metricTotal");
const metricIncomplete = document.getElementById("metricIncomplete");
const metricReady = document.getElementById("metricReady");
const metricManual = document.getElementById("metricManual");
const metricNotEligible = document.getElementById("metricNotEligible");
const queueBreakdown = document.getElementById("queueBreakdown");
const statusBreakdown = document.getElementById("statusBreakdown");
const trackedCases = document.getElementById("trackedCases");

function normalizeList(value) {
  return value
    .split("\n")
    .map((item) => item.trim())
    .filter(Boolean);
}

function buildPayload(formData) {
  return {
    request_id: formData.get("request_id"),
    pnr: formData.get("pnr"),
    ticket_number: formData.get("ticket_number"),
    passenger: {
      first_name: formData.get("first_name"),
      last_name: formData.get("last_name"),
      email: formData.get("email"),
      loyalty_id: formData.get("loyalty_id") || null,
    },
    flight: {
      origin: formData.get("origin").toUpperCase(),
      destination: formData.get("destination").toUpperCase(),
      departure_date: formData.get("departure_date"),
      flight_number: formData.get("flight_number"),
      cabin_class: formData.get("cabin_class"),
    },
    cancellation_type: formData.get("cancellation_type"),
    reason_for_refund: formData.get("reason_for_refund"),
    original_payment_method: formData.get("original_payment_method") || null,
    supporting_documents: normalizeList(formData.get("supporting_documents") || ""),
    current_status: formData.get("current_status"),
    assigned_team_override: formData.get("assigned_team_override") || null,
  };
}

function createItem(text) {
  const li = document.createElement("li");
  li.textContent = text;
  return li;
}

function renderList(element, items, fallbackText) {
  element.innerHTML = "";

  if (!items || items.length === 0) {
    element.appendChild(createItem(fallbackText));
    return;
  }

  items.forEach((item) => element.appendChild(createItem(item)));
}

function renderValidationIssues(items) {
  validationIssues.innerHTML = "";
  if (!items || items.length === 0) {
    validationIssues.appendChild(createItem("No validation issues"));
    return;
  }

  items.forEach((item) => {
    validationIssues.appendChild(
      createItem(`${item.severity.toUpperCase()} | ${item.category} | ${item.field_name}: ${item.message}`)
    );
  });
}

function renderAuditTrail(items) {
  auditTrail.innerHTML = "";
  if (!items || items.length === 0) {
    auditTrail.appendChild(createItem("No audit events"));
    return;
  }

  items.forEach((item) => {
    auditTrail.appendChild(
      createItem(`${item.event_timestamp} | ${item.actor} | ${item.event_type} | ${item.detail}`)
    );
  });
}

function renderAssessment(data) {
  statusBadge.textContent = data.status.replaceAll("_", " ");
  statusBadge.className = `status-badge ${data.status}`;
  assignedTeam.textContent = data.assigned_team;
  currentOwner.textContent = data.current_owner;
  policyOutcome.textContent = data.policy_outcome;
  nextAction.textContent = data.recommended_next_action;
  aiSummary.textContent = data.ai_readiness_summary;
  advisoryDisclaimer.textContent = data.advisory_disclaimer;

  policyId.textContent = data.policy_reference.policy_id;
  policyName.textContent = data.policy_reference.policy_name;
  policySource.textContent = data.policy_reference.source_type;
  policyReference.textContent = data.policy_reference.source_reference;
  reminderSubject.textContent = data.reminder_draft.subject;
  reminderMessage.textContent = data.reminder_draft.message;

  renderList(missingInfo, data.missing_information, "No missing information");
  renderList(requiredDocs, data.required_documents, "No required documents");
  renderList(rationaleCategories, data.rationale_categories, "No rationale categories");
  renderValidationIssues(data.validation_issues);
  renderAuditTrail(data.audit_events);
}

function renderBreakdown(element, values, emptyText) {
  const entries = Object.entries(values || {});
  renderList(
    element,
    entries.map(([key, value]) => `${key}: ${value}`),
    emptyText
  );
}

function renderTrackedCases(cases) {
  trackedCases.innerHTML = "";
  if (!cases || cases.length === 0) {
    trackedCases.appendChild(createItem("No tracked cases"));
    return;
  }

  cases.forEach((item) => {
    trackedCases.appendChild(
      createItem(`${item.request_id} | ${item.status} | ${item.assigned_team} | ${item.policy_outcome}`)
    );
  });
}

function renderDashboard(data) {
  metricTotal.textContent = data.metrics.total_cases;
  metricIncomplete.textContent = data.metrics.incomplete_cases;
  metricReady.textContent = data.metrics.review_ready_cases;
  metricManual.textContent = data.metrics.manual_review_cases;
  metricNotEligible.textContent = data.metrics.not_eligible_cases;
  renderBreakdown(queueBreakdown, data.metrics.assigned_queue_breakdown, "No queue data");
  renderBreakdown(statusBreakdown, data.metrics.status_breakdown, "No status data");
  renderTrackedCases(data.requests);
}

async function fetchDashboard() {
  const response = await fetch(`${API_BASE_URL}/refund-dashboard`);
  if (!response.ok) {
    throw new Error("Unable to load refund dashboard.");
  }
  const data = await response.json();
  renderDashboard(data);
}

async function assessRefundEligibility(event) {
  event.preventDefault();
  statusBadge.textContent = "Assessing...";
  statusBadge.className = "status-badge neutral";

  try {
    const formData = new FormData(refundForm);
    const payload = buildPayload(formData);

    const response = await fetch(`${API_BASE_URL}/refund-requests`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      throw new Error("Eligibility assessment request failed.");
    }

    const data = await response.json();
    renderAssessment(data);
    await fetchDashboard();
  } catch (error) {
    statusBadge.textContent = "API unavailable";
    statusBadge.className = "status-badge not_eligible";
    aiSummary.textContent = "The frontend could not reach the backend API. Start the FastAPI server and retry the assessment.";
    renderList(missingInfo, ["Backend connection"], "Backend connection");
    renderList(requiredDocs, ["API response required"], "API response required");
    renderValidationIssues([{ severity: "error", category: "system", field_name: "api", message: error.message }]);
    renderAuditTrail([]);
    assignedTeam.textContent = "System Support";
    currentOwner.textContent = "System Support";
    policyOutcome.textContent = "unavailable";
    nextAction.textContent = error.message;
  }
}

async function loadCaseStudy() {
  statusBadge.textContent = "Loading demo...";
  statusBadge.className = "status-badge neutral";

  try {
    const response = await fetch(`${API_BASE_URL}/demo/case-study`);

    if (!response.ok) {
      throw new Error("Unable to load demo case study.");
    }

    const data = await response.json();
    renderAssessment(data);
    await fetchDashboard();
  } catch (error) {
    statusBadge.textContent = "Demo unavailable";
    statusBadge.className = "status-badge not_eligible";
    aiSummary.textContent = "The demo case study could not be loaded from the API. Verify that the backend is running.";
    nextAction.textContent = error.message;
  }
}

refundForm.addEventListener("submit", assessRefundEligibility);
loadCaseStudyButton.addEventListener("click", loadCaseStudy);
loadDashboardButton.addEventListener("click", fetchDashboard);
window.addEventListener("load", fetchDashboard);
