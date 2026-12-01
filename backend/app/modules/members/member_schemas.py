"""Pydantic schemas for project membership management."""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, field_validator, model_validator

from app.modules.users.user_schemas import UserSummary


class AddMemberRequest(BaseModel):
    """Payload to add an existing registered user by user_id or email."""

    user_id: Optional[uuid.UUID] = None
    email: Optional[EmailStr] = None

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: Optional[EmailStr]) -> Optional[str]:
        if value is None:
            return None
        return str(value).strip().lower()

    @model_validator(mode="after")
    def validate_identifier_present(self) -> "AddMemberRequest":
        if self.user_id is None and self.email is None:
            raise ValueError("Either user_id or email must be provided")
        return self


class MemberResponse(BaseModel):
    """Project member projection with user summary and ownership indicator."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    project_id: uuid.UUID
    user_id: uuid.UUID
    user: UserSummary
    is_owner: bool
    joined_at: datetime
