"""Pydantic schemas for project creation, update, and API responses."""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.modules.users.user_schemas import UserSummary


class _ProjectInputMixin(BaseModel):
    name: str = Field(..., min_length=2, max_length=150)
    description: str = Field(default="", max_length=5000)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Project name must contain at least 2 non-whitespace characters")
        return cleaned

    @field_validator("description")
    @classmethod
    def clean_description(cls, value: str) -> str:
        return value.strip()


class ProjectCreateRequest(_ProjectInputMixin):
    """Payload for creating a new project."""


class ProjectUpdateRequest(_ProjectInputMixin):
    """Payload for updating project details."""


class ProjectResponse(BaseModel):
    """Project API representation with owner summary and member/task counts."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    description: str
    owner_id: uuid.UUID
    owner: UserSummary
    member_count: int
    task_count: int
    is_owner: bool
    created_at: datetime
    updated_at: datetime
