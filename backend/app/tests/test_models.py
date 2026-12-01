"""Phase 2 tests verifying database models, constraints, enums, and relationships."""

import pytest
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.database.base import utc_now
from app.database.connection import create_db_engine
from app.modules.auth.auth_model import RevokedToken
from app.modules.members.member_model import ProjectMember
from app.modules.projects.project_model import Project
from app.modules.tasks.task_model import Task, TaskPriority, TaskStatus
from app.modules.users.user_model import User


@pytest.fixture()
def db_session():
    """Create an isolated in-memory SQLite database with FK enforcement enabled."""
    engine = create_db_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    session = TestingSession()
    try:
        yield session, engine
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_all_expected_tables_exist(db_session) -> None:
    _session, engine = db_session
    inspector = inspect(engine)
    tables = set(inspector.get_table_names())
    assert {"users", "projects", "project_members", "tasks", "revoked_tokens"}.issubset(tables)


def test_unique_email_and_membership_constraints(db_session) -> None:
    session, _engine = db_session
    user1 = User(name="Alice", email="alice@example.com", password_hash="hashed")
    session.add(user1)
    session.commit()

    duplicate_user = User(name="Alice 2", email="alice@example.com", password_hash="hashed")
    session.add(duplicate_user)
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()

    project = Project(name="Core Platform", description="Platform MVP", owner_id=user1.id)
    session.add(project)
    session.flush()

    m1 = ProjectMember(project_id=project.id, user_id=user1.id)
    session.add(m1)
    session.commit()

    duplicate_member = ProjectMember(project_id=project.id, user_id=user1.id)
    session.add(duplicate_member)
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()


def test_task_defaults_relationships_and_project_cascade(db_session) -> None:
    session, _engine = db_session
    owner = User(name="Owner", email="owner@example.com", password_hash="hashed")
    member = User(name="Member", email="member@example.com", password_hash="hashed")
    session.add_all([owner, member])
    session.flush()

    project = Project(name="ARTH", description="PM App", owner_id=owner.id)
    session.add(project)
    session.flush()

    session.add_all([
        ProjectMember(project_id=project.id, user_id=owner.id),
        ProjectMember(project_id=project.id, user_id=member.id),
    ])

    task = Task(
        project_id=project.id,
        title="Setup DB",
        description="Configure SQLAlchemy models",
        created_by=owner.id,
        assignee_id=member.id,
    )
    session.add(task)
    session.commit()
    session.refresh(task)

    assert task.status == TaskStatus.TODO
    assert task.priority == TaskPriority.MEDIUM
    assert task.creator.id == owner.id
    assert task.assignee.id == member.id
    assert len(project.members) == 2
    assert len(project.tasks) == 1

    # Deleting project must cascade to members and tasks
    session.delete(project)
    session.commit()
    assert session.query(ProjectMember).count() == 0
    assert session.query(Task).count() == 0


def test_revoked_token_unique_jti(db_session) -> None:
    session, _engine = db_session
    user = User(name="Bob", email="bob@example.com", password_hash="hashed")
    session.add(user)
    session.flush()

    t1 = RevokedToken(jti="jti-123", user_id=user.id, expires_at=utc_now())
    session.add(t1)
    session.commit()

    t2 = RevokedToken(jti="jti-123", user_id=user.id, expires_at=utc_now())
    session.add(t2)
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()
