# Refund Request Management API

## Purpose

Manage the full lifecycle of refund requests — create, list, retrieve, update, and run AI-powered validation. A refund request captures passenger details, booking information, and fare breakdown, then progresses through readiness states (Draft → Submitted → Ready for Review → Approved/Rejected).

## Endpoints

| Method | Path | Summary |
|--------|------|---------|
| `POST` | `/api/v1/refunds` | Create a new refund request |
| `GET` | `/api/v1/refunds` | List all refund requests |
| `GET` | `/api/v1/refunds/{refund_id}` | Get a single refund request by ID |
| `PUT` | `/api/v1/refunds/{refund_id}` | Update a refund request (payment method, comments) |
| `POST` | `/api/v1/refunds/{refund_id}/validate` | Run AI validation on a refund request |

---

## POST /api/v1/refunds

Creates a new refund request. Returns the full refund record including the auto-generated `request_id` and initial status (`Draft`).

**Request body (`application/json`):**

```json
{
  "passenger_name": "Rajesh Kumar",
  "email": "rajesh.kumar@example.com",
  "phone": "+91-9876543210",
  "pnr": "ABC123",
  "ticket_number": "1761234567890",
  "route_origin": "DEL",
  "route_destination": "BOM",
  "cancellation_reason": "Flight cancelled by airline due to operational reasons",
  "payment_method": "credit_card",
  "comments": "Passenger requested full refund via customer service",
  "submitted_by": "customer_service_agent",
  "original_ticket_fare": 15000.00,
  "base_fare": 12000.00,
  "airport_taxes": 1000.00,
  "fuel_surcharge": 1500.00,
  "convenience_fee": 200.00,
  "seat_selection_fee": 300.00,
  "meal_charges": 0.00,
  "baggage_charges": 0.00,
  "insurance_fee": 0.00,
  "processing_fee": 0.00,
  "booking_date": "2026-06-01T10:30:00Z",
  "departure_date": "2026-07-15T06:00:00Z",
  "cancellation_date": "2026-07-10T14:00:00Z",
  "currency": "INR",
  "booking_channel": "website",
  "fare_class": "economy",
  "fare_type": "refundable",
  "airline": "6E",
  "ticket_status": "cancelled",
  "refund_status": "pending"
}
```

**Response `201 Created`:**

```json
{
  "success": true,
  "message": "Refund created successfully.",
  "data": {
    "id": 1,
    "request_id": "REF-001",
    "passenger_name": "Rajesh Kumar",
    "email": "rajesh.kumar@example.com",
    "pnr": "ABC123",
    "ticket_number": "1761234567890",
    "route_origin": "DEL",
    "route_destination": "BOM",
    "status": "Draft",
    "readiness_state": "not_started",
    "payment_method": "credit_card",
    "comments": "Passenger requested full refund via customer service",
    "created_at": "2026-07-10T14:05:00Z",
    "updated_at": "2026-07-10T14:05:00Z",
    "validation_result": null,
    "refund_calculation": null,
    "ai_assessment": null
  }
}
```

---

## GET /api/v1/refunds

Returns all refund requests.

**Response `200 OK`:**

```json
{
  "success": true,
  "message": "Refunds retrieved successfully.",
  "data": {
    "items": [
      {
        "id": 1,
        "request_id": "REF-001",
        "passenger_name": "Rajesh Kumar",
        "email": "rajesh.kumar@example.com",
        "pnr": "ABC123",
        "ticket_number": "1761234567890",
        "route_origin": "DEL",
        "route_destination": "BOM",
        "status": "Draft",
        "readiness_state": "not_started",
        "payment_method": "credit_card",
        "comments": "Passenger requested full refund via customer service",
        "created_at": "2026-07-10T14:05:00Z",
        "updated_at": "2026-07-10T14:05:00Z",
        "validation_result": null,
        "refund_calculation": null,
        "ai_assessment": null
      }
    ],
    "total": 1
  }
}
```

---

## GET /api/v1/refunds/{refund_id}

Returns a single refund request by its primary key ID.

**Response `200 OK`:**

```json
{
  "success": true,
  "message": "Refund retrieved successfully.",
  "data": {
    "id": 1,
    "request_id": "REF-001",
    "passenger_name": "Rajesh Kumar",
    "email": "rajesh.kumar@example.com",
    "pnr": "ABC123",
    "ticket_number": "1761234567890",
    "route_origin": "DEL",
    "route_destination": "BOM",
    "status": "Draft",
    "readiness_state": "not_started",
    "payment_method": "credit_card",
    "comments": "Passenger requested full refund via customer service",
    "created_at": "2026-07-10T14:05:00Z",
    "updated_at": "2026-07-10T14:05:00Z",
    "validation_result": null,
    "refund_calculation": null,
    "ai_assessment": null
  }
}
```

**Response `404 Not Found`:**

```json
{
  "success": false,
  "error_code": "APPLICATION_ERROR",
  "message": "Refund request with ID 999 not found.",
  "details": {}
}
```

---

## PUT /api/v1/refunds/{refund_id}

Updates the payment method and/or comments on an existing refund request.

**Request body (`application/json`):**

```json
{
  "payment_method": "bank_transfer",
  "comments": "Updated — passenger provided bank account details."
}
```

**Response `200 OK`:**

```json
{
  "success": true,
  "message": "Refund updated successfully.",
  "data": {
    "id": 1,
    "request_id": "REF-001",
    "passenger_name": "Rajesh Kumar",
    "email": "rajesh.kumar@example.com",
    "pnr": "ABC123",
    "ticket_number": "1761234567890",
    "route_origin": "DEL",
    "route_destination": "BOM",
    "status": "Draft",
    "readiness_state": "not_started",
    "payment_method": "bank_transfer",
    "comments": "Updated — passenger provided bank account details.",
    "created_at": "2026-07-10T14:05:00Z",
    "updated_at": "2026-07-10T15:30:00Z",
    "validation_result": null,
    "refund_calculation": null,
    "ai_assessment": null
  }
}
```

---

## POST /api/v1/refunds/{refund_id}/validate

Runs AI-powered validation against the refund request. The service checks for missing fields, validates data consistency, produces an eligibility summary, and evaluates case readiness.

**Request body (`application/json`):**

```json
{
  "requested_by": "customer_service_agent"
}
```

**Response `200 OK`:**

```json
{
  "success": true,
  "message": "Refund validated successfully.",
  "data": {
    "refund": {
      "id": 1,
      "request_id": "REF-001",
      "passenger_name": "Rajesh Kumar",
      "email": "rajesh.kumar@example.com",
      "pnr": "ABC123",
      "ticket_number": "1761234567890",
      "route_origin": "DEL",
      "route_destination": "BOM",
      "status": "Validation Pending",
      "readiness_state": "incomplete",
      "payment_method": "credit_card",
      "comments": "Passenger requested full refund via customer service",
      "created_at": "2026-07-10T14:05:00Z",
      "updated_at": "2026-07-10T14:06:00Z",
      "validation_result": null,
      "refund_calculation": null,
      "ai_assessment": null
    },
    "validation": {
      "missing_fields": [
        "original_ticket_fare",
        "booking_date",
        "departure_date"
      ],
      "validation_issues": [
        {
          "field_name": "ticket_number",
          "message": "Ticket number does not match expected format for airline 6E",
          "severity": "warning"
        },
        {
          "field_name": "booking_date",
          "message": "Booking date must be provided for fare calculation",
          "severity": "error"
        }
      ],
      "eligibility_summary": "The passenger may be eligible for a partial refund under the airline's cancellation policy, but additional fare details are required to confirm.",
      "case_readiness_summary": "Case is not yet ready for review. Missing fields and unresolved validation issues must be addressed first.",
      "ai_mode": "mock"
    }
  }
}
```

---

## Error Responses

| HTTP Status | error_code | Typical Cause |
|-------------|------------|---------------|
| `400` | `APPLICATION_ERROR` | Refund request not found / business rule violation |
| `422` | `VALIDATION_ERROR` | Request body fails Pydantic validation (invalid email, PNR not 6 chars, ticket number not 10-14 digits, etc.) |
| `413` | `HTTP_ERROR` | File upload exceeds size limit |
| `500` | `AI_SERVICE_ERROR` | LLM or embedding provider unreachable |
| `500` | `DATABASE_ERROR` | Database operation failure |

## Business Rules

- **PNR** must be a 6-character alphanumeric value (validated case-insensitively, stored uppercase).
- **Ticket number** must be 10–14 numeric digits.
- **Email** is validated for `@` presence (not starting/ending with `@`).
- **Route origin and destination** must differ (enforced at DB level by `CHECK` constraint).
- **Initial status** is always `Draft`; `readiness_state` starts as `not_started`.
- **Validation** is AI-driven and advisory only — it does not auto-approve or reject.
- The `submitted_by` field defaults to `customer_service_agent`.
