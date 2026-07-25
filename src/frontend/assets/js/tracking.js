import {
  buildTimelineItems,
  getRefund,
  hideMessage,
  listRefunds,
  renderIssues,
  renderTimeline,
  setLoading,
  showMessage,
  statusClassName,
  validateRefund,
  formatDate,
} from "./api.js";

const trackingRequestId = document.getElementById("trackingRequestId");
const trackingFetchBtn = document.getElementById("trackingFetchBtn");
const trackingValidateBtn = document.getElementById("trackingValidateBtn");
const loadSarahTrackingBtn = document.getElementById("loadSarahTrackingBtn");
const trackingMessage = document.getElementById("trackingMessage");
const trackingLoading = document.getElementById("trackingLoading");
const trackingEmptyState = document.getElementById("trackingEmptyState");
const trackingContent = document.getElementById("trackingContent");
const trackingAssignmentPanel = document.getElementById("trackingAssignmentPanel");
const trackingAssignmentEmptyState = document.getElementById("trackingAssignmentEmptyState");
const trackingTimeline = document.getElementById("trackingTimeline");
const trackingTimelineEmptyState = document.getElementById("trackingTimelineEmptyState");
const trackingIssues = document.getElementById("trackingIssues");
const trackingIssuesEmptyState = document.getElementById("trackingIssuesEmptyState");

let currentRefundId = null;

function setText(id, value) {
  const element = document.getElementById(id);
  if (element) {
    element.textContent = value;
  }
}

async function resolveRefundIdByRequestId(requestId) {
  const trimmedRequestId = requestId.trim();
  if (!trimmedRequestId) {
    throw new Error("Enter a valid request ID.");
  }

  const response = await listRefunds();
  const refunds = response.items || [];
  const matchedRefund = refunds.find(
    (refund) => String(refund.request_id).toLowerCase() === trimmedRequestId.toLowerCase(),
  );

  if (!matchedRefund) {
    throw new Error(`Refund not found for request ID ${trimmedRequestId}.`);
  }

  return matchedRefund.id;
}

function populateTracking(refund) {
  currentRefundId = refund.id;
  if (trackingValidateBtn) trackingValidateBtn.disabled = false;
  trackingEmptyState?.classList.add("hidden");
  trackingContent?.classList.remove("hidden");

  setText("trackingPassengerName", refund.passenger_name);
  setText("trackingRequestMeta", `${refund.request_id} • ${formatDate(refund.updated_at || refund.created_at)}`);

  const statusBadge = document.getElementById("trackingStatusBadge");
  if (statusBadge) {
    statusBadge.textContent = refund.status;
    statusBadge.className = `status-badge ${statusClassName(refund.status)}`;
  }

  setText("trackingEmail", refund.email || "Passenger email not available");
  setText("trackingPnr", refund.pnr || "PNR unavailable");
  setText("trackingTicket", refund.ticket_number || "Ticket number unavailable");
  setText(
    "trackingRoute",
    refund.route_origin && refund.route_destination ? `${refund.route_origin} → ${refund.route_destination}` : "Route details not available",
  );
  setText("trackingPayment", refund.payment_method || "Payment method not provided");
  setText(
    "trackingEligibilitySummary",
    refund.validation_result?.eligibility_summary || "Eligibility summary will appear after validation.",
  );
  setText(
    "trackingAiSummaryText",
    refund.validation_result?.case_readiness_summary || refund.validation_result?.eligibility_summary || "AI summary unavailable.",
  );

  const aiMode = document.getElementById("trackingAiMode");
  if (aiMode) {
    aiMode.textContent = `AI Mode: ${refund.validation_result?.ai_mode || "mock"}`;
    aiMode.className = `chip ${statusClassName(refund.readiness_state)}`;
  }

  const readiness = document.getElementById("trackingReadiness");
  if (readiness) {
    readiness.textContent = `Readiness: ${refund.readiness_state}`;
    readiness.className = `chip ${statusClassName(refund.readiness_state)}`;
  }

  setText(
    "trackingAssignment",
    refund.passenger_name.includes("Sarah")
      ? "Assigned to Sarah Johnson Recovery Desk"
      : "Assigned to Refund Operations Desk",
  );

  trackingAssignmentEmptyState?.classList.add("hidden");
  trackingAssignmentPanel?.classList.remove("hidden");
  trackingTimelineEmptyState?.classList.add("hidden");
  trackingTimeline?.classList.remove("hidden");
  trackingIssuesEmptyState?.classList.add("hidden");
  trackingIssues?.classList.remove("hidden");

  if (trackingTimeline) {
    renderTimeline(trackingTimeline, buildTimelineItems(refund));
  }
  if (trackingIssues) {
    renderIssues(trackingIssues, refund.validation_result);
  }
}

async function loadRefund() {
  const requestId = trackingRequestId.value;
  if (!requestId.trim()) {
    showMessage(trackingMessage, "Enter a valid request ID.", "error");
    return;
  }

  try {
    setLoading(trackingLoading, true, "Loading refund tracking details...");
    hideMessage(trackingMessage);
    let refundId = requestId;
    if (!/^\d+$/.test(String(requestId).trim())) {
      refundId = await resolveRefundIdByRequestId(requestId);
    }
    const refund = await getRefund(refundId);
    populateTracking(refund);
  } catch (error) {
    showMessage(trackingMessage, error.message, "error");
  } finally {
    setLoading(trackingLoading, false);
  }
}

async function handleValidate() {
  if (!currentRefundId) return;

  try {
    setLoading(trackingLoading, true, "Validating tracked refund...");
    hideMessage(trackingMessage);
    await validateRefund(currentRefundId);
    const refreshed = await getRefund(currentRefundId);
    populateTracking(refreshed);
    showMessage(trackingMessage, "Refund validated successfully.", "success");
  } catch (error) {
    showMessage(trackingMessage, error.message, "error");
  } finally {
    setLoading(trackingLoading, false);
  }
}

function loadSarahScenario() {
  trackingRequestId.value = "REQ-2026-0001";
  showMessage(trackingMessage, "Sarah Johnson scenario loaded with request ID REQ-2026-0001.", "success");
}

trackingFetchBtn?.addEventListener("click", loadRefund);
trackingValidateBtn?.addEventListener("click", handleValidate);
loadSarahTrackingBtn?.addEventListener("click", loadSarahScenario);

const params = new URLSearchParams(window.location.search);
const presetRequestId = params.get("requestId") || params.get("refundId");
if (presetRequestId) {
  trackingRequestId.value = presetRequestId;
  loadRefund();
}
