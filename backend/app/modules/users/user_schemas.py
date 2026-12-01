"""Pydantic schemas for user responses and profile updates."""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class UserSummary(BaseModel):
    """Lightweight safe user projection (never exposes password_hash)."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    email: EmailStr


class UserResponse(UserSummary):
    """Full safe user profile projection."""

    created_at: datetime
    updated_at: datetime


class UserUpdateRequest(BaseModel):
    """Payload for updating the authenticated user's profile."""

    name: str = Field(..., min_length=2, max_length=120)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Name must contain at least 2 non-whitespace characters")
        return cleaned
