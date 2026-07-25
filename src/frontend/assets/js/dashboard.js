import {
  assignTrackingHref,
  buildTimelineItems,
  formatDate,
  getRefund,
  hideMessage,
  listRefunds,
  renderIssues,
  renderTimeline,
  setLoading,
  showMessage,
  statusClassName,
  validateRefund,
} from "./api.js";

const refundListElement = document.getElementById("refundList");
const dashboardMessage = document.getElementById("dashboardMessage");
const dashboardLoading = document.getElementById("dashboardLoading");
const refundSearchInput = document.getElementById("refundSearchInput");
const refreshDashboardBtn = document.getElementById("refreshDashboardBtn");
const validateRefundBtn = document.getElementById("validateRefundBtn");
const openTrackingLink = document.getElementById("openTrackingLink");
const detailEmptyState = document.getElementById("detailEmptyState");
const detailContent = document.getElementById("detailContent");
const aiSummaryEmptyState = document.getElementById("aiSummaryEmptyState");
const aiSummaryContent = document.getElementById("aiSummaryContent");
const statusTimeline = document.getElementById("statusTimeline");
const timelineEmptyState = document.getElementById("timelineEmptyState");
const recentActivity = document.getElementById("recentActivity");
const activityEmptyState = document.getElementById("activityEmptyState");

let refunds = [];
let selectedRefundId = null;

function setMetric(id, value) {
  const element = document.getElementById(id);
  if (element) {
    element.textContent = value;
  }
}

function formatCurrency(amount, currency = "INR") {
  if (amount === null || amount === undefined || Number.isNaN(Number(amount))) {
    return "-";
  }

  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency,
    maximumFractionDigits: 2,
  }).format(Number(amount));
}

function buildFallbackSummary(refund) {
  const policyUsed = refund.ai_assessment?.policy_used || "FR-203";
  const reason = refund.comments || refund.validation_result?.eligibility_summary || refund.readiness_state || "standard airline policy";
  const finalRefund = formatCurrency(refund.refund_calculation?.final_refund, refund.refund_calculation?.currency || "INR");
  return `Policy ${policyUsed} was used for this refund case. The request is currently in ${refund.readiness_state}. Latest context: ${reason}. Final refund as per backend calculation is ${finalRefund}.`;
}

function buildAssignmentText(refund) {
  return String(refund.readiness_state || "")
    .toLowerCase()
    .includes("ready")
    ? "Assigned to Refund Operations Desk"
    : "Assigned to Intake Resolution Desk";
}

function updateMetrics(items) {
  setMetric("metricTotal", items.length);
  setMetric(
    "metricReady",
    items.filter((item) => String(item.readiness_state).toLowerCase().includes("ready")).length,
  );
  setMetric(
    "metricIncomplete",
    items.filter((item) => String(item.readiness_state).toLowerCase().includes("incomplete")).length,
  );
  setMetric("metricAiMode", items[0]?.validation_result?.ai_mode || "Mock");

  const totalRefundValue = items.reduce((total, item) => total + Number(item.refund_calculation?.final_refund || 0), 0);
  const averageRefund = items.length ? totalRefundValue / items.length : 0;
  const highestRefund = items.length ? Math.max(...items.map((item) => Number(item.refund_calculation?.final_refund || 0))) : 0;
  const pendingRefunds = items.filter((item) => String(item.status).toUpperCase() === "PENDING");
  const pendingRefundValue = pendingRefunds.reduce((total, item) => total + Number(item.refund_calculation?.final_refund || 0), 0);
  const todaysRefunds = items.filter((item) => new Date(item.created_at).toDateString() === new Date().toDateString());
  const todaysRefundAmount = todaysRefunds.reduce((total, item) => total + Number(item.refund_calculation?.final_refund || 0), 0);

  setMetric("metricTotalRefundValue", `₹${totalRefundValue.toFixed(2)}`);
  setMetric("metricAverageRefund", `₹${averageRefund.toFixed(2)}`);
  setMetric("metricHighestRefund", `₹${highestRefund.toFixed(2)}`);
  setMetric("metricPendingRefundValue", `₹${pendingRefundValue.toFixed(2)}`);
  setMetric("metricTodaysRefundAmount", `₹${todaysRefundAmount.toFixed(2)}`);
}

function renderRefundList(items) {
  if (!items.length) {
    refundListElement.innerHTML = `
      <tr>
        <td colspan="5">
          <div class="empty-state"><strong>No refunds found</strong>No refund cases are available for the current search.</div>
        </td>
      </tr>
    `;
    return;
  }

  refundListElement.innerHTML = items
    .map(
      (item) => `
        <tr class="${item.id === selectedRefundId ? "is-selected" : ""}" data-refund-id="${item.id}">
          <td>
            <div class="refund-row-meta">
              <strong>${item.passenger_name}</strong>
              <span class="refund-row-request">${item.pnr || "PNR unavailable"}</span>
            </div>
          </td>
          <td>${item.request_id}</td>
          <td><span class="refund-row-route">${item.route_origin} → ${item.route_destination}</span></td>
          <td><span class="status-badge ${statusClassName(item.readiness_state)}">${item.readiness_state}</span></td>
          <td><span class="refund-row-updated">${formatDate(item.updated_at || item.created_at)}</span></td>
        </tr>
      `,
    )
    .join("");

  refundListElement.querySelectorAll("[data-refund-id]").forEach((row) => {
    row.addEventListener("click", () => {
      const refundId = Number(row.dataset.refundId);
      selectedRefundId = refundId;
      renderRefundList(filterRefunds(refundSearchInput.value));
      loadRefundDetail(refundId);
    });
  });
}

function renderRecentActivity(refund) {
  if (!recentActivity || !activityEmptyState) {
    return;
  }

  const summaryText = refund.ai_assessment?.summary || buildFallbackSummary(refund);

  activityEmptyState.classList.add("hidden");
  recentActivity.classList.remove("hidden");
  recentActivity.innerHTML = [
    {
      title: "Case Created",
      text: `Request ${refund.request_id} was created for ${refund.passenger_name}.`,
    },
    {
      title: "Readiness Status",
      text: `Current readiness is ${refund.readiness_state}.`,
    },
    {
      title: "Assignment",
      text: `${buildAssignmentText(refund)}.`,
    },
    {
      title: "AI Refund Assessment",
      text: summaryText,
    },
  ]
    .map(
      (item) => `
        <article class="activity-item">
          <strong>${item.title}</strong>
          <p>${item.text}</p>
        </article>
      `,
    )
    .join("");
}

function populateDetail(refund) {
  detailEmptyState.classList.add("hidden");
  detailContent.classList.remove("hidden");
  validateRefundBtn.disabled = false;
  assignTrackingHref(openTrackingLink, refund.id);

  const aiSummaryText = refund.ai_assessment?.summary || buildFallbackSummary(refund);

  document.getElementById("detailPassengerName").textContent = refund.passenger_name;
  document.getElementById("detailRequestMeta").textContent = `${refund.request_id} • Updated ${formatDate(refund.updated_at || refund.created_at)}`;

  const statusBadge = document.getElementById("detailStatusBadge");
  statusBadge.textContent = refund.status;
  statusBadge.className = `status-badge ${statusClassName(refund.status)}`;

  document.getElementById("detailEmail").textContent = refund.email || "Passenger email not available";
  document.getElementById("detailPnr").textContent = refund.pnr || "PNR unavailable";
  document.getElementById("detailTicket").textContent = refund.ticket_number || "Ticket number unavailable";
  document.getElementById("detailRoute").textContent = refund.route_origin && refund.route_destination ? `${refund.route_origin} → ${refund.route_destination}` : "Route details not available";
  document.getElementById("detailPayment").textContent = refund.payment_method || "Payment method not provided";
  document.getElementById("detailEligibilitySummary").textContent =
    refund.validation_result?.eligibility_summary || aiSummaryText;
  document.getElementById("detailAiSummaryText").textContent = aiSummaryText;

  const aiMode = document.getElementById("detailAiMode");
  aiMode.textContent = `AI Mode: ${refund.validation_result?.ai_mode || "mock"}`;
  aiMode.className = `chip ${statusClassName(refund.readiness_state)}`;

  const readiness = document.getElementById("detailReadiness");
  readiness.textContent = `Readiness: ${refund.readiness_state}`;
  readiness.className = `chip ${statusClassName(refund.readiness_state)}`;

  document.getElementById("detailAssignment").textContent = buildAssignmentText(refund);
  document.getElementById("detailOriginalFare").textContent = formatCurrency(refund.refund_calculation?.original_fare, refund.refund_calculation?.currency || "INR");
  document.getElementById("detailBaseFare").textContent = formatCurrency(refund.refund_calculation?.base_fare, refund.refund_calculation?.currency || "INR");
  document.getElementById("detailTaxes").textContent = formatCurrency(refund.refund_calculation?.taxes, refund.refund_calculation?.currency || "INR");
  document.getElementById("detailPenalty").textContent = formatCurrency(refund.refund_calculation?.penalty_amount, refund.refund_calculation?.currency || "INR");
  document.getElementById("detailProcessingFee").textContent = formatCurrency(refund.refund_calculation?.processing_fee, refund.refund_calculation?.currency || "INR");
  document.getElementById("detailRefundableCharges").textContent = formatCurrency(refund.refund_calculation?.refundable_amount, refund.refund_calculation?.currency || "INR");
  document.getElementById("detailNonRefundableCharges").textContent = formatCurrency(refund.refund_calculation?.non_refundable_amount, refund.refund_calculation?.currency || "INR");
  document.getElementById("detailFinalRefund").textContent = formatCurrency(refund.refund_calculation?.final_refund, refund.refund_calculation?.currency || "INR");
  document.getElementById("detailPolicyApplied").textContent = refund.ai_assessment?.policy_used || refund.refund_calculation?.policy_applied || "-";
  document.getElementById("detailCalculationRationale").textContent = refund.refund_calculation?.policy_applied || "-";

  aiSummaryEmptyState?.classList.add("hidden");
  aiSummaryContent?.classList.remove("hidden");
  timelineEmptyState?.classList.add("hidden");
  statusTimeline?.classList.remove("hidden");

  renderTimeline(statusTimeline, buildTimelineItems(refund));
  renderIssues(document.getElementById("validationIssues"), refund.validation_result);
  renderRecentActivity(refund);
}

async function loadRefundDetail(refundId) {
  try {
    setLoading(dashboardLoading, true, "Loading refund details...");
    hideMessage(dashboardMessage);
    const refund = await getRefund(refundId);
    populateDetail(refund);
  } catch (error) {
    showMessage(dashboardMessage, error.message, "error");
  } finally {
    setLoading(dashboardLoading, false);
  }
}

function filterRefunds(query) {
  const normalized = String(query || "").trim().toLowerCase();
  if (!normalized) {
    return refunds;
  }

  return refunds.filter((item) =>
    [item.passenger_name, item.pnr, item.request_id, item.ticket_number]
      .filter(Boolean)
      .some((value) => String(value).toLowerCase().includes(normalized)),
  );
}

async function loadDashboard() {
  try {
    setLoading(dashboardLoading, true, "Loading refund operations...");
    hideMessage(dashboardMessage);
    const response = await listRefunds();
    refunds = response.items || [];
    updateMetrics(refunds);
    renderRefundList(filterRefunds(refundSearchInput.value));

    if (!selectedRefundId && refunds.length) {
      selectedRefundId = refunds[0].id;
    }

    if (selectedRefundId) {
      await loadRefundDetail(selectedRefundId);
    }
  } catch (error) {
    showMessage(dashboardMessage, error.message, "error");
    refundListElement.innerHTML = `
      <tr>
        <td colspan="5">
          <div class="empty-state"><strong>Unable to load refunds</strong>The refund queue could not be loaded from the API.</div>
        </td>
      </tr>
    `;
  } finally {
    setLoading(dashboardLoading, false);
  }
}

async function handleValidate() {
  if (!selectedRefundId) return;

  try {
    setLoading(dashboardLoading, true, "Validating refund case...");
    hideMessage(dashboardMessage);
    await validateRefund(selectedRefundId);
    showMessage(dashboardMessage, "Refund validated successfully.", "success");
    await loadDashboard();
  } catch (error) {
    showMessage(dashboardMessage, error.message, "error");
  } finally {
    setLoading(dashboardLoading, false);
  }
}

refundSearchInput?.addEventListener("input", () => {
  renderRefundList(filterRefunds(refundSearchInput.value));
});

refreshDashboardBtn?.addEventListener("click", loadDashboard);
validateRefundBtn?.addEventListener("click", handleValidate);

loadDashboard();
