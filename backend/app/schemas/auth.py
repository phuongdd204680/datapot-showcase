"""Pydantic v2 DTO schemas for Demo Persona auth endpoints."""

from __future__ import annotations

import uuid

from pydantic import BaseModel, ConfigDict

from app.core.enums import CohortType, UserRole


class DemoPersonaDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    persona_key: str
    role: UserRole
    display_name: str
    subtitle: str
    cohort_type: CohortType | None = None


class PersonaListResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    personas: list[DemoPersonaDTO]


class CurrentActorResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    persona_key: str
    role: UserRole
    display_name: str
    student_id: uuid.UUID | None = None
    cohort_type: CohortType | None = None
    cohort_code: str | None = None
