"""
Request management endpoints.

Routes:
  GET    /requests              — list my requests (employee) or all (admin/manager)
  POST   /requests              — submit a new request
  GET    /requests/{id}         — get request detail
  PATCH  /requests/{id}         — update request (requester or admin)
  DELETE /requests/{id}         — cancel request
  POST   /requests/{id}/messages — add a message to the request thread
  GET    /requests/{id}/messages — list messages on a request
"""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import TokenPayload, validate_token
from app.db.models.request import Request, RequestMessage, RequestStatus
from app.db.session import get_db
from app.schemas.request import (
    MessageCreate,
    MessageRead,
    RequestCreate,
    RequestListResponse,
    RequestRead,
    RequestUpdate,
)
from app.services.request_service import RequestService

router = APIRouter(prefix="/requests", tags=["Requests"])


@router.get("", response_model=RequestListResponse)
async def list_requests(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: RequestStatus | None = None,
    category: str | None = None,
    db: AsyncSession = Depends(get_db),
    token: TokenPayload = Depends(validate_token),
) -> RequestListResponse:
    """
    List requests.
    - Employees see only their own requests.
    - Managers and admins see all requests.
    """
    service = RequestService(db)
    return await service.list_requests(
        requester_id=None if token.is_manager else uuid.UUID(token.sub),
        page=page,
        page_size=page_size,
        status_filter=status,
        category_filter=category,
    )


@router.post("", response_model=RequestRead, status_code=status.HTTP_201_CREATED)
async def create_request(
    payload: RequestCreate,
    db: AsyncSession = Depends(get_db),
    token: TokenPayload = Depends(validate_token),
) -> RequestRead:
    """Submit a new workplace request."""
    service = RequestService(db)
    return await service.create_request(
        requester_id=uuid.UUID(token.sub),
        payload=payload,
    )


@router.get("/{request_id}", response_model=RequestRead)
async def get_request(
    request_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    token: TokenPayload = Depends(validate_token),
) -> RequestRead:
    """Get a single request by ID."""
    service = RequestService(db)
    req = await service.get_request_or_404(request_id)
    if not token.is_manager and str(req.requester_id) != token.sub:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return RequestRead.model_validate(req)


@router.patch("/{request_id}", response_model=RequestRead)
async def update_request(
    request_id: uuid.UUID,
    payload: RequestUpdate,
    db: AsyncSession = Depends(get_db),
    token: TokenPayload = Depends(validate_token),
) -> RequestRead:
    """Update a request (requester can update their own; admin can update any)."""
    service = RequestService(db)
    req = await service.get_request_or_404(request_id)
    if not token.is_admin and str(req.requester_id) != token.sub:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return await service.update_request(req, payload)


@router.delete("/{request_id}", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_request(
    request_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    token: TokenPayload = Depends(validate_token),
) -> None:
    """Cancel a request (only if still pending)."""
    service = RequestService(db)
    req = await service.get_request_or_404(request_id)
    if not token.is_admin and str(req.requester_id) != token.sub:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    await service.cancel_request(req)


@router.post("/{request_id}/messages", response_model=MessageRead, status_code=status.HTTP_201_CREATED)
async def add_message(
    request_id: uuid.UUID,
    payload: MessageCreate,
    db: AsyncSession = Depends(get_db),
    token: TokenPayload = Depends(validate_token),
) -> MessageRead:
    """Add a message to the request thread."""
    service = RequestService(db)
    req = await service.get_request_or_404(request_id)
    return await service.add_message(
        request=req,
        author_id=uuid.UUID(token.sub),
        payload=payload,
    )


@router.get("/{request_id}/messages", response_model=list[MessageRead])
async def list_messages(
    request_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    token: TokenPayload = Depends(validate_token),
) -> list[MessageRead]:
    """List all messages on a request thread."""
    service = RequestService(db)
    await service.get_request_or_404(request_id)
    return await service.list_messages(request_id)
