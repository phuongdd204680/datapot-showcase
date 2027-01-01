"""Demo Persona authentication endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app.core.security import ActorContext, get_current_actor, list_demo_personas
from app.schemas.auth import CurrentActorResponse, DemoPersonaDTO, PersonaListResponse

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.get("/personas", response_model=PersonaListResponse)
def get_demo_personas() -> PersonaListResponse:
    """List allowlisted demo personas for the top-bar switcher."""
    return PersonaListResponse(
        personas=[
            DemoPersonaDTO(
                persona_key=p.persona_key,
                role=p.role,
                display_name=p.display_name,
                subtitle=p.subtitle,
                cohort_type=p.cohort_type,
            )
            for p in list_demo_personas()
        ]
    )


@router.get("/me", response_model=CurrentActorResponse)
def get_me(actor: ActorContext = Depends(get_current_actor)) -> CurrentActorResponse:
    """Return active persona identity resolved from X-Demo-Persona."""
    return CurrentActorResponse(
        persona_key=actor.persona_key,
        role=actor.role,
        display_name=actor.display_name,
        student_id=actor.student_id,
        cohort_type=actor.cohort_type,
        cohort_code=actor.cohort_code,
    )
