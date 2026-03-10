"""
Approval workflow endpoints.

Routes:
  GET    /approvals/pending              — list pending approvals for current manager
  POST   /approvals/{id}/approve         — approve a request
  POST   /approvals/{id}/reject          — reject a request
  POST   /approvals/delegations          — create an approval delegation
  GET    /approvals/delegations          — list active delegations for current manager
  DELETE /approvals/delegations/{id}     — remove a delegation
"""

from __future__ import annotations

import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import TokenPayload, require_manager, validate_token
from app.db.session import get_db
from app.services.approval_service import ApprovalService

router = APIRouter(prefix="/approvals", tags=["Approvals"])


# ── Schemas (inline for brevity) ──────────────────────────────────────────────

class ApprovalDecisionPayload(BaseModel):
    comments: str | None = Field(None, max_length=2000)


class DelegationCreate(BaseModel):
    delegate_id: uuid.UUID
    valid_from: datetime
    valid_until: datetime
    reason: str | None = None


class DelegationRead(BaseModel):
    id: uuid.UUID
    delegator_id: uuid.UUID
    delegate_id: uuid.UUID
    valid_from: datetime
    valid_until: datetime
    is_active: bool
    reason: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Routes ────────────────────────────────────────────────────────────────────

@router.get("/pending")
async def list_pending_approvals(
    db: AsyncSession = Depends(get_db),
    token: TokenPayload = Depends(require_manager),
) -> list[dict]:
    """Return all pending approval records assigned to the current manager."""
    service = ApprovalService(db)
    return await service.list_pending_for_approver(uuid.UUID(token.sub))


@router.post("/{approval_id}/approve", status_code=status.HTTP_200_OK)
async def approve_request(
    approval_id: uuid.UUID,
    payload: ApprovalDecisionPayload,
    db: AsyncSession = Depends(get_db),
    token: TokenPayload = Depends(require_manager),
) -> dict:
    """Approve a pending request."""
    service = ApprovalService(db)
    return await service.decide(
        approval_id=approval_id,
        approver_id=uuid.UUID(token.sub),
        decision="approved",
        comments=payload.comments,
    )


@router.post("/{approval_id}/reject", status_code=status.HTTP_200_OK)
async def reject_request(
    approval_id: uuid.UUID,
    payload: ApprovalDecisionPayload,
    db: AsyncSession = Depends(get_db),
    token: TokenPayload = Depends(require_manager),
) -> dict:
    """Reject a pending request."""
    service = ApprovalService(db)
    return await service.decide(
        approval_id=approval_id,
        approver_id=uuid.UUID(token.sub),
        decision="rejected",
        comments=payload.comments,
    )


@router.post("/delegations", response_model=DelegationRead, status_code=status.HTTP_201_CREATED)
async def create_delegation(
    payload: DelegationCreate,
    db: AsyncSession = Depends(get_db),
    token: TokenPayload = Depends(require_manager),
) -> DelegationRead:
    """Delegate approval authority to another user for a date range."""
    service = ApprovalService(db)
    return await service.create_delegation(
        delegator_id=uuid.UUID(token.sub),
        payload=payload,
    )


@router.get("/delegations", response_model=list[DelegationRead])
async def list_delegations(
    db: AsyncSession = Depends(get_db),
    token: TokenPayload = Depends(require_manager),
) -> list[DelegationRead]:
    """List active delegations created by the current manager."""
    service = ApprovalService(db)
    return await service.list_delegations(delegator_id=uuid.UUID(token.sub))


@router.delete("/delegations/{delegation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_delegation(
    delegation_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    token: TokenPayload = Depends(require_manager),
) -> None:
    """Deactivate an approval delegation."""
    service = ApprovalService(db)
    await service.remove_delegation(
        delegation_id=delegation_id,
        delegator_id=uuid.UUID(token.sub),
    )
