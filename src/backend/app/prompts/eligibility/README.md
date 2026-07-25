# Eligibility Assessment Prompts

This directory contains the prompt templates for the AI Eligibility Engine.

## Files

- `system.md` — System prompt: role definition, assessment instructions, and output format specification.
- `user.md` — User message template with `{{variable}}` placeholders for case-specific content.
- `output_schema.json` — JSON Schema reference for the expected LLM output structure.
- `examples.md` — Few-shot example showing a complete assessment with expected LLM output.
- `json_repair.txt` — Prompt used when retrying after a malformed JSON response.

## Variables

The following variables are available in `user.md`:

| Variable                  | Source                      |
|---------------------------|-----------------------------|
| `{{policy_context}}`      | Chunked policy text from retrieval |
| `{{passenger_name}}`      | Refund passenger             |
| `{{pnr}}`                 | Booking PNR                  |
| `{{ticket_number}}`       | Booking ticket number        |
| `{{route_origin}}`        | Origin airport               |
| `{{route_destination}}`   | Destination airport          |
| `{{cancellation_reason}}` | Reason for cancellation      |
| `{{fare_class}}`          | Fare class code              |
| `{{fare_type}}`           | Fare type (refundable/non-refundable) |
| `{{booking_date}}`        | Date of booking              |
| `{{departure_date}}`      | Scheduled departure date     |
| `{{cancellation_date}}`   | Date of cancellation         |
| `{{days_before_departure}}` | Days between cancellation and departure |
| `{{payment_method}}`      | Original payment method      |
| `{{documents_context}}`   | List of uploaded documents   |

## Version

Current prompt version: `2.0`
