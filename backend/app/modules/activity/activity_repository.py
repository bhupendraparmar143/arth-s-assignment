"""Repository for ActivityLog queries and persistence primitives."""

import uuid
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.modules.activity.activity_model import ActivityLog


class ActivityRepository:
    """Data-access operations for project audit timeline events."""

    @staticmethod
    def create(
        db: Session,
        *,
        project_id: uuid.UUID,
        actor_id: Optional[uuid.UUID],
        event_type: str,
        summary: str,
    ) -> ActivityLog:
        record = ActivityLog(
            project_id=project_id,
            actor_id=actor_id,
            event_type=event_type,
            summary=summary[:255],
        )
        db.add(record)
        db.flush()
        return record

    @staticmethod
    def list_by_project(
        db: Session,
        project_id: uuid.UUID,
        limit: int = 30,
    ) -> list[ActivityLog]:
        stmt = (
            select(ActivityLog)
            .options(joinedload(ActivityLog.actor))
            .where(ActivityLog.project_id == project_id)
            .order_by(ActivityLog.created_at.desc())
            .limit(limit)
        )
        return list(db.scalars(stmt).all())
