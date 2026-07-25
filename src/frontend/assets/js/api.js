const API_BASE_URL = "http://127.0.0.1:8000/api/v1";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  let body = null;
  try {
    body = await response.json();
  } catch (_error) {
    body = null;
  }

  if (!response.ok || body?.success === false) {
    const message =
      body?.message ||
      body?.detail ||
      `Request failed with status ${response.status}`;
    throw new Error(message);
  }

  return body?.data ?? body;
}

export async function createRefund(payload) {
  return request(`/refunds`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function listRefunds() {
  return request(`/refunds`, {
    method: "GET",
  });
}

export async function getRefund(refundId) {
  return request(`/refunds/${refundId}`, {
    method: "GET",
  });
}

export async function updateRefund(refundId, payload) {
  return request(`/refunds/${refundId}`, {
    method: "PUT",
    body: JSON.stringify(payload),
  });
}

export async function validateRefund(refundId) {
  return request(`/refunds/${refundId}/validate`, {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export function formatDate(value) {
  if (!value) {
    return "Unavailable";
  }

  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return value;
  }

  return new Intl.DateTimeFormat("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(date);
}

export function statusClassName(value) {
  const normalized = String(value || "neutral").toLowerCase();
  if (normalized.includes("ready")) return "ready";
  if (normalized.includes("incomplete") || normalized.includes("manual")) return "incomplete";
  if (normalized.includes("submit")) return "submitted";
  return "neutral";
}

export function buildTimelineItems(refund) {
  return [
    {
      title: "Refund Submitted",
      text: `Case ${refund.request_id} was captured for ${refund.passenger_name}.`,
      time: formatDate(refund.created_at),
    },
    {
      title: "Current Readiness",
      text: `Readiness state is ${refund.readiness_state}. Payment method: ${refund.payment_method || "Not provided"}.`,
      time: formatDate(refund.updated_at || refund.created_at),
    },
    {
      title: "AI Summary",
      text: refund.validation_result?.case_readiness_summary || "Validation is pending.",
      time: formatDate(refund.updated_at || refund.created_at),
    },
  ];
}

export function renderTimeline(container, items) {
  container.innerHTML = items
    .map(
      (item) => `
        <article class="timeline-item">
          <div class="timeline-marker"></div>
          <div class="timeline-card">
            <strong>${item.title}</strong>
            <p>${item.text}</p>
            <span class="subtle-text">${item.time}</span>
          </div>
        </article>
      `,
    )
    .join("");
}

export function renderIssues(container, validationResult) {
  const missingFields = validationResult?.missing_fields || [];
  const issues = validationResult?.validation_issues || [];

  if (!missingFields.length && !issues.length) {
    container.innerHTML = '<div class="empty-state">No validation issues detected for this refund case.</div>';
    return;
  }

  const missingMarkup = missingFields.map(
    (field) => `<article class="issue-item"><strong>Missing Field</strong><p>${field}</p></article>`,
  );
  const issueMarkup = issues.map(
    (issue) => `<article class="issue-item"><strong>${issue.field_name}</strong><p>${issue.message}</p></article>`,
  );

  container.innerHTML = [...missingMarkup, ...issueMarkup].join("");
}

export function showMessage(element, message, type = "success") {
  element.textContent = message;
  element.className = `feedback ${type}`;
}

export function hideMessage(element) {
  element.textContent = "";
  element.className = "feedback hidden";
}

export function setLoading(element, isLoading, message = "Loading...") {
  element.textContent = message;
  element.classList.toggle("hidden", !isLoading);
}

export function assignTrackingHref(anchor, refundId) {
  anchor.href = `./tracking.html?refundId=${refundId}`;
  anchor.classList.remove("disabled-link");
}

export { API_BASE_URL };