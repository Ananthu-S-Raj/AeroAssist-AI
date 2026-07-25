from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import Boolean, CheckConstraint, DateTime, Enum, ForeignKey, Index, Integer, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.database import Base
from app.models.enums import AIConfidence, AssignmentStatus, DocumentType, EligibilityStatus, PolicyCategory, PolicyStatus, RefundStatus, ReminderStatus, UploadStatus, UserRole, ValidationStatus
from app.models.mixins import AuditMixin, SoftDeleteMixin, TimestampMixin


class Passenger(TimestampMixin, AuditMixin, SoftDeleteMixin, Base):
    __tablename__ = "passengers"
    __table_args__ = (
        UniqueConstraint("passenger_code", name="uq_passengers_passenger_code"),
        Index("ix_passengers_email", "email"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    passenger_code: Mapped[str] = mapped_column(String(30), nullable=False)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(30), nullable=True)
    data_classification: Mapped[str] = mapped_column(String(30), default="confidential", nullable=False)

    bookings: Mapped[list[Booking]] = relationship(back_populates="passenger", cascade="all, delete-orphan")
    refund_requests: Mapped[list[RefundRequest]] = relationship(back_populates="passenger")

    def __repr__(self) -> str:
        return f"Passenger(id={self.id!r}, passenger_code={self.passenger_code!r}, full_name={self.full_name!r})"


class Booking(TimestampMixin, AuditMixin, SoftDeleteMixin, Base):
    __tablename__ = "bookings"
    __table_args__ = (
        UniqueConstraint("pnr", name="uq_bookings_pnr"),
        UniqueConstraint("ticket_number", name="uq_bookings_ticket_number"),
        CheckConstraint("route_origin <> route_destination", name="ck_bookings_route_distinct"),
        Index("ix_bookings_passenger_id", "passenger_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    passenger_id: Mapped[int] = mapped_column(ForeignKey("passengers.id", ondelete="CASCADE"), nullable=False)
    pnr: Mapped[str] = mapped_column(String(6), nullable=False)
    ticket_number: Mapped[str] = mapped_column(String(14), nullable=False)
    route_origin: Mapped[str] = mapped_column(String(10), nullable=False)
    route_destination: Mapped[str] = mapped_column(String(10), nullable=False)
    cancellation_reason: Mapped[str] = mapped_column(String(255), nullable=False)
    original_ticket_fare: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    base_fare: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    airport_taxes: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    fuel_surcharge: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    convenience_fee: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    seat_selection_fee: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    meal_charges: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    baggage_charges: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    insurance_fee: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    processing_fee: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    booking_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    departure_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    cancellation_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="INR")
    booking_channel: Mapped[str] = mapped_column(String(50), nullable=False)
    fare_class: Mapped[str] = mapped_column(String(50), nullable=False)
    fare_type: Mapped[str] = mapped_column(String(50), nullable=False)
    airline: Mapped[str] = mapped_column(String(50), nullable=True)
    ticket_status: Mapped[str] = mapped_column(String(50), nullable=True)
    refund_status: Mapped[str] = mapped_column(String(50), nullable=True)  # deprecated — use RefundRequest.status
    payment_method: Mapped[str] = mapped_column(String(50), nullable=True)  # deprecated — use RefundRequest.payment_method_value

    passenger: Mapped[Passenger] = relationship(back_populates="bookings")
    refund_requests: Mapped[list[RefundRequest]] = relationship(back_populates="booking")

    def __repr__(self) -> str:
        return f"Booking(id={self.id!r}, pnr={self.pnr!r}, ticket_number={self.ticket_number!r})"


class RefundRequest(TimestampMixin, AuditMixin, SoftDeleteMixin, Base):
    __tablename__ = "refund_requests"
    __table_args__ = (
        UniqueConstraint("request_id", name="uq_refund_requests_request_id"),
        Index("ix_refund_requests_passenger_id", "passenger_id"),
        Index("ix_refund_requests_booking_id", "booking_id"),
        Index("ix_refund_requests_status", "status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    request_id: Mapped[str] = mapped_column(String(30), nullable=False)
    passenger_id: Mapped[int] = mapped_column(ForeignKey("passengers.id", ondelete="RESTRICT"), nullable=False)
    booking_id: Mapped[int] = mapped_column(ForeignKey("bookings.id", ondelete="RESTRICT"), nullable=False)
    status: Mapped[RefundStatus] = mapped_column(Enum(RefundStatus, native_enum=False), nullable=False, default=RefundStatus.DRAFT)
    readiness_state: Mapped[EligibilityStatus] = mapped_column(Enum(EligibilityStatus, native_enum=False), nullable=False, default=EligibilityStatus.NOT_STARTED)
    payment_method_status: Mapped[str | None] = mapped_column(String(40), nullable=True)
    payment_method_value: Mapped[str | None] = mapped_column(String(120), nullable=True)
    comments: Mapped[str | None] = mapped_column(Text, nullable=True)
    refund_reason: Mapped[str] = mapped_column(String(255), nullable=False)
    original_fare: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    base_fare: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    taxes: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    penalty_amount: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    processing_fee: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    refundable_amount: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    non_refundable_amount: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    final_refund: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    policy_applied: Mapped[str | None] = mapped_column(String(255), nullable=True)
    ai_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    confidence_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    policy_used: Mapped[str | None] = mapped_column(String(50), nullable=True)
    days_before_departure: Mapped[int | None] = mapped_column(Integer, nullable=True)
    calculation_timestamp: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    currency: Mapped[str | None] = mapped_column(String(3), nullable=True)

    passenger: Mapped[Passenger] = relationship(back_populates="refund_requests")
    booking: Mapped[Booking] = relationship(back_populates="refund_requests")
    validation_results: Mapped[list[ValidationResult]] = relationship(back_populates="refund_request", cascade="all, delete-orphan")
    missing_information_items: Mapped[list[MissingInformation]] = relationship(back_populates="refund_request", cascade="all, delete-orphan")
    policy_references: Mapped[list[PolicyReference]] = relationship(back_populates="refund_request", cascade="all, delete-orphan")
    eligibility_assessments: Mapped[list[EligibilityAssessment]] = relationship(back_populates="refund_request", cascade="all, delete-orphan")
    ai_summaries: Mapped[list[AISummary]] = relationship(back_populates="refund_request", cascade="all, delete-orphan")
    reminders: Mapped[list[Reminder]] = relationship(back_populates="refund_request", cascade="all, delete-orphan")
    assignments: Mapped[list[Assignment]] = relationship(back_populates="refund_request", cascade="all, delete-orphan")
    status_history: Mapped[list[StatusHistory]] = relationship(back_populates="refund_request", cascade="all, delete-orphan")
    audit_logs: Mapped[list[AuditLog]] = relationship(back_populates="refund_request", cascade="all, delete-orphan")
    prompt_history: Mapped[list[PromptHistory]] = relationship(back_populates="refund_request", cascade="all, delete-orphan")
    ai_agent_executions: Mapped[list[AIAgentExecution]] = relationship(back_populates="refund_request", cascade="all, delete-orphan")
    documents: Mapped[list[Document]] = relationship(back_populates="refund_request", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"RefundRequest(id={self.id!r}, request_id={self.request_id!r}, status={self.status.value!r})"


class ValidationResult(TimestampMixin, AuditMixin, Base):
    __tablename__ = "validation_results"
    __table_args__ = (
        Index("ix_validation_results_refund_request_id", "refund_request_id"),
        Index("ix_validation_results_validation_status", "validation_status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    refund_request_id: Mapped[int] = mapped_column(ForeignKey("refund_requests.id", ondelete="CASCADE"), nullable=False)
    validation_status: Mapped[str] = mapped_column(String(40), nullable=False)
    blocker_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    warning_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    validated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    refund_request: Mapped[RefundRequest] = relationship(back_populates="validation_results")

    def __repr__(self) -> str:
        return f"ValidationResult(id={self.id!r}, refund_request_id={self.refund_request_id!r}, validation_status={self.validation_status!r})"


class MissingInformation(TimestampMixin, AuditMixin, Base):
    __tablename__ = "missing_information"
    __table_args__ = (
        Index("ix_missing_information_refund_request_id", "refund_request_id"),
        Index("ix_missing_information_resolved", "resolved"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    refund_request_id: Mapped[int] = mapped_column(ForeignKey("refund_requests.id", ondelete="CASCADE"), nullable=False)
    item_type: Mapped[str] = mapped_column(String(40), nullable=False)
    item_name: Mapped[str] = mapped_column(String(120), nullable=False)
    severity: Mapped[str] = mapped_column(String(20), nullable=False)
    resolved: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    detected_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    refund_request: Mapped[RefundRequest] = relationship(back_populates="missing_information_items")

    def __repr__(self) -> str:
        return f"MissingInformation(id={self.id!r}, item_name={self.item_name!r}, resolved={self.resolved!r})"


class PolicyReference(TimestampMixin, AuditMixin, Base):
    __tablename__ = "policy_references"
    __table_args__ = (
        Index("ix_policy_references_refund_request_id", "refund_request_id"),
        Index("ix_policy_references_policy_code", "policy_code"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    refund_request_id: Mapped[int] = mapped_column(ForeignKey("refund_requests.id", ondelete="CASCADE"), nullable=False)
    policy_code: Mapped[str] = mapped_column(String(50), nullable=False)
    policy_title: Mapped[str] = mapped_column(String(255), nullable=False)
    source_uri: Mapped[str] = mapped_column(String(255), nullable=False)
    retrieved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    refund_request: Mapped[RefundRequest] = relationship(back_populates="policy_references")

    def __repr__(self) -> str:
        return f"PolicyReference(id={self.id!r}, policy_code={self.policy_code!r})"


class EligibilityAssessment(TimestampMixin, AuditMixin, Base):
    __tablename__ = "eligibility_assessments"
    __table_args__ = (
        Index("ix_eligibility_assessments_refund_request_id", "refund_request_id"),
        Index("ix_eligibility_assessments_outcome", "assessment_outcome"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    refund_request_id: Mapped[int] = mapped_column(ForeignKey("refund_requests.id", ondelete="CASCADE"), nullable=False)
    assessment_outcome: Mapped[EligibilityStatus] = mapped_column(Enum(EligibilityStatus, native_enum=False), nullable=False)
    rationale_summary: Mapped[str] = mapped_column(Text, nullable=False)
    advisory_only: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    confidence_level: Mapped[AIConfidence] = mapped_column(Enum(AIConfidence, native_enum=False), nullable=False, default=AIConfidence.MEDIUM)
    assessed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    refund_request: Mapped[RefundRequest] = relationship(back_populates="eligibility_assessments")

    def __repr__(self) -> str:
        return f"EligibilityAssessment(id={self.id!r}, outcome={self.assessment_outcome.value!r})"


class AISummary(TimestampMixin, AuditMixin, Base):
    __tablename__ = "ai_summaries"
    __table_args__ = (Index("ix_ai_summaries_refund_request_id", "refund_request_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    refund_request_id: Mapped[int] = mapped_column(ForeignKey("refund_requests.id", ondelete="CASCADE"), nullable=False)
    summary_text: Mapped[str] = mapped_column(Text, nullable=False)
    generated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    refund_request: Mapped[RefundRequest] = relationship(back_populates="ai_summaries")

    def __repr__(self) -> str:
        return f"AISummary(id={self.id!r}, refund_request_id={self.refund_request_id!r})"


class Reminder(TimestampMixin, AuditMixin, Base):
    __tablename__ = "reminders"
    __table_args__ = (
        Index("ix_reminders_refund_request_id", "refund_request_id"),
        Index("ix_reminders_reminder_status", "reminder_status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    refund_request_id: Mapped[int] = mapped_column(ForeignKey("refund_requests.id", ondelete="CASCADE"), nullable=False)
    reminder_text: Mapped[str] = mapped_column(Text, nullable=False)
    reminder_status: Mapped[ReminderStatus] = mapped_column(Enum(ReminderStatus, native_enum=False), nullable=False, default=ReminderStatus.DRAFT)
    created_for_role: Mapped[UserRole] = mapped_column(Enum(UserRole, native_enum=False), nullable=False, default=UserRole.PASSENGER)

    refund_request: Mapped[RefundRequest] = relationship(back_populates="reminders")

    def __repr__(self) -> str:
        return f"Reminder(id={self.id!r}, reminder_status={self.reminder_status.value!r})"


class Assignment(TimestampMixin, AuditMixin, Base):
    __tablename__ = "assignments"
    __table_args__ = (
        Index("ix_assignments_refund_request_id", "refund_request_id"),
        Index("ix_assignments_assignment_state", "assignment_state"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    refund_request_id: Mapped[int] = mapped_column(ForeignKey("refund_requests.id", ondelete="CASCADE"), nullable=False)
    target_team: Mapped[str] = mapped_column(String(80), nullable=False)
    assigned_to: Mapped[str | None] = mapped_column(String(120), nullable=True)
    assignment_state: Mapped[AssignmentStatus] = mapped_column(Enum(AssignmentStatus, native_enum=False), nullable=False, default=AssignmentStatus.PENDING)
    assigned_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    refund_request: Mapped[RefundRequest] = relationship(back_populates="assignments")

    def __repr__(self) -> str:
        return f"Assignment(id={self.id!r}, target_team={self.target_team!r}, assignment_state={self.assignment_state.value!r})"


class StatusHistory(TimestampMixin, AuditMixin, Base):
    __tablename__ = "status_history"
    __table_args__ = (
        Index("ix_status_history_refund_request_id", "refund_request_id"),
        Index("ix_status_history_to_status", "to_status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    refund_request_id: Mapped[int] = mapped_column(ForeignKey("refund_requests.id", ondelete="CASCADE"), nullable=False)
    from_status: Mapped[RefundStatus | None] = mapped_column(Enum(RefundStatus, native_enum=False), nullable=True)
    to_status: Mapped[RefundStatus] = mapped_column(Enum(RefundStatus, native_enum=False), nullable=False)
    changed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    change_reason: Mapped[str | None] = mapped_column(String(255), nullable=True)

    refund_request: Mapped[RefundRequest] = relationship(back_populates="status_history")

    def __repr__(self) -> str:
        return f"StatusHistory(id={self.id!r}, from_status={self.from_status!r}, to_status={self.to_status.value!r})"


class AuditLog(TimestampMixin, AuditMixin, Base):
    __tablename__ = "audit_logs"
    __table_args__ = (
        Index("ix_audit_logs_refund_request_id", "refund_request_id"),
        Index("ix_audit_logs_event_type", "event_type"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    refund_request_id: Mapped[int | None] = mapped_column(ForeignKey("refund_requests.id", ondelete="SET NULL"), nullable=True)
    event_type: Mapped[str] = mapped_column(String(80), nullable=False)
    event_payload: Mapped[str] = mapped_column(Text, nullable=False)
    event_actor: Mapped[str | None] = mapped_column(String(120), nullable=True)

    refund_request: Mapped[RefundRequest | None] = relationship(back_populates="audit_logs")

    def __repr__(self) -> str:
        return f"AuditLog(id={self.id!r}, event_type={self.event_type!r})"


class PromptHistory(TimestampMixin, AuditMixin, Base):
    __tablename__ = "prompt_history"
    __table_args__ = (
        Index("ix_prompt_history_refund_request_id", "refund_request_id"),
        Index("ix_prompt_history_agent_id", "agent_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    refund_request_id: Mapped[int | None] = mapped_column(ForeignKey("refund_requests.id", ondelete="SET NULL"), nullable=True)
    agent_id: Mapped[str] = mapped_column(String(20), nullable=False)
    prompt_id: Mapped[str] = mapped_column(String(20), nullable=False)
    prompt_text: Mapped[str] = mapped_column(Text, nullable=False)

    refund_request: Mapped[RefundRequest | None] = relationship(back_populates="prompt_history")
    ai_agent_executions: Mapped[list[AIAgentExecution]] = relationship(back_populates="prompt_history")

    def __repr__(self) -> str:
        return f"PromptHistory(id={self.id!r}, prompt_id={self.prompt_id!r}, agent_id={self.agent_id!r})"


class AIAgentExecution(TimestampMixin, AuditMixin, Base):
    __tablename__ = "ai_agent_executions"
    __table_args__ = (
        UniqueConstraint("execution_reference", name="uq_ai_agent_executions_execution_reference"),
        Index("ix_ai_agent_executions_refund_request_id", "refund_request_id"),
        Index("ix_ai_agent_executions_agent_id", "agent_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    refund_request_id: Mapped[int | None] = mapped_column(ForeignKey("refund_requests.id", ondelete="SET NULL"), nullable=True)
    prompt_history_id: Mapped[int | None] = mapped_column(ForeignKey("prompt_history.id", ondelete="SET NULL"), nullable=True)
    agent_id: Mapped[str] = mapped_column(String(20), nullable=False)
    execution_reference: Mapped[str] = mapped_column(String(50), nullable=False)
    execution_status: Mapped[str] = mapped_column(String(40), nullable=False)
    execution_started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    execution_completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    refund_request: Mapped[RefundRequest | None] = relationship(back_populates="ai_agent_executions")
    prompt_history: Mapped[PromptHistory | None] = relationship(back_populates="ai_agent_executions")

    def __repr__(self) -> str:
        return f"AIAgentExecution(id={self.id!r}, execution_reference={self.execution_reference!r}, agent_id={self.agent_id!r})"


class Document(TimestampMixin, AuditMixin, Base):
    __tablename__ = "documents"
    __table_args__ = (
        Index("ix_documents_refund_request_id", "refund_request_id"),
        Index("ix_documents_document_type", "document_type"),
        Index("ix_documents_upload_status", "upload_status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    refund_request_id: Mapped[int] = mapped_column(ForeignKey("refund_requests.id", ondelete="CASCADE"), nullable=False)
    document_type: Mapped[DocumentType] = mapped_column(Enum(DocumentType, native_enum=False), nullable=False)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    storage_path: Mapped[str] = mapped_column(String(512), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(127), nullable=False)
    file_size: Mapped[int] = mapped_column(Integer, nullable=False)
    sha256_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    upload_status: Mapped[UploadStatus] = mapped_column(Enum(UploadStatus, native_enum=False), nullable=False, default=UploadStatus.UPLOADED)
    validation_status: Mapped[ValidationStatus] = mapped_column(Enum(ValidationStatus, native_enum=False), nullable=False, default=ValidationStatus.PENDING)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    uploaded_by: Mapped[str] = mapped_column(String(120), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    refund_request: Mapped[RefundRequest] = relationship(back_populates="documents")

    def __repr__(self) -> str:
        return f"Document(id={self.id!r}, refund_request_id={self.refund_request_id!r}, document_type={self.document_type!r})"


class PolicyDocument(TimestampMixin, AuditMixin, Base):
    __tablename__ = "policy_documents"
    __table_args__ = (
        UniqueConstraint("policy_code", "version", name="uq_policy_documents_code_version"),
        Index("ix_policy_documents_category", "category"),
        Index("ix_policy_documents_status", "status"),
        Index("ix_policy_documents_policy_code", "policy_code"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    policy_code: Mapped[str] = mapped_column(String(50), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[PolicyCategory] = mapped_column(Enum(PolicyCategory, native_enum=False), nullable=False)
    version: Mapped[str] = mapped_column(String(20), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    effective_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    uploaded_by: Mapped[str] = mapped_column(String(120), nullable=False)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    storage_path: Mapped[str] = mapped_column(String(512), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(127), nullable=False)
    file_size: Mapped[int] = mapped_column(Integer, nullable=False)
    sha256_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[PolicyStatus] = mapped_column(Enum(PolicyStatus, native_enum=False), nullable=False, default=PolicyStatus.ACTIVE)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    knowledge_base_status: Mapped[str | None] = mapped_column(String(40), nullable=True)
    chunk_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    embedding_status: Mapped[str | None] = mapped_column(String(40), nullable=True)
    last_indexed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_embedded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    chunks: Mapped[list[PolicyChunk]] = relationship(back_populates="policy_document", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"PolicyDocument(id={self.id!r}, policy_code={self.policy_code!r}, version={self.version!r}, status={self.status!r})"


class PolicyChunk(TimestampMixin, Base):
    __tablename__ = "policy_chunks"
    __table_args__ = (
        UniqueConstraint("policy_document_id", "chunk_index", name="uq_policy_chunks_doc_index"),
        Index("ix_policy_chunks_policy_document_id", "policy_document_id"),
        Index("ix_policy_chunks_chunk_hash", "chunk_hash"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    policy_document_id: Mapped[int] = mapped_column(ForeignKey("policy_documents.id", ondelete="CASCADE"), nullable=False)
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    page_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    section_title: Mapped[str | None] = mapped_column(String(255), nullable=True)
    chunk_text: Mapped[str] = mapped_column(Text, nullable=False)
    character_count: Mapped[int] = mapped_column(Integer, nullable=False)
    token_estimate: Mapped[int] = mapped_column(Integer, nullable=False)
    chunk_hash: Mapped[str] = mapped_column(String(64), nullable=False)

    policy_document: Mapped[PolicyDocument] = relationship(back_populates="chunks")

    def __repr__(self) -> str:
        return f"PolicyChunk(id={self.id!r}, doc_id={self.policy_document_id!r}, index={self.chunk_index!r})"
