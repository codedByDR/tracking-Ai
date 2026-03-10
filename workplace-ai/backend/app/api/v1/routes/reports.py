"""
Reporting & analytics endpoints (admin only).

Routes:
  GET  /reports/summary          — high-level KPI summary
  GET  /reports/by-category      — request volumes by category
  GET  /reports/by-department    — request volumes by department
  GET  /reports/sla              — SLA compliance metrics
  GET  /reports/export           — export report as CSV or PDF
"""

from __future__ import annotations

from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import TokenPayload, require_admin
from app.db.session import get_db
from app.services.report_service import ReportService

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/summary")
async def get_summary(
    from_date: date | None = Query(None),
    to_date: date | None = Query(None),
    db: AsyncSession = Depends(get_db),
    token: TokenPayload = Depends(require_admin),
) -> dict:
    """Return high-level KPI summary: total requests, avg resolution time, SLA compliance %."""
    service = ReportService(db)
    return await service.get_summary(from_date=from_date, to_date=to_date)


@router.get("/by-category")
async def get_by_category(
    from_date: date | None = Query(None),
    to_date: date | None = Query(None),
    db: AsyncSession = Depends(get_db),
    token: TokenPayload = Depends(require_admin),
) -> list[dict]:
    """Return request counts grouped by category."""
    service = ReportService(db)
    return await service.get_by_category(from_date=from_date, to_date=to_date)


@router.get("/by-department")
async def get_by_department(
    from_date: date | None = Query(None),
    to_date: date | None = Query(None),
    db: AsyncSession = Depends(get_db),
    token: TokenPayload = Depends(require_admin),
) -> list[dict]:
    """Return request counts grouped by requester department."""
    service = ReportService(db)
    return await service.get_by_department(from_date=from_date, to_date=to_date)


@router.get("/sla")
async def get_sla_compliance(
    from_date: date | None = Query(None),
    to_date: date | None = Query(None),
    db: AsyncSession = Depends(get_db),
    token: TokenPayload = Depends(require_admin),
) -> dict:
    """Return SLA compliance metrics: % resolved within SLA, breached count, avg resolution hours."""
    service = ReportService(db)
    return await service.get_sla_compliance(from_date=from_date, to_date=to_date)


@router.get("/export")
async def export_report(
    format: Literal["csv", "pdf"] = Query("csv"),
    from_date: date | None = Query(None),
    to_date: date | None = Query(None),
    department: str | None = Query(None),
    category: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
    token: TokenPayload = Depends(require_admin),
) -> StreamingResponse:
    """Export filtered report as CSV or PDF."""
    service = ReportService(db)
    stream, media_type, filename = await service.export(
        format=format,
        from_date=from_date,
        to_date=to_date,
        department=department,
        category=category,
    )
    return StreamingResponse(
        stream,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
