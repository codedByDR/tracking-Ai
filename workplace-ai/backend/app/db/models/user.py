"""User model — mirrors Keycloak identity with local profile data."""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    keycloak_id: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    email: Mapped[str] = mapped_column(String(320), unique=True, nullable=False, index=True)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    department: Mapped[str | None] = mapped_column(String(150))
    job_title: Mapped[str | None] = mapped_column(String(150))
    preferred_language: Mapped[str] = mapped_column(String(10), default="en")
    avatar_style: Mapped[str] = mapped_column(String(50), default="default")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    submitted_requests: Mapped[list["Request"]] = relationship(  # noqa: F821
        "Request", back_populates="requester", foreign_keys="Request.requester_id"
    )
    managed_requests: Mapped[list["Approval"]] = relationship(  # noqa: F821
        "Approval", back_populates="approver", foreign_keys="Approval.approver_id"
    )
    delegations_given: Mapped[list["ApprovalDelegation"]] = relationship(  # noqa: F821
        "ApprovalDelegation", back_populates="delegator", foreign_keys="ApprovalDelegation.delegator_id"
    )
    delegations_received: Mapped[list["ApprovalDelegation"]] = relationship(  # noqa: F821
        "ApprovalDelegation", back_populates="delegate", foreign_keys="ApprovalDelegation.delegate_id"
    )

    def __repr__(self) -> str:
        return f"<User {self.email}>"
