# ARTH — Project Management Platform

> A production-grade, multi-user Project Management Platform inspired by Jira and Trello, built with **FastAPI**, **SQLAlchemy**, **PostgreSQL**, **React (Vite + Tailwind CSS)**, **Docker Compose**, and **Centralized Policy-Based Access Control (PBAC)**.

---

## Project Status Tracker

Status legend:
- **Planned** — Scoped and specified; implementation not yet started.
- **In Progress** — Actively being implemented.
- **Completed** — Implementation finished; awaiting verification/testing.
- **Tested** — Automated/manual tests executed and passing.
- **Verified** — Reviewed against acceptance criteria and confirmed end-to-end.

| Phase | Name | Status |
| :--- | :--- | :--- |
| **Phase 0** | Requirement Analysis and Project Blueprint | **Verified** |
| **Phase 1** | Project Initialization and Foundation | **Verified** |
| **Phase 2** | Database Models and Migrations | **Verified** |
| **Phase 3** | Authentication and User Module | **Verified** |
| **Phase 4** | Centralized PBAC Engine | **Verified** |
| **Phase 5** | Project Management Module | **Verified** |
| **Phase 6** | Project Membership Module | **Verified** |
| **Phase 7** | Task Management Module | **Verified** |
| **Phase 8** | Search, Filters and Pagination | **Verified** |
| **Phase 9** | Dashboard and Statistics | **Verified** |
| **Phase 10** | Frontend Foundation and Authentication | **Verified** |
| **Phase 11** | Project and Membership Frontend | **Verified** |
| **Phase 12** | Task Management Frontend | **Verified** |
| **Phase 13** | Testing and Integration | **Tested** *(Browser UI check manual/pending Chrome DevTools)* |
| **Phase 14** | Docker and Deployment Readiness | **Completed** *(Pending Docker Engine Run)* |
| **Phase 15** | Documentation and Submission | **Verified** |
| **Phase 16** | Final Review and Verification | **Verified** *(Docker & Browser UI pending host tools)* |
| **Phase 17** | Optional Bonus Enhancements | **Verified** *(YAML PBAC, Activity Timeline, CI/CD)* |

---

## 1. Project Overview

The **ARTH Project Management Platform** is a full-stack web application designed to help teams organize projects, manage project membership, track tasks across workflow stages (`Todo`, `In Progress`, `Completed`), and monitor progress through an access-aware dashboard.

Rather than relying on Role-Based Access Control (RBAC), every protected operation on projects and tasks is governed by a **centralized Policy-Based Access Control (PBAC)** engine (`authorize(user, action, resource)`) that evaluates the requesting user, the requested action, and the target resource's ownership, membership, creator/assignee attributes, and state preconditions.

### Intended Users
- **Project Owners**: Users who create projects, manage project metadata and membership, oversee progress, and delete eligible `Todo` tasks or entire projects.
- **Project Members**: Collaborators added to projects who view project details, create tasks, and update tasks they created or are assigned to.

---

## 2. Business Problem

Modern engineering and product teams need a lightweight, secure, multi-user workspace to coordinate work without coarse-grained global roles (such as global `Admin` or `Manager`) granting unintended access across unrelated projects. Specifically, the platform solves:

1. **Multi-tenant Project Isolation**: Users must only discover, inspect, and operate on projects to which they belong.
2. **Fine-grained Attribute & State Authorization**: Permissions depend on contextual relationships (project owner vs. project member, task creator vs. task assignee) and resource state (e.g., tasks can only be deleted in `Todo` status by the project owner; tasks can only be marked `Completed` when assigned and fully specified).
3. **Actionable Visibility & Task Discovery**: Teams need keyword search, status/priority filtering, pagination, and real-time scoped dashboard metrics without leaking data from inaccessible projects.

---

## 3. Project Objectives

1. Deliver a clean, modular, **feature-based architecture** across both backend (FastAPI) and frontend (React + Vite).
2. Implement secure **JWT authentication** with bcrypt/Argon2 password hashing and explicit logout handling.
3. Enforce all **seven mandatory PBAC policies** through a centralized authorization layer decoupled from routes and business logic (**zero RBAC**).
4. Design a normalized **PostgreSQL** relational schema managed via **SQLAlchemy ORM** and **Alembic** migrations.
5. Build a responsive, API-connected **React** SaaS interface with Kanban-style task management, search, filtering, pagination, and dashboard analytics.
6. Verify correctness via **Pytest** automated unit/API/PBAC tests and package the entire stack with **Docker** and **Docker Compose** (`docker compose up --build`).

---

## 4. Technology Stack

| Layer | Technology | Justification |
| :--- | :--- | :--- |
| **Backend Framework** | Python 3.11+ & FastAPI | High performance, async-ready, Pydantic validation, dependency injection, automatic OpenAPI/Swagger docs. |
| **ORM & Migrations** | SQLAlchemy 2.x & Alembic | Mature relational modeling, explicit schema versioning, PostgreSQL constraint/index support. |
| **Database** | PostgreSQL 16 | ACID-compliant relational database with native UUID, Enum, FK cascade, and indexing support. |
| **Validation** | Pydantic v2 & `pydantic-settings` | Strict request/response validation and typed environment configuration. |
| **Authentication** | PyJWT / `python-jose` & `pwdlib`/`passlib` (`bcrypt` or `argon2`) | Industry-standard stateless signed tokens and salted adaptive password hashing. |
| **Testing** | Pytest & `httpx` / FastAPI `TestClient` | Comprehensive unit, API, and PBAC policy verification. |
| **Frontend** | React.js (JavaScript) + Vite | Fast HMR build tooling and component-driven UI. |
| **Routing & HTTP** | React Router v6 & Axios | Protected client routes and centralized request/response interceptors. |
| **Styling** | Tailwind CSS | Consistent, responsive utility-first SaaS UI styling. |
| **State Management** | React Context API | Lightweight global authentication and notification state without Redux boilerplate. |
| **Containerization** | Docker & Docker Compose | Reproducible single-command startup (`docker compose up --build`) with persistent DB storage. |
| **API Documentation** | Swagger UI (`/docs`) & ReDoc (`/redoc`) | Built-in interactive OpenAPI documentation (plus exportable OpenAPI JSON / Postman collection). |

---

## 5. Functional Requirements

### 5.1 Authentication & User Profile (`Planned`)
- User registration (`name`, `email`, `password`) with email format validation, uniqueness enforcement, password strength validation, and secure hashing.
- User login (`email`, `password`) returning a signed JWT access token and safe user payload (never exposing `password_hash`).
- User logout endpoint and token invalidation strategy.
- Authenticated user retrieval (`GET /api/auth/me`) and profile viewing/updating (`GET /api/users/me`, user lookup for member addition).
- Route-level protection rejecting missing, malformed, revoked, or expired JWTs with `401 Unauthorized`.

### 5.2 Project Management (`Planned`)
- Create project (`name`, `description`), automatically setting `owner_id` to the current user and creating an initial `ProjectMember` record.
- List accessible projects (filtered strictly to projects where the current user has membership).
- View project details (enforcing Policy 1: Project Visibility).
- Update project details (enforcing Policy 2: Project Update — owner only).
- Delete project (enforcing Policy 3: Project Delete — owner only, cascading dependent members and tasks).

### 5.3 Project Membership Management (`Planned`)
- Add an existing registered user to a project by `email` or `user_id` (owner only, duplicate membership prevented with `409 Conflict`).
- List project members (accessible to project members).
- Remove a project member (owner only; owner cannot be removed; tasks assigned to the removed member within that project are unassigned).

### 5.4 Task Management (`Planned`)
- Create task within a project (`title`, `description`, optional `assignee_id`, `priority`, optional `due_date`; default status `Todo`; enforcing Policy 4: Task Creation).
- Enforce that any `assignee_id` is a member of the task's project.
- List tasks within a project or across all accessible projects.
- View individual task details (restricted to members of the task's project).
- Update task (`PUT`/`PATCH`, including title, description, assignee, priority, due date, and status; enforcing Policy 5: Task Update and Policy 7: Task Completion when marking `Completed`).
- Delete task (enforcing Policy 6: Task Delete — status must be `Todo` AND requester must be project owner).

### 5.5 Search, Filtering, Sorting & Pagination (`Planned`)
- Keyword search across task `title` and `description` (`search`).
- Filter by `status` (`Todo`, `In Progress`, `Completed`), `priority` (`Low`, `Medium`, `High`), and `project_id`.
- Combine search, filters, sorting (`created_at`, `due_date`, `priority`), and pagination (`page`, `limit`).
- Return pagination metadata (`items`, `page`, `limit`, `total`, `total_pages`).
- Restrict all query results strictly to projects where the requesting user is a member.

### 5.6 Dashboard & Statistics (`Planned`)
- Provide scoped statistics for the authenticated user:
  - `total_projects` (projects the user belongs to)
  - `active_projects` (accessible projects with at least one task not in `Completed` status)
  - `total_tasks` (tasks across accessible projects)
  - `todo_tasks`, `in_progress_tasks`, `completed_tasks`, `pending_tasks` (`todo_tasks + in_progress_tasks`)
  - `assigned_to_me_tasks` (tasks in accessible projects where `assignee_id == current_user.id`)
  - `recent_projects` and `recent_tasks`
- All metrics strictly respect project visibility.

### 5.7 Bonus Features (`Planned — Phase 17 Only`)
Deferred until all mandatory requirements are implemented, tested, and verified:
- Configurable PBAC policies via JSON/YAML rule definitions.
- Audit logging & project activity timeline.
- Refresh tokens with rotation/revocation.
- GitHub Actions CI/CD workflow.
- Optional drag-and-drop Kanban enhancements, email notifications, Redis caching, background jobs, WebSockets.

---

## 6. Non-Functional Requirements

- **Security**: Salted bcrypt/Argon2 password hashing; HMAC-SHA256 signed JWTs with expiration (`exp`), issued-at (`iat`), subject (`sub`), and token ID (`jti`); zero secrets in Git; strict CORS configuration; safe error messages without stack traces or SQL leaks.
- **Authorization Integrity**: Centralized PBAC only (RBAC strictly prohibited); backend enforcement is authoritative regardless of frontend UI state.
- **Maintainability & Clean Architecture**: Feature-based modular organization; thin routes, service-layer orchestration, repository-layer queries, Pydantic schemas, Python type hints.
- **Reliability & Observability**: Structured application logging, centralized exception handlers, PostgreSQL health checks, reproducible Alembic migrations.
- **Usability**: Responsive desktop/mobile UI, clear loading/empty/error states, inline form validation, confirmation dialogs before destructive actions.
- **Portability**: Single-command containerized execution via `docker compose up --build`.

---

## 7. System Architecture

```mermaid
flowchart LR
    User["Browser / Client"] -->|"HTTP (Port 5173 / 80)"| FE["React + Vite Frontend\n(Axios + Router + Context)"]
    FE -->|"REST JSON + Bearer JWT\n(/api/*)"| BE["FastAPI Backend\n(Uvicorn, Port 8000)"]
    BE -->|"Auth Dependency"| JWT["JWT Verification\n& Revocation Check"]
    BE -->|"Service Layer"| PBAC["Centralized PBAC Engine\nauthorize(user, action, resource)"]
    BE -->|"SQLAlchemy ORM"| DB[("PostgreSQL 16\nPersistent Volume")]
```

### Request Lifecycle & Shared Transaction Strategy
1. **Frontend** sends a REST request via Axios with `Authorization: Bearer <token>` attached by a request interceptor.
2. **FastAPI Router** validates path/query/body inputs with Pydantic schemas and resolves `current_user` via `get_current_user` dependency.
3. **Service Layer** executes a deterministic pipeline inside a single database transaction boundary:
   - Fetch target resource (raise `404 Not Found` if missing)
   - Load authoritative authorization context from the database (never trusting frontend-supplied ownership/membership flags)
   - Evaluate centralized PBAC (`authorize(user, action, resource, context)`) against the **existing** resource before any mutation
   - Validate business rules and proposed candidate state (e.g., member-only task assignment, Policy 7 completion preconditions when transitioning to `Completed`)
   - Perform repository operations (using `session.flush()` when intermediate IDs are needed)
   - Commit transaction on success, or roll back atomically on any exception
4. **Centralized Exception Handlers** translate domain/authorization/validation/database errors into standardized JSON responses with proper HTTP status codes.

See [docs/architecture.md](file:///d:/Bhupendra/backup/d-b/ARTH/docs/architecture.md) for deeper architectural diagrams, transaction management, security considerations, and data integrity rules.

---

## 8. Backend Architecture

The backend enforces a strict **feature-based modular architecture**:
- **Core (`app/core/`)**: Settings (`pydantic-settings`), JWT/password security utilities, FastAPI dependencies (`get_db`, `get_current_user`), centralized exception classes and handlers, structured logging.
- **Database (`app/database/`)**: SQLAlchemy engine, declarative `Base`, `SessionLocal` factory, session lifecycle dependency with explicit commit/rollback boundaries.
- **Authorization (`app/authorization/`)**: Dedicated PBAC module completely separated from routes and feature business logic.
- **Modules (`app/modules/<feature>/`)**: Each business domain (`users`, `auth`, `projects`, `members`, `tasks`, `dashboard`) owns its own model, schemas, routes, service, and repository files using standard Python underscore naming (`<feature>_model.py`, `<feature>_schemas.py`, etc.).

### Layer Responsibilities
| File Role | Responsibility | Rules |
| :--- | :--- | :--- |
| `*_model.py` | SQLAlchemy ORM table definitions, FKs, constraints, indexes, relationships | No HTTP or business validation logic. |
| `*_schemas.py` | Pydantic request/response DTOs & field validation | Never expose `password_hash` or raw tokens. |
| `*_routes.py` | Thin HTTP endpoints, status codes, FastAPI `Depends()` wiring | No raw SQL, no scattered `if owner_id == ...` checks. |
| `*_service.py` | Business logic, atomic transactions, PBAC `authorize(...)` calls | Orchestrates repositories & policies. |
| `*_repository.py` | SQLAlchemy queries and persistence primitives | Reusable data-access methods (`flush` without premature `commit`). |

---

## 9. Frontend Architecture

The frontend uses **React.js (JavaScript)** with **Vite**, **React Router**, **Axios**, and **Tailwind CSS**, organized by business feature:
- **`app/`**: Root `App.jsx` and declarative route definitions (`router.jsx` with `ProtectedRoute` and `PublicOnlyRoute`).
- **`services/`**: Shared Axios instance (`api.js`) with base URL from `VITE_API_BASE_URL` and request/response interceptors (`interceptors.js`) for JWT injection and `401` session expiration handling.
- **`context/`**: `AuthContext` (user state, login, register, logout, session bootstrap via `/api/auth/me`) and toast/feedback context.
- **`components/`**: Reusable UI primitives (`Button`, `Modal`, `ConfirmDialog`, `Badge`, `Spinner`, `EmptyState`, `ErrorAlert`, `Pagination`, form inputs, `Navbar`, `Sidebar`).
- **`features/`**: Self-contained modules for `auth`, `dashboard`, `projects`, `members`, and `tasks` (each containing its feature `components/`, `pages/`, `services/`, and `hooks/`).

> **Security Note**: Conditional rendering in the UI (e.g., hiding Edit/Delete buttons for non-owners or non-creators) is strictly for UX clarity. All authorization is authoritatively enforced on the backend via PBAC.

---

## 10. Feature-Based Directory Structure

```text
arth-project-management-platform/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py
│   │   │   ├── security.py
│   │   │   ├── dependencies.py
│   │   │   ├── exceptions.py
│   │   │   ├── responses.py
│   │   │   └── logging.py
│   │   ├── database/
│   │   │   ├── __init__.py
│   │   │   ├── connection.py
│   │   │   ├── base.py
│   │   │   └── session.py
│   │   ├── authorization/
│   │   │   ├── __init__.py
│   │   │   ├── policy_engine.py
│   │   │   ├── authorization_errors.py
│   │   │   ├── project_policies.py
│   │   │   └── task_policies.py
│   │   ├── modules/
│   │   │   ├── __init__.py
│   │   │   ├── users/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── user_model.py
│   │   │   │   ├── user_schemas.py
│   │   │   │   ├── user_routes.py
│   │   │   │   ├── user_service.py
│   │   │   │   └── user_repository.py
│   │   │   ├── auth/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── auth_model.py          # RevokedToken model for logout invalidation
│   │   │   │   ├── auth_schemas.py
│   │   │   │   ├── auth_routes.py
│   │   │   │   ├── auth_service.py
│   │   │   │   └── auth_repository.py
│   │   │   ├── projects/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── project_model.py
│   │   │   │   ├── project_schemas.py
│   │   │   │   ├── project_routes.py
│   │   │   │   ├── project_service.py
│   │   │   │   └── project_repository.py
│   │   │   ├── members/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── member_model.py
│   │   │   │   ├── member_schemas.py
│   │   │   │   ├── member_routes.py
│   │   │   │   ├── member_service.py
│   │   │   │   └── member_repository.py
│   │   │   ├── tasks/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── task_model.py
│   │   │   │   ├── task_schemas.py
│   │   │   │   ├── task_routes.py
│   │   │   │   ├── task_service.py
│   │   │   │   └── task_repository.py
│   │   │   └── dashboard/
│   │   │       ├── __init__.py
│   │   │       ├── dashboard_schemas.py
│   │   │       ├── dashboard_routes.py
│   │   │       ├── dashboard_service.py
│   │   │       └── dashboard_repository.py
│   │   └── tests/
│   │       ├── __init__.py
│   │       ├── conftest.py
│   │       ├── test_auth.py
│   │       ├── test_users.py
│   │       ├── test_authorization.py
│   │       ├── test_projects.py
│   │       ├── test_members.py
│   │       ├── test_tasks.py
│   │       └── test_dashboard.py
│   ├── alembic/
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions/
│   ├── alembic.ini
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── app/
│   │   │   ├── App.jsx
│   │   │   └── router.jsx
│   │   ├── components/
│   │   │   ├── common/
│   │   │   ├── forms/
│   │   │   └── layout/
│   │   ├── features/
│   │   │   ├── auth/
│   │   │   │   ├── components/
│   │   │   │   ├── pages/
│   │   │   │   ├── services/
│   │   │   │   └── hooks/
│   │   │   ├── dashboard/
│   │   │   │   ├── components/
│   │   │   │   ├── pages/
│   │   │   │   ├── services/
│   │   │   │   └── hooks/
│   │   │   ├── projects/
│   │   │   │   ├── components/
│   │   │   │   ├── pages/
│   │   │   │   ├── services/
│   │   │   │   └── hooks/
│   │   │   ├── members/
│   │   │   │   ├── components/
│   │   │   │   ├── pages/
│   │   │   │   ├── services/
│   │   │   │   └── hooks/
│   │   │   └── tasks/
│   │   │       ├── components/
│   │   │       ├── pages/
│   │   │       ├── services/
│   │   │       └── hooks/
│   │   ├── layouts/
│   │   ├── services/
│   │   │   ├── api.js
│   │   │   └── interceptors.js
│   │   ├── context/
│   │   ├── hooks/
│   │   ├── utils/
│   │   ├── assets/
│   │   ├── main.jsx
│   │   └── index.css
│   ├── index.html
│   ├── package.json
│   ├── tailwind.config.js
│   ├── vite.config.js
│   ├── Dockerfile
│   └── .env.example
├── docs/
│   ├── architecture.md
│   └── screenshots/
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

> **Naming Convention**: Backend feature modules follow standard Python underscore naming (`user_model.py`, `user_schemas.py`, `user_routes.py`, `user_service.py`, `user_repository.py`) for clean, idiomatic Python imports.

---

## 11. Database Schema

All primary keys use **UUID v4**. Timestamps are stored as timezone-aware UTC `TIMESTAMP WITH TIME ZONE`.

### Table 1: `users`
| Column | Type | Constraints / Indexes | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK`, default `uuid4` | Unique user identifier |
| `name` | `VARCHAR(120)` | `NOT NULL` | Display name |
| `email` | `VARCHAR(255)` | `UNIQUE`, `NOT NULL`, `INDEX` | Login email (stored normalized lowercase) |
| `password_hash` | `VARCHAR(255)` | `NOT NULL` | Salted bcrypt/Argon2 password hash |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, default `now()` | Account creation time |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL`, default `now()` | Last profile update time |

### Table 2: `projects`
| Column | Type | Constraints / Indexes | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK`, default `uuid4` | Unique project identifier |
| `name` | `VARCHAR(150)` | `NOT NULL` | Project title |
| `description` | `TEXT` | `NOT NULL`, default `""` | Project summary/details |
| `owner_id` | `UUID` | `FK -> users.id` (`ON DELETE RESTRICT`), `NOT NULL`, `INDEX` | Project creator/owner |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, default `now()` | Creation timestamp |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL`, default `now()` | Last update timestamp |

### Table 3: `project_members`
| Column | Type | Constraints / Indexes | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK`, default `uuid4` | Membership record ID |
| `project_id` | `UUID` | `FK -> projects.id` (`ON DELETE CASCADE`), `NOT NULL`, `INDEX` | Associated project |
| `user_id` | `UUID` | `FK -> users.id` (`ON DELETE CASCADE`), `NOT NULL`, `INDEX` | Member user |
| `joined_at` | `TIMESTAMPTZ` | `NOT NULL`, default `now()` | Timestamp added to project |
| *Unique Constraint* | `uq_project_member` | `UNIQUE (project_id, user_id)` | Prevents duplicate membership |

### Table 4: `tasks`
| Column | Type | Constraints / Indexes | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK`, default `uuid4` | Unique task identifier |
| `project_id` | `UUID` | `FK -> projects.id` (`ON DELETE CASCADE`), `NOT NULL`, `INDEX` | Owning project |
| `title` | `VARCHAR(200)` | `NOT NULL` | Task headline |
| `description` | `TEXT` | `NOT NULL`, default `""` | Task details |
| `created_by` | `UUID` | `FK -> users.id` (`ON DELETE RESTRICT`), `NOT NULL`, `INDEX` | Task creator |
| `assignee_id` | `UUID` | `FK -> users.id` (`ON DELETE SET NULL`), `NULLABLE`, `INDEX` | Assigned project member |
| `priority` | `ENUM('Low','Medium','High')` | `NOT NULL`, default `'Medium'`, `INDEX` | Task priority |
| `status` | `ENUM('Todo','In Progress','Completed')` | `NOT NULL`, default `'Todo'`, `INDEX` | Task workflow status |
| `due_date` | `TIMESTAMPTZ` | `NULLABLE` | Optional task deadline |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL`, default `now()` | Creation timestamp |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL`, default `now()` | Last update timestamp |

### Table 5: `revoked_tokens` *(Supporting Logout Strategy)*
| Column | Type | Constraints / Indexes | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK`, default `uuid4` | Record ID |
| `jti` | `VARCHAR(64)` | `UNIQUE`, `NOT NULL`, `INDEX` | JWT unique token ID |
| `user_id` | `UUID` | `FK -> users.id` (`ON DELETE CASCADE`), `NOT NULL` | Token owner |
| `expires_at` | `TIMESTAMPTZ` | `NOT NULL`, `INDEX` | Original JWT expiry for cleanup |
| `revoked_at` | `TIMESTAMPTZ` | `NOT NULL`, default `now()` | Logout timestamp |

---

## 12. Entity Relationships

```mermaid
erDiagram
    USERS ||--o{ PROJECTS : "owns (owner_id)"
    USERS ||--o{ PROJECT_MEMBERS : "belongs to"
    PROJECTS ||--o{ PROJECT_MEMBERS : "has members"
    PROJECTS ||--o{ TASKS : "contains"
    USERS ||--o{ TASKS : "creates (created_by)"
    USERS ||--o{ TASKS : "assigned to (assignee_id)"
    USERS ||--o{ REVOKED_TOKENS : "revokes"

    USERS {
        uuid id PK
        string name
        string email UK
        string password_hash
        timestamptz created_at
        timestamptz updated_at
    }
    PROJECTS {
        uuid id PK
        string name
        text description
        uuid owner_id FK
        timestamptz created_at
        timestamptz updated_at
    }
    PROJECT_MEMBERS {
        uuid id PK
        uuid project_id FK
        uuid user_id FK
        timestamptz joined_at
    }
    TASKS {
        uuid id PK
        uuid project_id FK
        string title
        text description
        uuid created_by FK
        uuid assignee_id FK
        enum priority
        enum status
        timestamptz due_date
        timestamptz created_at
        timestamptz updated_at
    }
```

- **User → Project (1:N)**: One user can own many projects; each project has exactly one owner.
- **User ↔ Project via `project_members` (M:N)**: A user can belong to many projects, and a project can have many members. The project owner is automatically inserted into `project_members` upon project creation.
- **Project → Task (1:N)**: A project contains many tasks; deleting a project cascades to delete its memberships and tasks.
- **User → Task (`created_by` 1:N, `assignee_id` 1:N)**: Every task tracks its creator (`NOT NULL`) and optional assignee (`NULLABLE`, restricted to project members).

---

## 13. Authentication Workflow

1. **Registration (`POST /api/auth/register`)**:
   - Validates `name`, `email`, and `password` (minimum 8 chars, mixed character requirements).
   - Normalizes email to lowercase and checks uniqueness (`409 Conflict` if duplicate).
   - Hashes password with `bcrypt` (cost factor 12) or `Argon2id`. Plain-text passwords are never logged or persisted.
   - Persists user and returns sanitized user DTO (`201 Created`).
2. **Login (`POST /api/auth/login`)**:
   - Looks up user by email and verifies password hash using constant-time comparison.
   - Rejects invalid credentials with `401 Unauthorized`.
   - Issues a signed JWT (`HS256`) containing `sub` (user UUID), `jti` (unique UUID), `iat`, and `exp` (`ACCESS_TOKEN_EXPIRE_MINUTES=30`). Never embeds password or sensitive fields and never stores raw JWTs in the database.
3. **Protected Request Verification (`get_current_user`)**:
   - Extracts Bearer token from `Authorization` header.
   - Verifies JWT signature and enforces `exp` token expiration.
   - Extracts `jti` and checks `revoked_tokens` table to reject logged-out tokens.
   - Loads active user from PostgreSQL and injects `User` into the endpoint.
4. **Logout (`POST /api/auth/logout`)**:
   - **Strategy**: Hybrid **short-lived JWT + server-side `jti` revocation blocklist** combined with client-side token clearing. Calling `/api/auth/logout` stores the token's `jti` (along with `user_id` and `expires_at`, never the raw token) in `revoked_tokens` so replaying the token immediately yields `401 Unauthorized`, while the frontend clears its stored token and resets `AuthContext`.
   - **Frontend Token Storage Trade-off**: Bearer JWTs are stored in `localStorage` via `AuthContext` for straightforward cross-port SPA/Docker integration. Because `localStorage` is readable by JavaScript in the event of an XSS vulnerability (unlike `HttpOnly` cookies), the frontend strictly avoids `dangerouslySetInnerHTML`, relies on React's automatic JSX escaping, restricts CORS origins, and uses short-lived tokens (`30 min`) with server-side `jti` revocation. Migrating to `HttpOnly; Secure; SameSite=Lax` cookies is documented as a production hardening option.

---

## 14. PBAC Architecture

**RBAC is strictly prohibited.** There are no user role columns (`Admin`, `Manager`, `Employee`) and no role checks anywhere in the codebase.

All access control flows through a single centralized module (`backend/app/authorization/`):

```text
authorize(user, action, resource, context=None) -> None (raises AuthorizationError on deny)
```

### Module Structure
- `policy_engine.py`: Central registry & `authorize(user, action, resource, context=None)` dispatcher mapping `(resource_type, action)` to policy evaluators. Logs deny decisions and raises `AuthorizationError` (`403`) or `PolicyValidationError` (`400`) without leaking authorization internals into routes or services.
- `project_policies.py`: Evaluates project visibility, update, deletion, membership management, and task creation permissions.
- `task_policies.py`: Evaluates task visibility, update, deletion, and completion transition preconditions.
- `authorization_errors.py`: Typed exceptions (`AuthorizationError`, `PolicyValidationError`, `UnknownPolicyActionError`).

### Decision & Transaction Flow
1. Router authenticates `current_user` and delegates to the Service layer.
2. Service retrieves the target resource (`Project` or `Task`, raising `404 Not Found` if missing).
3. Service loads authoritative authorization context (e.g., membership records, `project.owner_id`) directly from the database—never trusting frontend-supplied flags.
4. Service invokes `authorize(current_user, PolicyAction.<ACTION>, existing_resource, context)` **against the existing persisted resource** before any mutation.
5. Service validates business rules and proposed candidate state (e.g., verifying proposed `assignee_id` is a project member, and evaluating Policy 7 **only when transitioning status to `Completed`**).
6. Service executes repository writes inside a single transaction boundary and commits atomically (rolling back on any failure).

> **403 vs 404 Consistency Rule**: Non-existent resource IDs return `404 Not Found`. Existing resources that the authenticated user is not authorized to view or modify return `403 Forbidden` consistently across all project, member, and task endpoints, enabling clear PBAC verification in automated tests.

---

## 15. All Seven Mandatory Policies

| # | Policy Name | Action Identifier | Rule / Evaluation Condition | Deny Outcome |
| :-: | :--- | :--- | :--- | :--- |
| **1** | **Project Visibility** | `project:view` | Requesting `user.id` has a `project_members` record for `project.id`. | `403 Forbidden` |
| **2** | **Project Update** | `project:update` | Requesting `user.id == project.owner_id`. | `403 Forbidden` |
| **3** | **Project Delete** | `project:delete` | Requesting `user.id == project.owner_id`. | `403 Forbidden` |
| **4** | **Task Creation** | `task:create` | Requesting `user.id` has a `project_members` record for `target_project.id`. | `403 Forbidden` |
| **5** | **Task Update** | `task:update` | Evaluated against the **existing** task before mutation: `user.id == task.created_by` **OR** `user.id == task.assignee_id`. | `403 Forbidden` |
| **6** | **Task Delete** | `task:delete` | `task.status == TaskStatus.TODO` **AND** requesting `user.id == task.project.owner_id`. | `403 Forbidden` |
| **7** | **Task Completion** | `task:complete` | Evaluated **only when transitioning status to `Completed`**: `candidate.assignee_id is not None` **AND** `bool(candidate.title.strip())` **AND** `bool(candidate.description.strip())` (with schema/DB-validated `priority` and project-member `assignee_id`). | `400 Bad Request` *(clear validation error)* |

### Supporting Centralized Policies & Invariants
- **`project:manage_members` (Add / Remove Members)**:
  - Only `project.owner_id` may add or remove project members (`403 Forbidden` otherwise).
  - The project owner is automatically added to `project_members` on project creation and cannot accidentally remove themselves (`400 Bad Request`).
  - Duplicate membership is rejected (`409 Conflict`).
  - Removing a member atomically unassigns (`assignee_id = NULL`) all tasks assigned to them within that project.
- **`task:view` (View Single Task / Project Tasks)**: Allowed only when `user.id` is a member of `task.project_id` (`403 Forbidden` otherwise).
- **Task Assignment Protection**: Only members of `task.project_id` can be assigned (`assignee_id`), validated on proposed state before commit; Policy 5 (`task:update`) is always checked against the existing task's `created_by` / `assignee_id` prior to applying an assignee change.

---

## 16. API Endpoint Plan

All endpoints return a consistent JSON envelope:
- **Success**: `{ "success": true, "message": "...", "data": ... }` (except `204 No Content`).
- **Error**: `{ "success": false, "error": { "code": "...", "message": "...", "details": ... } }`.

### System & Docs
| Method | Endpoint | Auth | Purpose |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/health` | Public | Liveness & DB connectivity check |
| `GET` | `/docs` | Public | Swagger UI OpenAPI documentation |
| `GET` | `/redoc` | Public | ReDoc API documentation |

### Authentication & Users (`/api/auth`, `/api/users`)
| Method | Endpoint | Auth | Status Codes | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/register` | Public | `201`, `409`, `422` | Register a new user |
| `POST` | `/api/auth/login` | Public | `200`, `401`, `422` | Authenticate & issue JWT |
| `POST` | `/api/auth/logout` | Bearer JWT | `200`, `401` | Revoke current JWT |
| `GET` | `/api/auth/me` | Bearer JWT | `200`, `401` | Get authenticated user profile |
| `GET` | `/api/users` | Bearer JWT | `200`, `401` | Search registered users (safe fields) for member invite |
| `GET` | `/api/users/me` | Bearer JWT | `200`, `401` | View current user profile |
| `PATCH` | `/api/users/me` | Bearer JWT | `200`, `401`, `422` | Update current user's name |

### Projects (`/api/projects`)
| Method | Endpoint | Auth & PBAC | Status Codes | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `POST` | `/api/projects` | Authenticated | `201`, `401`, `422` | Create project & add owner as member |
| `GET` | `/api/projects` | Authenticated (Member filter) | `200`, `401` | List projects user is a member of |
| `GET` | `/api/projects/{project_id}` | `project:view` | `200`, `401`, `403`, `404` | Get project details + summary |
| `PUT` | `/api/projects/{project_id}` | `project:update` | `200`, `401`, `403`, `404`, `422` | Update project name/description |
| `DELETE` | `/api/projects/{project_id}` | `project:delete` | `204`, `401`, `403`, `404` | Delete project and cascade records |

### Project Members (`/api/projects/{project_id}/members`)
| Method | Endpoint | Auth & PBAC | Status Codes | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/api/projects/{project_id}/members` | `project:view` | `200`, `401`, `403`, `404` | List project members |
| `POST` | `/api/projects/{project_id}/members` | `project:manage_members` | `201`, `400`, `401`, `403`, `404`, `409` | Add registered user (by `user_id` or `email`) |
| `DELETE` | `/api/projects/{project_id}/members/{user_id}` | `project:manage_members` | `200`/`204`, `400`, `401`, `403`, `404` | Remove member (blocks owner removal; unassigns member's tasks) |

### Tasks (`/api/projects/{project_id}/tasks`, `/api/tasks`)
| Method | Endpoint | Auth & PBAC | Status Codes | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `POST` | `/api/projects/{project_id}/tasks` | `task:create` | `201`, `400`, `401`, `403`, `404`, `422` | Create task in project |
| `GET` | `/api/projects/{project_id}/tasks` | `project:view` | `200`, `401`, `403`, `404` | List/filter/paginate tasks in one project |
| `GET` | `/api/tasks` | Accessible projects only | `200`, `401`, `422` | Search, filter (`status`, `priority`, `project_id`), sort & paginate tasks |
| `GET` | `/api/tasks/{task_id}` | `task:view` | `200`, `401`, `403`, `404` | Get individual task details |
| `PUT` | `/api/tasks/{task_id}` | `task:update` (+ `task:complete`) | `200`, `400`, `401`, `403`, `404`, `422` | Full task update |
| `PATCH` | `/api/tasks/{task_id}` | `task:update` (+ `task:complete`) | `200`, `400`, `401`, `403`, `404`, `422` | Partial task update (status, priority, assignee, etc.) |
| `DELETE` | `/api/tasks/{task_id}` | `task:delete` | `204`, `401`, `403`, `404` | Delete task (`Todo` + owner only) |

### Dashboard (`/api/dashboard`)
| Method | Endpoint | Auth | Status Codes | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/api/dashboard/stats` | Authenticated (Member filter) | `200`, `401` | Return scoped project/task statistics & recent items |

---

## 17. Frontend Page Plan

| # | Route | Page | Access | Key Capabilities |
| :-: | :--- | :--- | :--- | :--- |
| 1 | `/login` | Login Page | Public only | Email/password validation, JWT login, error feedback |
| 2 | `/register` | Registration Page | Public only | Name, email, password, confirm password, redirect to login |
| 3 | `/dashboard` | Dashboard Page | Protected | Stat cards (`Total/Active Projects`, `Total/Todo/In Progress/Completed/Pending/Assigned Tasks`), recent projects & tasks |
| 4 | `/projects` | Projects Listing Page | Protected | Accessible project cards (name, description, owner, member count, task count, date), Create Project modal |
| 5 | `/projects/new` *(or Modal)* | Create Project | Protected | Dedicated route/modal for creating a project with validation |
| 6 | `/projects/:projectId` | Project Details Page | Protected | Project header, owner actions (edit/delete with confirmation), member summary, Kanban/list tasks, Create Task button |
| 7 | `/projects/:projectId/members` *(or tab/panel)* | Project Member Management | Protected | View members, search/add member by email/user, remove non-owner members, handle `403` errors |
| 8 | `/tasks` | Global Tasks Listing / Board | Protected | Kanban columns (`Todo`, `In Progress`, `Completed`) + list toggle, search box, status/priority/project filters, pagination |
| 9 | `/projects/:projectId/tasks/new` *(or Modal)* | Task Creation Form | Protected | Title, description, project member assignee dropdown, priority selector, due date picker |
| 10 | `/tasks/:taskId` | Task Details & Edit Page | Protected | Full metadata, creator/assignee info, timestamps, edit form, status transition dropdown with completion error feedback, delete button |
| 11 | `/profile` | User Profile / Account Page | Protected | Current user account info, update display name, logout action |

---

## 18. Testing Strategy

Automated testing will be implemented with **Pytest** and FastAPI's `TestClient` against an isolated test database (PostgreSQL test DB or transaction-rolled-back test session):

1. **Authentication & Users (`test_auth.py`, `test_users.py`)**:
   - Successful registration, duplicate email (`409`), invalid email (`422`), weak password (`422`), missing fields (`422`).
   - Successful login, wrong password (`401`), unknown email (`401`), password hash absent from responses.
   - Missing JWT (`401`), malformed/tampered JWT (`401`), expired JWT (`401`), revoked JWT after logout (`401`).
2. **Centralized PBAC Unit & API Matrix (`test_authorization.py`)**:
   - Explicit positive and negative tests for all 7 mandatory policies:
     - Policy 1: Member views project (Allow) vs Non-member views project (Deny `403`).
     - Policy 2: Owner updates project (Allow) vs Member/Non-member updates project (Deny `403`).
     - Policy 3: Owner deletes project (Allow) vs Non-owner deletes project (Deny `403`).
     - Policy 4: Member creates task (Allow) vs Non-member creates task (Deny `403`).
     - Policy 5: Creator updates task (Allow), Assignee updates task (Allow), Unrelated member updates task (Deny `403`).
     - Policy 6: Owner deletes `Todo` task (Allow), Owner deletes `In Progress`/`Completed` task (Deny `403`), Non-owner deletes `Todo` task (Deny `403`).
     - Policy 7: Complete task with assignee & required fields (Allow) vs Complete without assignee (Deny) vs Complete with blank title/description (Deny).
3. **Projects & Memberships (`test_projects.py`, `test_members.py`)**:
   - Project CRUD, owner auto-membership, inaccessible project isolation in `GET /api/projects`.
   - Add member (owner vs non-owner), duplicate member rejection (`409`), non-existent user (`404`), owner removal prevention (`400`), task unassignment upon member removal.
4. **Tasks, Discovery & Dashboard (`test_tasks.py`, `test_dashboard.py`)**:
   - Task CRUD, non-member assignee rejection (`400`), combined search + status + priority + project filters + pagination metadata, cross-project isolation.
   - Accurate dashboard statistics scoped exclusively to accessible projects.
5. **End-to-End Integration & Fresh Docker Verification**:
   - Full multi-user flow (User A & User B) through the React UI connected to Dockerized FastAPI + PostgreSQL.

---

## 19. Docker Architecture

Three coordinated services defined in `docker-compose.yml`:

| Service | Image / Build | Port | Purpose |
| :--- | :--- | :--- | :--- |
| `db` | `postgres:16-alpine` | `5432` | Persistent PostgreSQL database (`pgdata` volume) with `pg_isready` health check |
| `backend` | `./backend/Dockerfile` (`python:3.11-slim`) | `8000` | Runs `alembic upgrade head` on startup, then launches `uvicorn app.main:app`; depends on healthy `db` |
| `frontend` | `./frontend/Dockerfile` (multi-stage `node:20-alpine` -> `nginx:alpine`) | `3000` (or `5173` dev / `80` container) | Serves built React SPA (or Vite preview) and communicates with backend API |

- All container-to-container traffic uses Docker Compose service DNS names (`db`, `backend`), never `localhost`.
- Named volume `postgres_data` guarantees persistence across `docker compose down` / `docker compose up`.

---

## 20. Environment Variables Plan

> Never commit `.env` files containing real secrets. Only `.env.example` templates are committed.

### Root / Docker Compose (`.env.example`)
| Variable | Example Placeholder | Purpose |
| :--- | :--- | :--- |
| `POSTGRES_USER` | `arth_user` | PostgreSQL database username |
| `POSTGRES_PASSWORD` | `change_me_strong_password` | PostgreSQL database password |
| `POSTGRES_DB` | `arth_pm` | PostgreSQL database name |
| `DATABASE_URL` | `postgresql+psycopg://arth_user:change_me_strong_password@db:5432/arth_pm` | SQLAlchemy connection string |
| `SECRET_KEY` | `replace_with_32_plus_char_random_secret` | JWT signing key |
| `JWT_ALGORITHM` | `HS256` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | JWT expiration window |
| `ENVIRONMENT` | `development` | Runtime environment (`development` / `production` / `test`) |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:5173,http://localhost:3000` | Comma-separated allowed frontend origins |
| `VITE_API_BASE_URL` | `http://localhost:8000` | Frontend API base URL |

---

## 21. Assumptions and Trade-offs

### Conflict Resolution Between Assignment Documents
- **Backend Folder Structure**: The Reference Guide (`Section 4, Step 2.3`) illustrates layer-based folders (`models/`, `schemas/`, `routers/`, `services/`), whereas the Master Project Instruction (`Section 5`) mandates **feature-based modular architecture** (`app/modules/{users,auth,projects,members,tasks,dashboard}/`). **Decision**: Follow the Master Instruction's feature-based architecture while keeping `app/authorization/` centralized.
- **Expected Duration**: `FSE-ASS.pdf` states 2 days while the Reference Guide suggests 3–4 days. **Decision**: Follow the structured 17-phase engineering roadmap regardless of timeline estimate.
- **Task Status UX**: `FSE-ASS.pdf` marks drag-and-drop as Bonus and dropdown controls as sufficient. **Decision**: Implement a Kanban board layout with explicit status dropdown/selector controls for reliable mandatory behavior.

### Explicit Design Decisions, Assumptions & Trade-offs
1. **Owner Auto-Membership**: Creating a project automatically inserts a `project_members` record for `owner_id` inside the same atomic transaction. This unifies Policy 1 (`project:view`) and Policy 4 (`task:create`) around membership while preserving `owner_id` for owner-exclusive policies (2, 3, 6, and member management).
2. **Member Management Authority**: Only `project.owner_id` may add or remove project members (enforced via `project:manage_members` in PBAC), duplicate membership is rejected (`409 Conflict`), and the project owner cannot accidentally remove themselves (`400 Bad Request`).
3. **Assignee Eligibility & Removal Cleanup**: Task `assignee_id` (when set) must belong to `project_members` for that task's project. When a member is removed from a project, any tasks in that project assigned to them have `assignee_id` reset to `NULL` inside the same database transaction.
4. **Project Deletion Cascade**: Deleting a project (`Policy 3`) cascades (`ON DELETE CASCADE`) to delete all associated `project_members` and `tasks` records atomically.
5. **Policy 5 Strict Literal & Pre-Mutation Enforcement**: Authorization for `task:update` is always evaluated against the **existing persisted task** (`task.created_by` or `task.assignee_id`) before applying mutations or validating proposed state. Even the project owner cannot update a task they neither created nor are assigned to.
6. **Policy 6 Status Code & `403` vs `404` Consistency**: Non-existent resource IDs return `404 Not Found`; existing resources that the requesting user is unauthorized to access/mutate (including non-owner or non-`Todo` task deletion) return `403 Forbidden` consistently across all endpoints.
7. **Policy 7 Transition-Only Evaluation**: Policy 7 (`task:complete`) is evaluated **only when a task transitions to `Completed`** (not on arbitrary field updates while `Todo` or `In Progress`). It requires non-null `assignee_id` (a valid project member), non-empty `title.strip()`, non-empty `description.strip()`, and valid `priority`. `due_date` remains optional unless specified otherwise. Failure returns `400 Bad Request`.
8. **Shared Transaction Management**: Multi-step service operations (project creation + owner membership, member addition/removal + task unassignment, task assignment/completion, project deletion) execute within a single SQLAlchemy transaction boundary (`flush` for intermediate persistence, `commit` on success, `rollback` on any exception).
9. **Logout & Token Invalidation**: Short-lived JWTs (`30 min`) with `jti` claims + a server-side `revoked_tokens` table storing only `jti`, `user_id`, and `expires_at` (never raw tokens). Every protected request verifies signature, expiration, and revocation status.
10. **Frontend Token Storage Trade-off**: Bearer JWTs are stored in `localStorage` via `AuthContext` for straightforward SPA + Docker cross-port CORS integration. Because `localStorage` is exposed to XSS compared to `HttpOnly` cookies, strict React JSX escaping, zero `dangerouslySetInnerHTML`, short JWT lifetimes, server-side revocation, and explicit CORS allowlisting are enforced (with `HttpOnly` cookies noted as a production hardening alternative).
11. **Python Feature File Naming**: Standard Python underscore naming (`user_model.py`, `user_schemas.py`, `user_routes.py`, `user_service.py`, `user_repository.py`) is used inside each feature folder (`app/modules/<feature>/`) for clean, idiomatic imports.
12. **Dashboard Metric Definitions**:
    - `active_projects`: Accessible projects containing at least one task whose status is `Todo` or `In Progress`.
    - `pending_tasks`: Tasks in accessible projects whose status is `Todo` or `In Progress` (`total_tasks - completed_tasks`).

---

## 22. Phase-Wise Implementation Roadmap, Deliverables & Acceptance Criteria

### Phase 0 — Requirement Analysis and Project Blueprint (`Verified`)
- **Scope**: Read both reference PDFs, extract all mandatory/bonus requirements, define architecture, database design, PBAC policies, API plan, frontend pages, assumptions, and author `README.md` + `docs/architecture.md`.
- **Deliverables**: Root `README.md`, `docs/architecture.md`.
- **Acceptance Criteria**: All 25 blueprint sections present, no application code written prematurely, ambiguities explicitly documented and approved.

### Phase 1 — Project Initialization and Foundation (`Verified`)
- **Scope**: Initialize Git repo & `.gitignore`, scaffold `backend/` (FastAPI, `core/`, `database/`, `authorization/`, `modules/`) and `frontend/` (Vite + React + Tailwind + Router + Axios), configure env loading, logging, centralized error handling, `/api/health`, and verify connectivity.
- **Dependencies**: Phase 0 approval.
- **Deliverables**: Feature-based skeleton, `/api/health` endpoint, base React app, `.env.example` files, initial meaningful Git commits.
- **Acceptance Criteria**: Backend starts cleanly, `/api/health` returns `200`, `test_health.py` passes (3/3), `vite build` succeeds, and CORS-enabled `/api/health` connectivity from `http://localhost:5173` verified.

### Phase 2 — Database Models and Migrations (`Verified`)
- **Scope**: Implement SQLAlchemy models (`User`, `Project`, `ProjectMember`, `Task`, `RevokedToken`), enums (`TaskStatus`, `TaskPriority`), FKs, unique constraints, indexes, and Alembic initial migration.
- **Dependencies**: Phase 1.
- **Deliverables**: ORM models, `alembic/` configuration, initial migration (`48479d30cde4_initial_schema.py`), and schema tests (`test_models.py`).
- **Acceptance Criteria**: `alembic upgrade head` / `downgrade base` / `upgrade head` round-trip succeeds and `test_models.py` passes (4/4) verifying tables, constraints, enums, and cascading deletes.

### Phase 3 — Authentication and User Module (`Verified`)
- **Scope**: Implement registration, bcrypt password hashing, login, JWT creation/validation (`sub`, `jti`, `iat`, `exp`), `jti` revocation on logout, `get_current_user` dependency, `/api/auth/*` and `/api/users/*`, and auth/user tests.
- **Dependencies**: Phase 2.
- **Deliverables**: Auth & user modules (`modules/auth/`, `modules/users/`, `core/security.py`, `core/dependencies.py`), protected endpoints, passing `test_auth.py` (6/6) & `test_users.py` (2/2).
- **Acceptance Criteria**: Registration, login, logout revocation, profile retrieval/update, user search, and missing/invalid/expired/revoked token rejection all pass automated tests.

### Phase 4 — Centralized PBAC Engine (`Verified`)
- **Scope**: Implement `authorization/policy_engine.py` (`authorize(user, action, resource, context)`), `project_policies.py`, `task_policies.py`, `authorization_errors.py`, and dedicated unit tests for all 7 mandatory policies.
- **Dependencies**: Phase 2 & Phase 3.
- **Deliverables**: Centralized PBAC layer (`backend/app/authorization/`), passing `test_authorization.py` (8/8) covering positive and negative cases for all 7 mandatory policies plus supporting policies.
- **Acceptance Criteria**: Zero RBAC; every policy returns deterministic allow/deny decisions and passes unit tests before any business endpoints are exposed.

### Phase 5 — Project Management Module (`Verified`)
- **Scope**: Implement project CRUD (`POST/GET/PUT/DELETE /api/projects`), automatic owner membership on creation, PBAC enforcement for Policies 1, 2, 3, and project tests.
- **Dependencies**: Phase 4.
- **Deliverables**: `modules/projects/`, `modules/members/member_repository.py` membership primitives, passing `test_projects.py` (4/4).
- **Acceptance Criteria**: Non-members cannot view projects (`403`), non-owners cannot update/delete (`403`), accessible project listing excludes private projects, and deletion cascades cleanly.

### Phase 6 — Project Membership Module (`Verified`)
- **Scope**: Implement add/list/remove member endpoints (`GET/POST/DELETE /api/projects/{project_id}/members`), user existence validation, duplicate prevention (`409`), owner-only management enforcement, owner removal block (`400`), atomic task unassignment on member removal, and membership tests.
- **Dependencies**: Phase 5.
- **Deliverables**: `modules/members/`, passing `test_members.py` (3/3).
- **Acceptance Criteria**: Duplicate memberships blocked, non-owners cannot add/remove, owner cannot be removed, removed member's project tasks are unassigned cleanly.

### Phase 7 — Task Management Module (`Verified`)
- **Scope**: Implement task CRUD (`POST /api/projects/{id}/tasks`, `GET /api/projects/{id}/tasks`, `GET/PUT/PATCH/DELETE /api/tasks/{id}`), member-only assignee validation, due date normalization, and PBAC enforcement for Policies 4, 5, 6, and 7.
- **Dependencies**: Phase 6.
- **Deliverables**: `modules/tasks/`, passing `test_tasks.py` (5/5).
- **Acceptance Criteria**: Non-members cannot create tasks, unrelated members cannot update tasks, Policy 5 checks existing task before mutation, Policy 7 evaluates only on transition to `Completed`, and only owner can delete `Todo` tasks.

### Phase 8 — Search, Filters and Pagination (`Verified`)
- **Scope**: Implement `GET /api/tasks` with keyword search (`title`/`description`), `status`, `priority`, `project_id`, `assigned_to_me`, sorting (`created_at`, `updated_at`, `due_date`, `priority`), pagination metadata, strict project-visibility scoping, and combined filter tests.
- **Dependencies**: Phase 7.
- **Deliverables**: Task discovery query & endpoint in `modules/tasks/`, passing discovery/filter/pagination tests in `test_tasks.py`.
- **Acceptance Criteria**: Combined filters return accurate records and totals, invalid query params return `422`, and inaccessible projects' tasks never appear.

### Phase 9 — Dashboard and Statistics (`Verified`)
- **Scope**: Implement `GET /api/dashboard/stats` returning scoped counts (`total_projects`, `active_projects`, `total_tasks`, `todo_tasks`, `in_progress_tasks`, `completed_tasks`, `pending_tasks`, `assigned_to_me_tasks`, `priority_breakdown`) and recent projects/tasks.
- **Dependencies**: Phase 8.
- **Deliverables**: `modules/dashboard/`, passing `test_dashboard.py` (3/3).
- **Acceptance Criteria**: All counts accurately reflect only projects the authenticated user belongs to; active projects and pending tasks follow documented definitions.

### Phase 10 — Frontend Foundation and Authentication (`Verified`)
- **Scope**: Build app layout (Navbar, responsive Sidebar, `AppLayout`, `AuthLayout`), reusable UI/form primitives, Axios + 401 session interceptors, `AuthContext`, `ToastContext`, `ProtectedRoute`, Login, Registration, Profile, and Logout flows.
- **Dependencies**: Phase 3 & Phase 9.
- **Deliverables**: Authenticated React shell connected to `/api/auth/*` and `/api/users/*`, verified via Vite production build.
- **Acceptance Criteria**: Users can register, log in, stay authenticated across reloads, get redirected on expired/revoked tokens, update profile, and log out.

### Phase 11 — Project and Membership Frontend (`Verified`)
- **Scope**: Build Dashboard page (`GET /api/dashboard/stats`), Projects listing & creation modal, Project Details page with edit/delete confirmations, and Project Member Management UI (search/add by email, remove member with task-unassignment confirmation).
- **Dependencies**: Phase 10.
- **Deliverables**: `features/dashboard/`, `features/projects/`, `features/members/` pages and components, verified via Vite production build.
- **Acceptance Criteria**: Full project & member CRUD wired to backend APIs with loading, empty, error, confirmation states, and owner-aware UX controls.

### Phase 12 — Task Management Frontend (`Verified`)
- **Scope**: Build Kanban board (`Todo`, `In Progress`, `Completed`) + list view toggle, Task Card with quick status selector, Task Creation modal (with dynamic project-member assignee dropdown), Task Details & Edit view, Search, Project/Status/Priority/Assigned-to-me filters, sorting, Pagination, and Policy 7 completion validation feedback.
- **Dependencies**: Phase 11.
- **Deliverables**: `features/tasks/` pages and components, verified via Vite production build.
- **Acceptance Criteria**: Complete task lifecycle works end-to-end including search, filters, pagination, and clear PBAC/validation feedback.

### Phase 13 — Testing and Integration (`Tested`)
- **Scope**: Execute full Pytest suite (including 2-user E2E workflow in `test_e2e_workflow.py`), verify Swagger `/docs` & live backend/frontend server responses, and verify production frontend build.
- **Dependencies**: Phase 12.
- **Deliverables**: `test_e2e_workflow.py`, 40/40 passing Pytest suite, verified live HTTP/CORS & Vite production build.
- **Acceptance Criteria**: Automated backend & API E2E tests pass (40/40) and live servers respond cleanly; interactive browser UI click-through awaits manual verification or Chrome remote debugging (`DevToolsActivePort` was unavailable in this environment).

### Phase 14 — Docker and Deployment Readiness (`Completed — Pending Docker Engine Run`)
- **Scope**: Author `backend/Dockerfile`, `backend/.dockerignore`, `frontend/Dockerfile` (multi-stage Node -> Nginx), `frontend/nginx.conf`, `frontend/.dockerignore`, and `docker-compose.yml` (PostgreSQL 16 + `postgres_data` persistent volume + health checks + automatic `alembic upgrade head` on backend startup).
- **Dependencies**: Phase 13.
- **Deliverables**: Complete Dockerfiles and Docker Compose configuration validated for YAML structure.
- **Acceptance Criteria**: Configuration ready for `docker compose up --build`; live container build/startup could not be executed in this environment because Docker Engine is not installed on the host machine.

### Phase 15 — Documentation and Submission (`Verified`)
- **Scope**: Finalize `README.md` with complete installation, Docker, API, environment, and testing instructions; export `docs/openapi.json` and `docs/arth_postman_collection.json`; verify `.env.example` templates and absence of committed secrets.
- **Dependencies**: Phase 14.
- **Deliverables**: Updated `README.md`, `docs/architecture.md`, `docs/openapi.json`, `docs/arth_postman_collection.json`, and verified `.env.example` templates.
- **Acceptance Criteria**: Reviewer can understand the architecture, PBAC policies, APIs, tests, and startup instructions directly from the repository documentation.

### Phase 16 — Final Review and Verification (`Verified — Code, PBAC, Tests & Build`)
- **Scope**: Requirement-by-requirement audit against `FSE-ASS.pdf` and the Reference Guide, zero-RBAC & centralized-PBAC call-site verification, secret hygiene check, fresh Alembic round-trip, full 40-test Pytest run, and Vite production build.
- **Dependencies**: Phase 15.
- **Deliverables**: Final audit report confirming all mandatory backend/frontend modules, 7 PBAC policies, Alembic migrations, OpenAPI/Postman docs, and Docker configs.
- **Acceptance Criteria**: All automated checks pass (`40/40` Pytest, Alembic round-trip, Vite build, zero RBAC, zero committed secrets); live `docker compose up --build` and interactive Chrome browser click-through await a host with Docker Engine & Chrome remote debugging enabled.

### Phase 17 — Optional Bonus Enhancements (`Verified`)
- **Scope**: Implemented three production-grade bonus enhancements without destabilizing core behavior:
  1. **Configurable YAML PBAC Engine**: Declarative policy rules in `backend/app/authorization/policies.yaml` loaded and evaluated by `policy_engine.py`.
  2. **Audit Logging & Project Activity Timeline**: `activity_logs` table + Alembic migration (`9f8ee1cc15b5_add_activity_logs.py`), `modules/activity/`, `GET /api/projects/{project_id}/activity` (PBAC-protected), and Activity Timeline UI on `ProjectDetailsPage`.
  3. **GitHub Actions CI/CD**: `.github/workflows/ci.yml` running Alembic round-trip, Pytest, Vite production build, and Docker Compose validation/build.
- **Dependencies**: Phase 16 complete and verified.
- **Deliverables**: `policies.yaml`, `modules/activity/`, `.github/workflows/ci.yml`, `test_activity.py`, and updated `docs/openapi.json`.
- **Acceptance Criteria**: All 42 Pytest tests pass (`42/42`), Alembic round-trip passes across both migrations, and Vite production build succeeds.

---

## 23. Final Submission Checklist

- [x] GitHub repository with clean, meaningful commit progression (no single giant commit)
- [x] Comprehensive `README.md` and `docs/architecture.md`
- [x] Backend feature-based modular architecture (`users`, `auth`, `projects`, `members`, `tasks`, `dashboard`)
- [x] Centralized PBAC (`authorization/`) with all 7 mandatory policies enforced (zero RBAC)
- [x] Alembic database migrations (`alembic/versions/`)
- [x] Pytest suite covering auth, CRUD, search/filter/pagination, dashboard, E2E workflow, activity timeline, and all 7 PBAC policies (`42/42` passing)
- [x] React + Vite + Tailwind frontend fully integrated with backend APIs (`npm run build` passing)
- [x] Swagger/OpenAPI docs (`/docs`, `/redoc`, `docs/openapi.json`) and Postman collection (`docs/arth_postman_collection.json`)
- [x] `backend/Dockerfile`, `frontend/Dockerfile`, `docker-compose.yml` created & YAML-validated *(live `docker compose up --build` pending Docker-enabled host)*
- [x] `.env.example` files committed; no `.env` secrets committed
- [ ] Fresh-environment Docker verification completed *(to be verified in Phase 16 / on a Docker-enabled host)*

---

## 24. Installation, Docker Execution, API Docs & Testing Instructions

### Option A — Run with Docker Compose (Recommended for Reviewers)

1. **Clone the repository and create your `.env` file**:
   ```bash
   git clone <your-repo-url>
   cd ARTH
   cp .env.example .env
   ```
   *(Update `SECRET_KEY` and `POSTGRES_PASSWORD` in `.env` before running in production.)*

2. **Build and start PostgreSQL, FastAPI backend (with automatic Alembic migrations), and React/Nginx frontend**:
   ```bash
   docker compose up --build
   ```

3. **Access the application**:
   - **Frontend (Nginx)**: `http://localhost:3000`
   - **Backend API**: `http://localhost:8000`
   - **Swagger UI**: `http://localhost:8000/docs`
   - **ReDoc**: `http://localhost:8000/redoc`
   - **Health Check**: `http://localhost:8000/api/health`

4. **Stop containers (data persists in the `postgres_data` Docker volume)**:
   ```bash
   docker compose down
   ```

---

### Option B — Run Locally Without Docker

#### 1. Backend Setup (FastAPI + SQLAlchemy + Alembic)
```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
# Edit backend/.env with your PostgreSQL DATABASE_URL and a strong SECRET_KEY
# (For quick local dev without PostgreSQL, config.py falls back to sqlite:///./arth_dev.db)

alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 2. Frontend Setup (React + Vite + Tailwind CSS)
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```
Open `http://localhost:5173`.

---

### Running Automated Tests
```bash
cd backend
.\.venv\Scripts\pytest.exe -v
```
Covers `42` automated tests across:
- `test_activity.py` — Audit log recording & PBAC-scoped project activity timeline
- `test_health.py` — Liveness, database probe failure (`503`), OpenAPI schema
- `test_models.py` — Schema tables, unique constraints, enums, cascading deletes
- `test_auth.py` — Registration, duplicate email (`409`), validation (`422`), login (`401`), JWT expiry/invalidity, `jti` logout revocation
- `test_users.py` — Profile read/update and safe user search
- `test_authorization.py` — Positive & negative unit matrix for all 7 mandatory PBAC policies + supporting policies
- `test_projects.py` — Project CRUD, owner auto-membership, Policy 1/2/3 isolation
- `test_members.py` — Member invite/list/remove, duplicate (`409`), owner protection (`400`), atomic task unassignment
- `test_tasks.py` — Task CRUD, member-only assignment, Policy 4/5/6/7, search, status/priority filters, sorting, pagination
- `test_dashboard.py` — Scoped project/task metrics & active-project definitions
- `test_e2e_workflow.py` — Complete 2-user collaborative workflow across all policies

To verify the frontend production bundle:
```bash
cd frontend
npm run build
```

---

### API Documentation Artifacts
- **Interactive Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`
- **Exported OpenAPI JSON**: [docs/openapi.json](file:///d:/Bhupendra/backup/d-b/ARTH/docs/openapi.json)
- **Postman Collection**: [docs/arth_postman_collection.json](file:///d:/Bhupendra/backup/d-b/ARTH/docs/arth_postman_collection.json) (import into Postman and set `base_url` / `token` collection variables)
