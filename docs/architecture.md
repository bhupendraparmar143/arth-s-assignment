# Architecture Specification — ARTH Project Management Platform

This document provides the detailed technical architecture blueprint for the **ARTH Project Management Platform** (Phase 0 Deliverable).

---

## 1. High-Level Component Architecture

```mermaid
flowchart TB
    subgraph Client["React + Vite SPA (frontend/)"]
        Router["React Router v6 + ProtectedRoute"]
        AuthCtx["AuthContext (JWT + User State)"]
        Features["Feature Modules\n(auth, dashboard, projects, members, tasks)"]
        Axios["Axios Client + Request/Response Interceptors"]
        Router --> Features
        Features --> AuthCtx
        Features --> Axios
    end

    subgraph API["FastAPI Application (backend/app/)"]
        Routes["Feature Routes (*_routes.py)\nThin HTTP Layer"]
        Deps["Core Dependencies\n(get_db, get_current_user)"]
        Services["Feature Services (*_service.py)\nTransactions, PBAC & Business Logic"]
        PBAC["Centralized PBAC Engine\nauthorize(user, action, resource, context)"]
        Repos["Feature Repositories (*_repository.py)\nSQLAlchemy Queries"]
        Exceptions["Centralized Exception Handlers"]

        Routes --> Deps
        Routes --> Services
        Services --> PBAC
        Services --> Repos
        Routes -.-> Exceptions
        Services -.-> Exceptions
        PBAC -.-> Exceptions
    end

    subgraph Data["Persistence Layer"]
        PG[("PostgreSQL 16\nusers, projects, project_members,\ntasks, revoked_tokens")]
    end

    Axios -->|"HTTPS / JSON + Bearer JWT"| Routes
    Repos -->|"SQLAlchemy ORM"| PG
```

---

## 2. Backend Feature-Based Request & Transaction Flow

Every protected API call follows a deterministic, unidirectional flow so authorization, validation, and transaction boundaries remain separated from HTTP controllers:

```mermaid
sequenceDiagram
    autonumber
    participant C as React Client
    participant R as Feature Route
    participant D as Auth Dependency
    participant S as Feature Service
    participant P as PBAC Policy Engine
    participant Repo as Feature Repository
    participant DB as PostgreSQL

    C->>R: HTTP Request + Bearer JWT
    R->>D: Resolve current_user
    D->>DB: Verify JWT signature/exp & check revoked_tokens (jti)
    DB-->>D: Active User (or 401)
    R->>S: Call service method(db, current_user, dto)
    S->>Repo: Fetch target resource & authoritative auth context
    Repo->>DB: SELECT
    DB-->>Repo: Existing Resource / None
    alt Resource does not exist
        S-->>C: 404 Not Found
    end
    S->>P: authorize(current_user, action, existing_resource, context)
    alt Policy Denied
        P-->>C: 403 Forbidden
    end
    S->>S: Validate business rules & proposed candidate state
    Note over S: e.g., assignee membership check & Policy 7 on transition to Completed
    S->>Repo: Execute repository writes (using flush() if needed)
    alt Any validation or DB error
        S->>DB: ROLLBACK
        S-->>C: 400 / 409 / 422 / 500
    else Success
        S->>DB: COMMIT
        S-->>R: Sanitized DTO
        R-->>C: Standard JSON Envelope {success, message, data}
    end
```

---

## 3. Centralized PBAC Policy Matrix

| Policy | Action Key | Target Resource | Evaluation Logic | Failure Code |
| :--- | :--- | :--- | :--- | :--- |
| **Policy 1: Project Visibility** | `project:view` | `Project` | `is_member(user.id, project.id)` | `403 Forbidden` |
| **Policy 2: Project Update** | `project:update` | `Project` | `user.id == project.owner_id` | `403 Forbidden` |
| **Policy 3: Project Delete** | `project:delete` | `Project` | `user.id == project.owner_id` | `403 Forbidden` |
| **Policy 4: Task Creation** | `task:create` | `Project` | `is_member(user.id, project.id)` | `403 Forbidden` |
| **Policy 5: Task Update** | `task:update` | `Task` *(existing)* | Evaluated against existing task before mutation: `user.id == task.created_by or user.id == task.assignee_id` | `403 Forbidden` |
| **Policy 6: Task Delete** | `task:delete` | `Task` | `task.status == TaskStatus.TODO and user.id == project.owner_id` | `403 Forbidden` |
| **Policy 7: Task Completion** | `task:complete` | `Task` + `candidate_state` | Evaluated **only when transitioning to `Completed`**: `candidate.assignee_id is not None and bool(candidate.title.strip()) and bool(candidate.description.strip())` | `400 Bad Request` |
| **Supporting: Member Management** | `project:manage_members` | `Project` | `user.id == project.owner_id` | `403 Forbidden` |
| **Supporting: Task Visibility** | `task:view` | `Task` | `is_member(user.id, task.project_id)` | `403 Forbidden` |

### Resource Lookup & `403` vs `404` Rule
- Services always fetch the target resource from the database first and verify existence (`404 Not Found` if absent).
- Authorization context (`owner_id`, `project_members` membership) is loaded exclusively from the database—never from client request payloads.
- Existing resources that the authenticated user is not permitted to view or modify consistently return **`403 Forbidden`** across all project, member, and task endpoints.

---

## 4. Transaction Management

All service-layer mutations follow a shared atomic transaction-management strategy backed by SQLAlchemy's `Session`:

```text
Service
  ├── 1. Fetch resource (404 if missing)
  ├── 2. Load authoritative authorization context from DB
  ├── 3. Evaluate PBAC against existing resource (403 if denied)
  ├── 4. Validate business rules & proposed candidate state (400/409/422 if invalid)
  ├── 5. Perform repository operations (using session.flush() for dependent inserts)
  └── 6. Commit transaction (or automatic rollback on any exception)
```

### Key Atomic Operations
- **Project Creation (`POST /api/projects`)**: Inserts the `Project`, calls `session.flush()` to materialize `project.id`, inserts the owner's `ProjectMember` record, and commits once—guaranteeing no project exists without its owner as a member.
- **Member Addition (`POST /api/projects/{id}/members`)**: Validates owner PBAC, target user existence, and duplicate check before inserting `ProjectMember` and committing (handling race-condition `IntegrityError` cleanly as `409 Conflict`).
- **Member Removal (`DELETE /api/projects/{id}/members/{user_id}`)**: Validates owner PBAC, blocks self-removal of the project owner, unassigns (`assignee_id = NULL`) all tasks in that project assigned to the removed user, deletes the `ProjectMember` record, and commits atomically.
- **Task Assignment & Completion (`POST /api/projects/{id}/tasks`, `PUT/PATCH /api/tasks/{id}`)**: Authorizes against the existing task first (Policy 5), validates that any proposed `assignee_id` belongs to `project_members`, evaluates Policy 7 if transitioning to `Completed`, persists changes, and commits.
- **Project Deletion (`DELETE /api/projects/{id}`)**: Authorizes owner (Policy 3) and deletes the project; PostgreSQL `ON DELETE CASCADE` removes all `project_members` and `tasks` atomically within the same transaction.

Repositories never call `db.commit()` directly; transaction boundaries live exclusively in the service/session layer so multi-repository operations remain atomic.

---

## 5. Security Considerations

- **Password Hashing**: Passwords are hashed using salted `bcrypt` (cost factor 12) or `Argon2id`. Plain-text passwords are never stored, logged, or returned in responses, and `password_hash` is excluded from all Pydantic response schemas.
- **JWT Lifecycle & Revocation**:
  - Every access token is signed with `HS256` using an environment-injected `SECRET_KEY` and includes `sub` (user UUID), `jti` (unique UUID), `iat`, and `exp` (`ACCESS_TOKEN_EXPIRE_MINUTES=30`).
  - Raw JWTs are never stored in the database. On `POST /api/auth/logout`, only the token's `jti`, `user_id`, and `expires_at` are recorded in `revoked_tokens`.
  - Every protected endpoint dependency (`get_current_user`) validates the signature, enforces `exp`, and queries `revoked_tokens` by `jti` to reject logged-out tokens with `401 Unauthorized`.
- **Frontend Token Storage Trade-off**:
  - Retaining Bearer JWT authentication with `localStorage` simplifies cross-origin SPA/Docker integration across separate frontend/backend ports without CSRF token complexity.
  - Because `localStorage` is accessible to JavaScript if an XSS vulnerability occurs (unlike `HttpOnly` cookies), the frontend enforces strict React JSX escaping, prohibits `dangerouslySetInnerHTML`, sanitizes rendered API errors, restricts `CORS_ALLOWED_ORIGINS` on the backend, and pairs short-lived access tokens (`30 min`) with server-side `jti` revocation. Migrating to `HttpOnly; Secure; SameSite=Lax` cookies is documented as a production hardening step.
- **Input Validation & Safe Error Responses**:
  - All inputs are validated via strict Pydantic v2 schemas (`extra="forbid"` where appropriate) and SQLAlchemy parameterized queries prevent SQL injection.
  - Centralized exception handlers log full technical context internally while returning sanitized error envelopes to clients (never exposing stack traces, SQL errors, or internal secrets).
- **Authoritative Backend PBAC**: Frontend action visibility (hiding edit/delete buttons) is strictly a UX aid; all authorization is enforced server-side via `authorize(...)`.

---

## 6. Data Integrity Rules

Database integrity is enforced both in PostgreSQL schema constraints (via Alembic migrations) and service-layer invariants:

- **Primary & Foreign Keys**:
  - All tables use UUID v4 primary keys.
  - `projects.owner_id -> users.id` (`ON DELETE RESTRICT`, `NOT NULL`) ensures every project always has a valid owner.
  - `project_members.project_id -> projects.id` (`ON DELETE CASCADE`, `NOT NULL`) and `project_members.user_id -> users.id` (`ON DELETE CASCADE`, `NOT NULL`).
  - `tasks.project_id -> projects.id` (`ON DELETE CASCADE`, `NOT NULL`) ensures tasks cannot become orphaned when a project is deleted.
  - `tasks.created_by -> users.id` (`ON DELETE RESTRICT`, `NOT NULL`) preserves task creator attribution.
  - `tasks.assignee_id -> users.id` (`ON DELETE SET NULL`, `NULLABLE`) safely clears assignment if a user record is ever removed.
  - `revoked_tokens.user_id -> users.id` (`ON DELETE CASCADE`, `NOT NULL`).
- **Uniqueness & Domain Constraints**:
  - `users.email` is stored normalized (trimmed, lowercase) with a `UNIQUE` index.
  - `project_members` enforces `UNIQUE (project_id, user_id)` (`uq_project_member`) to prevent duplicate memberships.
  - `revoked_tokens.jti` is `UNIQUE` and indexed for fast lookup.
  - `tasks.status` (`Todo`, `In Progress`, `Completed`) and `tasks.priority` (`Low`, `Medium`, `High`) are enforced via PostgreSQL `ENUM` types and Pydantic enums.
- **Cross-Entity Business Invariants**:
  - **Project Ownership & Membership**: Project creation atomically adds `owner_id` to `project_members`; the project owner cannot be removed from `project_members`.
  - **Valid Task Assignment**: Whenever `assignee_id` is provided on task creation or update, the service verifies that `assignee_id` has an active `project_members` record for `task.project_id`.
  - **Member Removal Cleanup**: Removing a user from `project_members` sets `assignee_id = NULL` on all tasks in that project currently assigned to that user within the same transaction, preserving the invariant that only project members hold task assignments.

---

## 7. Standardized API Response & Error Contract

### Success Response
```json
{
  "success": true,
  "message": "Operation completed successfully",
  "data": {}
}
```
*(HTTP `204 No Content` endpoints return an empty body.)*

### Error Response
```json
{
  "success": false,
  "error": {
    "code": "AUTHORIZATION_DENIED",
    "message": "You do not have permission to perform this action.",
    "details": null
  }
}
```

### Exception Mapping
| Exception Class | HTTP Status | Error Code |
| :--- | :--- | :--- |
| `AuthenticationError` | `401` | `AUTHENTICATION_FAILED` |
| `AuthorizationError` | `403` | `AUTHORIZATION_DENIED` |
| `ResourceNotFoundError` | `404` | `RESOURCE_NOT_FOUND` |
| `ConflictError` | `409` | `RESOURCE_CONFLICT` |
| `PolicyValidationError` / `BusinessRuleError` | `400` | `BUSINESS_RULE_VIOLATION` |
| `RequestValidationError` (Pydantic) | `422` | `VALIDATION_ERROR` |
| Unhandled Exceptions | `500` | `INTERNAL_SERVER_ERROR` |

---

## 8. Frontend Feature & State Design

- **Auth State (`AuthContext`)**:
  - Reads JWT from `localStorage` on app boot and validates session via `GET /api/auth/me`.
  - Exposes `user`, `token`, `isAuthenticated`, `isLoading`, `login()`, `register()`, `logout()`.
- **Axios Interceptors (`services/interceptors.js`)**:
  - **Request**: Attaches `Authorization: Bearer <token>` when present.
  - **Response**: Unwraps `response.data` and handles `401` responses by clearing expired/revoked credentials and redirecting to `/login`.
- **Feature Isolation**:
  - `features/auth`: Login & Register forms, `authService`.
  - `features/dashboard`: Stat summary cards, recent projects/tasks widgets, `dashboardService`.
  - `features/projects`: Project cards, create/edit modals, Project Details view, `projectService`.
  - `features/members`: Member table, user search/invite form, remove confirmation, `memberService`.
  - `features/tasks`: Kanban columns (`Todo`, `In Progress`, `Completed`), search/filter/pagination bar, task creation/detail/edit forms, `taskService`.
