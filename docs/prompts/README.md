# Prompt Templates

## Overview

This document provides structured prompt templates for common workflows in the AeroAssist AI project. These prompts follow the project's prompt engineering standards: clear instructions, structured output, and explicit constraints.

---

## Analysis Prompt

Use when analyzing a problem, requirement, or system behavior.

```
## Context
[Describe the system or behavior under analysis]

## Problem Statement
[What specific question or issue needs analysis?]

## Relevant Information
- System version: [version]
- Component: [component name]
- Input data: [key input details]
- Expected behavior: [what should happen]

## Analysis Requirements
1. Identify root causes or contributing factors
2. Evaluate against existing design decisions (see ADR-XXXX)
3. Consider edge cases and failure modes
4. Document assumptions made during analysis

## Output Format
- Findings: bullet list of discovered issues or observations
- Impact: severity assessment (critical/high/medium/low)
- Recommendations: actionable next steps
```

---

## Implementation Prompt

Use when planning or reviewing implementation of a feature or component.

```
## Objective
[What needs to be built or changed?]

## Requirements Reference
- FRD section: [section reference]
- User story: [story ID]
- Acceptance criteria: [list]

## Technical Context
- Existing files involved: [file paths]
- Schema changes needed: [yes/no — details]
- API changes needed: [yes/no — details]
- Database migration needed: [yes/no]

## Constraints
- No changes to business logic unless specified
- Follow project coding standards (docs/standards/)
- Type hints required on all new signatures
- All new endpoints must use response envelope format

## Verification Criteria
1. Does the implementation match the acceptance criteria?
2. Are there new validation rules or error codes?
3. Is the existing test suite still passing?
4. Is the documentation updated?
```

---

## Verification Prompt

Use when verifying an implementation against requirements.

```
## Scope
[What is being verified?]

## Reference Documents
- FRD: [link to FRD section]
- ADR: [link to relevant ADR]
- Implementation Plan: [link]

## Verification Checklist
1. [ ] All acceptance criteria are met
2. [ ] No regressions in related functionality
3. [ ] Error states are handled gracefully
4. [ ] AI outputs remain advisory (if applicable)
5. [ ] Logging covers the new code path
6. [ ] Response format matches API standards
7. [ ] Frontend handles success and error states
8. [ ] Database schema is consistent with models

## Testing
- Unit test coverage: [existing/new/none]
- Integration test coverage: [existing/new/none]
- Manual demo scenario: [steps to verify]

## Results
- Pass/Fail per criterion
- Issues found: [list with severity]
- Overall assessment: [ready / needs changes / blocked]
```

---

## Documentation Review Prompt

Use when reviewing documentation for accuracy, completeness, and consistency.

```
## Document Under Review
[Document title and path]

## Review Focus
1. **Accuracy**
   - Does the document match the verified implementation?
   - Are code examples, file paths, and commands correct?
   - Are there any statements that cannot be verified?

2. **Consistency**
   - Does the document agree with related documents (ADRs, README, standards)?
   - Are terminology and naming conventions consistent?
   - Are version numbers and dates current?

3. **Completeness**
   - Are there gaps between documented behavior and actual behavior?
   - Are edge cases and error states documented?
   - Is the audience clearly addressed?

4. **Clarity**
   - Is the document well-structured with headings and sections?
   - Are complex concepts explained with examples?
   - Is the language concise and unambiguous?

## Recommended Actions
- [ ] No changes needed
- [ ] Minor corrections required
- [ ] Significant revision required (list issues)
- [ ] Should be archived/replaced (list reason)
```

---

## AI Prompt Template (for RefundAIService)

The structured prompt template used by the `RefundAIService.generate_refund_assessment()` method:

```
You are an airline refund expert.

Refund Policy

{policy_text}

Booking Details

{booking_json}

Cancellation Details

{cancellation_json}

Refund Calculation

{calculation_json}

Explain
1. Which refund rule applied.
2. Why penalty was applied.
3. Which charges are refundable.
4. Which charges are not refundable.
5. Final refund amount.

Gemini must not perform fresh calculations or alter monetary values. Use the provided refund calculation as the source of truth.

Return ONLY valid JSON
{
  "summary": "",
  "confidence": 95
}

No markdown.
No explanation.
JSON only.
```

---

## AI Prompt Template (for ValidationService)

The structured prompt template used by `ValidationService._generate_ai_analysis()`:

```
System: You summarize refund case readiness and eligibility in concise operational language.

User: {missing_fields_and_validation_issues_json}
```
