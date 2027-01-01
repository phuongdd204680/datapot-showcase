"""Dashboard statistics endpoints for Student and Admin workspaces."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import ActorContext, require_admin, require_student
from app.schemas.stats import AdminStatsResponse, StudentStatsResponse
from app.services.stats_service import StatsService

router = APIRouter(prefix="/stats", tags=["Dashboard Stats"])


@router.get("/student", response_model=StudentStatsResponse)
def get_student_stats(
    actor: ActorContext = Depends(require_student),
    db: Session = Depends(get_db),
) -> StudentStatsResponse:
    """Return KPIs, showcase points, and earned digital badges for the active Student."""
    data = StatsService(db).get_student_stats(actor)
    return StudentStatsResponse(**data)


@router.get("/admin", response_model=AdminStatsResponse)
def get_admin_stats(
    _actor: ActorContext = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AdminStatsResponse:
    """Return moderation overview KPIs, 8-state funnel, and governance metrics."""
    data = StatsService(db).get_admin_stats()
    return AdminStatsResponse(**data)
