"""Pydantic schemas for project activity timeline entries."""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict

from app.modules.users.user_schemas import UserSummary


class ActivityLogResponse(BaseModel):
    """Audit event projection for a project's activity timeline."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    project_id: uuid.UUID
    actor_id: Optional[uuid.UUID]
    actor: Optional[UserSummary]
    event_type: str
    summary: str
    created_at: datetime
