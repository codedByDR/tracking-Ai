"""Workplace request model."""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class RequestCategory(str, Enum):
    SYSTEM_ACCESS = "system_access"
    HARDWARE_EQUIPMENT = "hardware_equipment"
    FACILITIES_WORKSPACE = "facilities_workspace"
    GENERAL_SERVICES = "general_services"
    VISITOR_GUEST_ACCESS = "visitor_guest_access"


class RequestPriority(str, Enum):
    LOW = "low"
    STANDARD = "standard"
    URGENT = "urgent"


class RequestStatus(str, Enum):
    PENDING = "pending"
    IN_REVIEW = "in_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Request(Base):
    __tablename__ = "requests"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    reference_number: Mapped[str] = mapped_column(
        String(20), unique=True, nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[RequestCategory] = mapped_column(
        String(50), nullable=False, index=True
    )
    priority: Mapped[RequestPriority] = mapped_column(
        String(20), nullable=False, default=RequestPriority.STANDARD
    )
    status: Mapped[RequestStatus] = mapped_column(
        String(20), nullable=False, default=RequestStatus.PENDING, index=True
    )
    form_data: Mapped[dict] = mapped_column(JSONB, default=dict)
    attachments: Mapped[list] = mapped_column(JSONB, default=list)
    ai_triage_notes: Mapped[str | None] = mapped_column(Text)
    estimated_resolution_hours: Mapped[int | None]

    # Foreign keys
    requester_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True
    )
    assigned_to_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id")
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    sla_deadline: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    # Relationships
    requester: Mapped["User"] = relationship(  # noqa: F821
        "User", back_populates="submitted_requests", foreign_keys=[requester_id]
    )
    approvals: Mapped[list["Approval"]] = relationship(  # noqa: F821
        "Approval", back_populates="request", cascade="all, delete-orphan"
    )
    messages: Mapped[list["RequestMessage"]] = relationship(  # noqa: F821
        "RequestMessage", back_populates="request", cascade="all, delete-orphan"
    )
    notifications: Mapped[list["Notification"]] = relationship(  # noqa: F821
        "Notification", back_populates="request", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Request {self.reference_number} [{self.status}]>"


class RequestMessage(Base):
    """In-thread messages on a request record."""

    __tablename__ = "request_messages"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    request_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("requests.id"), nullable=False, index=True
    )
    author_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    body: Mapped[str] = mapped_column(Text, nullable=False)
    is_internal: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    request: Mapped["Request"] = relationship("Request", back_populates="messages")
    author: Mapped["User"] = relationship("User")  # noqa: F821
