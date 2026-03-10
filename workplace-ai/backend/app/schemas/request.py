"""Pydantic schemas for Request endpoints."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, Field

from app.db.models.request import RequestCategory, RequestPriority, RequestStatus


# ── Request Schemas ────────────────────────────────────────────────────────────

class RequestCreate(BaseModel):
    title: str = Field(..., min_length=5, max_length=255)
    description: str = Field(..., min_length=10)
    category: RequestCategory
    priority: RequestPriority = RequestPriority.STANDARD
    form_data: dict = Field(default_factory=dict)
    attachments: list[str] = Field(default_factory=list, description="List of attachment URLs")


class RequestUpdate(BaseModel):
    title: str | None = Field(None, min_length=5, max_length=255)
    description: str | None = None
    priority: RequestPriority | None = None
    form_data: dict | None = None
    status: RequestStatus | None = None


class RequestRead(BaseModel):
    id: uuid.UUID
    reference_number: str
    title: str
    description: str
    category: RequestCategory
    priority: RequestPriority
    status: RequestStatus
    form_data: dict
    attachments: list
    ai_triage_notes: str | None
    estimated_resolution_hours: int | None
    requester_id: uuid.UUID
    assigned_to_id: uuid.UUID | None
    created_at: datetime
    updated_at: datetime
    resolved_at: datetime | None
    sla_deadline: datetime | None

    model_config = {"from_attributes": True}


class RequestListResponse(BaseModel):
    items: list[RequestRead]
    total: int
    page: int
    page_size: int


# ── Message Schemas ────────────────────────────────────────────────────────────

class MessageCreate(BaseModel):
    body: str = Field(..., min_length=1)
    is_internal: bool = False


class MessageRead(BaseModel):
    id: uuid.UUID
    request_id: uuid.UUID
    author_id: uuid.UUID
    body: str
    is_internal: bool
    created_at: datetime

    model_config = {"from_attributes": True}
