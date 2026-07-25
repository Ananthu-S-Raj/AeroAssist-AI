from enum import Enum


class RefundStatus(str, Enum):
    DRAFT = "Draft"
    SUBMITTED = "Submitted"
    VALIDATION_PENDING = "Validation Pending"
    WAITING_FOR_PASSENGER = "Waiting for Passenger"
    READY_FOR_REVIEW = "Ready for Review"
    ASSIGNED = "Assigned"
    UNDER_REVIEW = "Under Review"
    APPROVED = "Approved"
    REJECTED = "Rejected"
    REFUND_PROCESSED = "Refund Processed"
    CLOSED = "Closed"


class AssignmentStatus(str, Enum):
    PENDING = "pending"
    ASSIGNED = "assigned"
    REASSIGNED = "reassigned"
    COMPLETED = "completed"


class ReminderStatus(str, Enum):
    DRAFT = "draft"
    APPROVED = "approved"
    SENT = "sent"
    FAILED = "failed"


class EligibilityStatus(str, Enum):
    NOT_STARTED = "not_started"
    INCOMPLETE = "incomplete"
    READY = "ready"
    ADVISORY_ELIGIBLE = "advisory_eligible"
    ADVISORY_INELIGIBLE = "advisory_ineligible"
    MANUAL_REVIEW_REQUIRED = "manual_review_required"


class UserRole(str, Enum):
    PASSENGER = "passenger"
    CUSTOMER_SERVICE_AGENT = "customer_service_agent"
    REFUND_REVIEWER = "refund_reviewer"
    REFUND_TEAM_LEAD = "refund_team_lead"
    ADMINISTRATOR = "administrator"


class AIConfidence(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class DocumentType(str, Enum):
    TICKET = "ticket"
    PAYMENT_PROOF = "payment_proof"
    PASSPORT = "passport"
    MEDICAL_CERTIFICATE = "medical_certificate"
    OTHER = "other"


class UploadStatus(str, Enum):
    PENDING = "pending"
    UPLOADED = "uploaded"
    FAILED = "failed"


class ValidationStatus(str, Enum):
    PENDING = "pending"
    PASSED = "passed"
    FAILED = "failed"
    NOT_APPLICABLE = "not_applicable"


class PolicyCategory(str, Enum):
    REFUND = "refund"
    CANCELLATION = "cancellation"
    BAGGAGE = "baggage"
    TRAVEL = "travel"
    GENERAL = "general"
    OTHER = "other"


class PolicyStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    ARCHIVED = "archived"
