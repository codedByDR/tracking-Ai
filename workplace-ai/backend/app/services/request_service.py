"""Request business logic service."""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.models.request import Request, RequestMessage, RequestPriority, RequestStatus
from app.schemas.request import (
    MessageCreate,
    MessageRead,
    RequestCreate,
    RequestListResponse,
    RequestRead,
    RequestUpdate,
)


def _generate_reference() -> str:
    """Generate a human-readable reference number like WA-20260309-XXXX."""
    from random import randint
    date_str = datetime.now(tz=timezone.utc).strftime("%Y%m%d")
    suffix = f"{randint(1000, 9999)}"
    return f"WA-{date_str}-{suffix}"


def _sla_deadline(priority: RequestPriority) -> datetime:
    hours = (
        settings.SLA_URGENT_HOURS
        if priority == RequestPriority.URGENT
        else settings.SLA_STANDARD_HOURS
    )
    return datetime.now(tz=timezone.utc) + timedelta(hours=hours)


class RequestService:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def list_requests(
        self,
        requester_id: uuid.UUID | None,
        page: int,
        page_size: int,
        status_filter: RequestStatus | None,
        category_filter: str | None,
    ) -> RequestListResponse:
        query = select(Request)
        if requester_id:
            query = query.where(Request.requester_id == requester_id)
        if status_filter:
            query = query.where(Request.status == status_filter)
        if category_filter:
            query = query.where(Request.category == category_filter)

        count_result = await self._db.execute(
            select(func.count()).select_from(query.subquery())
        )
        total = count_result.scalar_one()

        query = query.order_by(Request.created_at.desc())
        query = query.offset((page - 1) * page_size).limit(page_size)
        result = await self._db.execute(query)
        items = result.scalars().all()

        return RequestListResponse(
            items=[RequestRead.model_validate(r) for r in items],
            total=total,
            page=page,
            page_size=page_size,
        )

    async def create_request(
        self,
        requester_id: uuid.UUID,
        payload: RequestCreate,
    ) -> RequestRead:
        req = Request(
            reference_number=_generate_reference(),
            title=payload.title,
            description=payload.description,
            category=payload.category,
            priority=payload.priority,
            form_data=payload.form_data,
            attachments=payload.attachments,
            requester_id=requester_id,
            sla_deadline=_sla_deadline(payload.priority),
        )
        self._db.add(req)
        await self._db.flush()
        await self._db.refresh(req)
        return RequestRead.model_validate(req)

    async def get_request_or_404(self, request_id: uuid.UUID) -> Request:
        result = await self._db.execute(
            select(Request).where(Request.id == request_id)
        )
        req = result.scalar_one_or_none()
        if req is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Request {request_id} not found",
            )
        return req

    async def update_request(self, req: Request, payload: RequestUpdate) -> RequestRead:
        for field, value in payload.model_dump(exclude_none=True).items():
            setattr(req, field, value)
        await self._db.flush()
        await self._db.refresh(req)
        return RequestRead.model_validate(req)

    async def cancel_request(self, req: Request) -> None:
        if req.status not in (RequestStatus.PENDING, RequestStatus.IN_REVIEW):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Only pending or in-review requests can be cancelled",
            )
        req.status = RequestStatus.CANCELLED
        await self._db.flush()

    async def add_message(
        self,
        request: Request,
        author_id: uuid.UUID,
        payload: MessageCreate,
    ) -> MessageRead:
        msg = RequestMessage(
            request_id=request.id,
            author_id=author_id,
            body=payload.body,
            is_internal=payload.is_internal,
        )
        self._db.add(msg)
        await self._db.flush()
        await self._db.refresh(msg)
        return MessageRead.model_validate(msg)

    async def list_messages(self, request_id: uuid.UUID) -> list[MessageRead]:
        result = await self._db.execute(
            select(RequestMessage)
            .where(RequestMessage.request_id == request_id)
            .order_by(RequestMessage.created_at.asc())
        )
        return [MessageRead.model_validate(m) for m in result.scalars().all()]
