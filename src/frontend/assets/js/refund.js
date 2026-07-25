import {
  assignTrackingHref,
  createRefund,
  hideMessage,
  setLoading,
  showMessage,
  statusClassName,
} from "./api.js";

const refundForm = document.getElementById("refundForm");
const refundMessage = document.getElementById("refundMessage");
const refundLoading = document.getElementById("refundLoading");
const resultEmptyState = document.getElementById("resultEmptyState");
const resultPanel = document.getElementById("resultPanel");
const loadSarahScenarioBtn = document.getElementById("loadSarahScenarioBtn");
const goToTrackingLink = document.getElementById("goToTrackingLink");
const goToDashboardLink = document.getElementById("goToDashboardLink");

const NUMERIC_FIELDS = [
  "original_ticket_fare",
  "base_fare",
  "airport_taxes",
  "fuel_surcharge",
  "convenience_fee",
  "seat_selection_fee",
  "meal_charges",
  "baggage_charges",
  "insurance_fee",
  "processing_fee",
];

const DATE_FIELDS = ["booking_date", "departure_date", "cancellation_date"];

const FIELD_RENAMES = {
  flight_date: "departure_date",
  travel_class: "fare_class",
};

const FIELD_DEFAULTS = {
  fare_type: "Regular",
  processing_fee: 0,
  currency: "INR",
};

function setFieldValue(id, value) {
  const element = document.getElementById(id);
  if (element) {
    element.value = value;
  }
}

function loadSarahScenario() {
 setFieldValue("passengerName", "Sarah Johnson");
 setFieldValue("email", "sarah.johnson+feature@example.com");
 setFieldValue("phone", "+91 98765 12345");
 setFieldValue("paymentMethod", "UPI");
 setFieldValue("pnr", "AB12CD");
 setFieldValue("ticketNumber", "123456789012");
 setFieldValue("routeOrigin", "MAA");
 setFieldValue("routeDestination", "LHR");
 setFieldValue("cancellationReason", "Weather disruption");
 setFieldValue("comments", "Sarah Johnson scenario loaded for frontend verification.");

 setFieldValue("originalTicketFare", "42000");
 setFieldValue("baseFare", "36000");
 setFieldValue("airportTaxes", "4000");
 setFieldValue("fuelSurcharge", "1000");
 setFieldValue("convenienceFee", "300");
 setFieldValue("seatSelectionFee", "500");
 setFieldValue("mealCharges", "800");
 setFieldValue("baggageCharges", "200");
 setFieldValue("insuranceFee", "700");
 setFieldValue("currency", "INR");
 setFieldValue("airline", "IndiGo");
 setFieldValue("travelClass", "Economy");
 setFieldValue("bookingChannel", "Web");
 setFieldValue("ticketStatus", "Confirmed");

 const now = new Date();
 const bookingDate = new Date();
 bookingDate.setDate(now.getDate() - 20);
 const flightDate = new Date();
 flightDate.setDate(now.getDate() + 10);

 setFieldValue("bookingDate", bookingDate.toISOString().slice(0, 16));
 setFieldValue("flightDate", flightDate.toISOString().slice(0, 16));
 setFieldValue("cancellationDate", now.toISOString().slice(0, 16));

 showMessage(refundMessage, "Sarah Johnson scenario loaded.", "success");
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

function populateResult(refund) {
  resultEmptyState.classList.add("hidden");
  resultPanel.classList.remove("hidden");

  document.getElementById("resultPassengerName").textContent = refund.passenger_name;
  document.getElementById("resultRequestId").textContent = refund.request_id;
  document.getElementById("resultSummary").textContent =
    refund.validation_result?.eligibility_summary || "Refund created successfully.";
  document.getElementById("resultPolicyUsed").textContent = refund.ai_assessment?.policy_used || "FR-203";
  document.getElementById("resultAiSummary").textContent =
    refund.ai_assessment?.summary || "Refund calculated using standard airline policy.";
  document.getElementById("resultConfidence").textContent = `${refund.ai_assessment?.confidence ?? 0}%`;
  document.getElementById("resultFinalRefund").textContent = formatCurrency(
    refund.refund_calculation?.final_refund,
    refund.refund_calculation?.currency || "INR",
  );

  const statusBadge = document.getElementById("resultStatusBadge");
  statusBadge.textContent = refund.status;
  statusBadge.className = `status-badge ${statusClassName(refund.status)}`;

  const aiMode = document.getElementById("resultAiMode");
  aiMode.textContent = `AI Mode: ${refund.validation_result?.ai_mode || "mock"}`;
  aiMode.className = `chip ${statusClassName(refund.readiness_state)}`;

  const readiness = document.getElementById("resultReadiness");
  readiness.textContent = `Readiness: ${refund.readiness_state}`;
  readiness.className = `chip ${statusClassName(refund.readiness_state)}`;

  assignTrackingHref(goToTrackingLink, refund.id);
  goToDashboardLink.href = `./dashboard.html?refundId=${refund.id}`;
  goToDashboardLink.classList.remove("disabled-link");
}

function validatePayload(payload) {
  const errors = [];

  if (!payload.payment_method || payload.payment_method.length < 2) {
    errors.push("Payment method is required.");
  }
  if (!payload.passenger_name || payload.passenger_name.trim().length < 2) {
    errors.push("Passenger name must be at least 2 characters.");
  }
  if (!payload.email || payload.email.trim().length < 5) {
    errors.push("A valid email address is required.");
  } else if (!payload.email.includes("@") || payload.email.startsWith("@") || payload.email.endsWith("@")) {
    errors.push("Email must be a valid email address.");
  }
  if (!payload.pnr || payload.pnr.trim().length !== 6) {
    errors.push("PNR must be exactly 6 characters.");
  }
  if (!payload.ticket_number || payload.ticket_number.trim().length < 10 || payload.ticket_number.trim().length > 14) {
    errors.push("Ticket number must be 10 to 14 digits.");
  }
  if (!payload.route_origin || payload.route_origin.trim().length < 3) {
    errors.push("Route origin is required (min 3 characters).");
  }
  if (!payload.route_destination || payload.route_destination.trim().length < 3) {
    errors.push("Route destination is required (min 3 characters).");
  }
  if (!payload.cancellation_reason || payload.cancellation_reason.trim().length < 3) {
    errors.push("Cancellation reason is required (min 3 characters).");
  }

  for (const field of NUMERIC_FIELDS) {
    const val = payload[field];
    if (val !== null && val !== undefined) {
      if (typeof val !== "number" || Number.isNaN(val)) {
        errors.push(`${field} must be a valid number.`);
      }
    }
  }

  if (payload.original_ticket_fare !== null && payload.original_ticket_fare !== undefined && payload.original_ticket_fare <= 0) {
    errors.push("Original ticket fare must be greater than 0.");
  }
  if (payload.base_fare !== null && payload.base_fare !== undefined && payload.base_fare <= 0) {
    errors.push("Base fare must be greater than 0.");
  }

  return errors;
}

function buildPayload(rawPayload) {
  const payload = {};

  for (const [key, value] of Object.entries(rawPayload)) {
    const targetKey = FIELD_RENAMES[key] || key;

    if (NUMERIC_FIELDS.includes(targetKey)) {
      payload[targetKey] = value !== "" && value != null ? parseFloat(value) : null;
    } else if (DATE_FIELDS.includes(targetKey)) {
      if (value && value !== "") {
        const parsed = new Date(value);
        payload[targetKey] = Number.isNaN(parsed.getTime()) ? null : parsed.toISOString();
      } else {
        payload[targetKey] = null;
      }
    } else {
      payload[targetKey] = value !== "" ? value : null;
    }
  }

  for (const [key, defaultValue] of Object.entries(FIELD_DEFAULTS)) {
    if (payload[key] == null) {
      payload[key] = defaultValue;
    }
  }

  return payload;
}

async function handleSubmit(event) {
  event.preventDefault();
  hideMessage(refundMessage);

  const formData = new FormData(refundForm);
  const rawPayload = Object.fromEntries(formData.entries());
  const payload = buildPayload(rawPayload);

  console.log("Refund POST payload:", JSON.stringify(payload, null, 2));

  const validationErrors = validatePayload(payload);
  if (validationErrors.length > 0) {
    showMessage(refundMessage, validationErrors.join(" "), "error");
    return;
  }

  try {
    setLoading(refundLoading, true, "Submitting refund request...");
    const refund = await createRefund(payload);
    populateResult(refund);
    showMessage(refundMessage, `Refund ${refund.request_id} created successfully.`, "success");
    refundForm.reset();
  } catch (error) {
    showMessage(refundMessage, error.message, "error");
  } finally {
    setLoading(refundLoading, false);
  }
}

refundForm?.addEventListener("submit", handleSubmit);
loadSarahScenarioBtn?.addEventListener("click", loadSarahScenario);