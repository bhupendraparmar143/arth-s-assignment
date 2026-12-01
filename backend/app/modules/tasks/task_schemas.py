"""Pydantic schemas for task creation, updates, and API responses."""

import enum
import uuid
from datetime import datetime, timezone
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.modules.tasks.task_model import TaskPriority, TaskStatus
from app.modules.users.user_schemas import UserSummary


def _normalize_due_date(value: Optional[datetime]) -> Optional[datetime]:
    """Ensure due_date timestamps carry explicit UTC timezone info when naive."""
    if value is None:
        return None
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value


class TaskCreateRequest(BaseModel):
    """Payload for creating a new task inside a project (status defaults to Todo)."""

    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field(default="", max_length=5000)
    assignee_id: Optional[uuid.UUID] = None
    priority: TaskPriority = TaskPriority.MEDIUM
    due_date: Optional[datetime] = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Task title cannot be empty")
        return cleaned

    @field_validator("description")
    @classmethod
    def clean_description(cls, value: str) -> str:
        return value.strip()

    @field_validator("due_date")
    @classmethod
    def normalize_due_date(cls, value: Optional[datetime]) -> Optional[datetime]:
        return _normalize_due_date(value)


class TaskUpdateRequest(BaseModel):
    """Full replacement payload for PUT /api/tasks/{task_id}."""

    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field(default="", max_length=5000)
    assignee_id: Optional[uuid.UUID] = None
    priority: TaskPriority
    status: TaskStatus
    due_date: Optional[datetime] = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Task title cannot be empty")
        return cleaned

    @field_validator("description")
    @classmethod
    def clean_description(cls, value: str) -> str:
        return value.strip()

    @field_validator("due_date")
    @classmethod
    def normalize_due_date(cls, value: Optional[datetime]) -> Optional[datetime]:
        return _normalize_due_date(value)


class TaskPatchRequest(BaseModel):
    """Partial update payload for PATCH /api/tasks/{task_id}."""

    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=5000)
    assignee_id: Optional[uuid.UUID] = None
    priority: Optional[TaskPriority] = None
    status: Optional[TaskStatus] = None
    due_date: Optional[datetime] = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Task title cannot be empty")
        return cleaned

    @field_validator("description")
    @classmethod
    def clean_description(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        return value.strip()

    @field_validator("due_date")
    @classmethod
    def normalize_due_date(cls, value: Optional[datetime]) -> Optional[datetime]:
        return _normalize_due_date(value)


class TaskResponse(BaseModel):
    """Task API projection including project, creator, assignee, and UX permission hints."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    project_id: uuid.UUID
    project_name: str
    title: str
    description: str
    created_by: uuid.UUID
    creator: UserSummary
    assignee_id: Optional[uuid.UUID]
    assignee: Optional[UserSummary]
    priority: TaskPriority
    status: TaskStatus
    due_date: Optional[datetime]
    can_edit: bool
    can_delete: bool
    created_at: datetime
    updated_at: datetime


class TaskSortField(str, enum.Enum):
    """Supported sort columns for task discovery."""

    CREATED_AT = "created_at"
    UPDATED_AT = "updated_at"
    DUE_DATE = "due_date"
    PRIORITY = "priority"


class SortOrder(str, enum.Enum):
    """Supported sort directions."""

    ASC = "asc"
    DESC = "desc"


class PaginatedTasksResponse(BaseModel):
    """Paginated task collection and metadata."""

    items: list[TaskResponse]
    page: int
    limit: int
    total: int
    total_pages: int
