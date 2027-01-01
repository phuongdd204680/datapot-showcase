"""Health and database readiness probe endpoints."""

from fastapi import APIRouter, Request, status

from app.core.config import Settings, get_settings
from app.core.database import check_database_connection
from app.core.errors import DomainError
from app.schemas.common import DatabaseHealthResponse, HealthResponse

router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Service liveness health check",
)
def health_check(request: Request) -> HealthResponse:
    """Return service health status for container probes and frontend startup checks."""
    settings: Settings = getattr(request.app.state, "settings", None) or get_settings()
    return HealthResponse(
        status="ok",
        service=settings.app_name,
        version=settings.app_version,
        environment=settings.app_env,
    )


@router.get(
    "/health/db",
    response_model=DatabaseHealthResponse,
    summary="PostgreSQL connectivity readiness check",
)
def database_health_check() -> DatabaseHealthResponse:
    """Verify PostgreSQL connectivity via SQLAlchemy SELECT 1."""
    ok, detail = check_database_connection()
    if not ok:
        raise DomainError(
            code="DATABASE_UNAVAILABLE",
            message="Database connectivity check failed.",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            details={"reason": detail},
        )
    return DatabaseHealthResponse(status="ok", database="connected")
