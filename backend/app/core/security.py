"""Demo Persona authentication resolver and strict server-side RBAC/ownership guards."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from fastapi import Depends, Header, Query, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.enums import CohortType, UserRole
from app.core.errors import DomainError
from app.core.logging import actor_persona_ctx, actor_role_ctx
from app.models.student import Student


@dataclass(frozen=True)
class DemoPersonaDefinition:
    persona_key: str
    role: UserRole
    display_name: str
    subtitle: str
    cohort_type: CohortType | None = None


@dataclass(frozen=True)
class ActorContext:
    persona_key: str
    role: UserRole
    display_name: str
    student_id: uuid.UUID | None = None
    cohort_type: CohortType | None = None
    cohort_code: str | None = None


DEMO_PERSONA_REGISTRY: dict[str, DemoPersonaDefinition] = {
    "public-visitor": DemoPersonaDefinition(
        persona_key="public-visitor",
        role=UserRole.PUBLIC,
        display_name="Public Visitor",
        subtitle="Unauthenticated gallery visitor",
    ),
    "student-open-01": DemoPersonaDefinition(
        persona_key="student-open-01",
        role=UserRole.STUDENT,
        display_name="Nguyễn Minh Anh",
        subtitle="Open Cohort · PBI-K42",
        cohort_type=CohortType.OPEN,
    ),
    "student-corp-01": DemoPersonaDefinition(
        persona_key="student-corp-01",
        role=UserRole.STUDENT,
        display_name="Trần Hoàng Nam",
        subtitle="Corporate Cohort · FAB-DN-08",
        cohort_type=CohortType.CORPORATE,
    ),
    "admin-mod-01": DemoPersonaDefinition(
        persona_key="admin-mod-01",
        role=UserRole.ADMIN,
        display_name="Lê Thu Hà",
        subtitle="Datapot Product & Academic Moderator",
    ),
}


def list_demo_personas() -> list[DemoPersonaDefinition]:
    """Return ordered list of allowed demo personas."""
    return list(DEMO_PERSONA_REGISTRY.values())


def get_current_actor(
    request: Request,
    x_demo_persona: str | None = Header(default=None, alias="X-Demo-Persona"),
    persona: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> ActorContext:
    """Resolve X-Demo-Persona into a verified ActorContext (fail-closed on unknown keys)."""
    settings = get_settings()
    raw_persona = (x_demo_persona or "").strip() or (persona or "").strip()
    persona_key = raw_persona or "public-visitor"

    if (
        not settings.demo_auth_enabled or settings.app_env.strip().lower() == "production"
    ) and persona_key != "public-visitor":
        raise DomainError(
            code="DEMO_AUTH_DISABLED",
            message="Demo persona authentication is disabled in this environment.",
            status_code=status.HTTP_401_UNAUTHORIZED,
        )

    if persona_key == "public-visitor":
        actor = ActorContext(
            persona_key="public-visitor",
            role=UserRole.PUBLIC,
            display_name="Public Visitor",
        )
        actor_persona_ctx.set(actor.persona_key)
        actor_role_ctx.set(actor.role.value)
        request.state.actor_role = actor.role.value
        return actor

    if persona_key == "admin-mod-01":
        defn = DEMO_PERSONA_REGISTRY[persona_key]
        actor = ActorContext(
            persona_key=defn.persona_key,
            role=UserRole.ADMIN,
            display_name=defn.display_name,
        )
        actor_persona_ctx.set(actor.persona_key)
        actor_role_ctx.set(actor.role.value)
        request.state.actor_role = actor.role.value
        return actor

    # Check seeded student personas in DB (supports demo personas + additional seeded students)
    student = db.scalar(select(Student).where(Student.persona_key == persona_key))
    if student is not None:
        actor = ActorContext(
            persona_key=student.persona_key,
            role=UserRole.STUDENT,
            display_name=student.full_name,
            student_id=student.id,
            cohort_type=CohortType(student.cohort_type),
            cohort_code=student.cohort_code,
        )
        actor_persona_ctx.set(actor.persona_key)
        actor_role_ctx.set(actor.role.value)
        request.state.actor_role = actor.role.value
        return actor

    raise DomainError(
        code="UNKNOWN_DEMO_PERSONA",
        message=f"Unknown or unseeded X-Demo-Persona '{persona_key}'.",
        status_code=status.HTTP_401_UNAUTHORIZED,
        details={"persona_key": persona_key},
    )


def require_student(actor: ActorContext = Depends(get_current_actor)) -> ActorContext:
    """Guard requiring an authenticated STUDENT persona."""
    if actor.role != UserRole.STUDENT or actor.student_id is None:
        raise DomainError(
            code="FORBIDDEN_STUDENT_REQUIRED",
            message="This action requires a Student persona.",
            status_code=status.HTTP_403_FORBIDDEN,
            details={"current_role": actor.role.value},
        )
    return actor


def require_admin(actor: ActorContext = Depends(get_current_actor)) -> ActorContext:
    """Guard requiring an authenticated ADMIN moderator persona."""
    if actor.role != UserRole.ADMIN:
        raise DomainError(
            code="FORBIDDEN_ADMIN_REQUIRED",
            message="This action requires an Admin Moderator persona.",
            status_code=status.HTTP_403_FORBIDDEN,
            details={"current_role": actor.role.value},
        )
    return actor


def verify_owner_or_admin(actor: ActorContext, owner_student_id: uuid.UUID) -> None:
    """Allow either the owning student or an admin moderator; reject everyone else."""
    if actor.role == UserRole.ADMIN:
        return
    if actor.role == UserRole.STUDENT and actor.student_id == owner_student_id:
        return
    raise DomainError(
        code="FORBIDDEN_NOT_OWNER",
        message="You do not have permission to access this project or submission.",
        status_code=status.HTTP_403_FORBIDDEN,
    )


def verify_strict_owner(actor: ActorContext, owner_student_id: uuid.UUID) -> None:
    """Allow strictly the owning student (even admins receive 403)."""
    if actor.role == UserRole.ADMIN:
        raise DomainError(
            code="ADMIN_CONTENT_EDIT_FORBIDDEN",
            message=(
                "Admins cannot directly edit or sign consent for student-authored content. "
                "Use the Request Revision workflow instead."
            ),
            status_code=status.HTTP_403_FORBIDDEN,
        )
    if actor.role != UserRole.STUDENT or actor.student_id != owner_student_id:
        raise DomainError(
            code="FORBIDDEN_NOT_OWNER",
            message="Only the owning student can perform this action.",
            status_code=status.HTTP_403_FORBIDDEN,
        )
