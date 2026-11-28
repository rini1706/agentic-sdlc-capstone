# Architecture Document - KAN-1

Workflow ID: WF-2026-KAN-1
Input: docs/plans/KAN-1/requirements.md (Approval Status: APPROVED)

## 1. Architecture Recommendation

A single-process, three-module FastAPI application with stdlib `sqlite3` for persistence.

- One deployable unit, run locally with `uvicorn` (NFR-001, NFR-004).
- SQLite file database accessed through the Python standard library `sqlite3`. No ORM, no migration tool, no repository or service layers (NFR-002). The app has five simple CRUD operations, so extra layers add no value.
- Pydantic models (bundled with FastAPI) handle request validation, including the status enum (FR-007) and FastAPI's default 422 behavior (A-005).
- JSON responses come from FastAPI defaults (NFR-003).
- Happy path only. No authentication, pagination, or filtering (A-006, Section 9 of requirements).

Dependencies (`requirements.txt`): `fastapi`, `uvicorn`, `pytest`, `httpx` (needed by FastAPI's `TestClient`).

## 2. Module / File Layout

```
requirements.txt
pytest.ini                 # [pytest] pythonpath = .   (lets tests do `from src.main import app`)
src/
  __init__.py
  main.py                  # FastAPI app, lifespan, route handlers
  schemas.py               # Pydantic models + TaskStatus enum
  database.py              # sqlite3 connection, schema init, get_db dependency
tests/
  test_tasks.py            # happy-path tests, includes the DB-isolation fixture
```

The SQLite file (`tasks.db`) is created at runtime in the working directory and must be git-ignored.

## 3. Components and Responsibilities

| Component | File | Responsibility | Requirements |
| --- | --- | --- | --- |
| API / routes | `src/main.py` | Create the `FastAPI` app. Run `init_db()` in the lifespan startup. Define the 5 endpoints. Run SQL via the injected connection. Raise `HTTPException(404)` for unknown ids. Convert rows to dicts. | FR-001 to FR-005, FR-008, NFR-001, NFR-003 |
| Schemas | `src/schemas.py` | `TaskStatus` enum (`todo`, `in_progress`, `done`). `TaskCreate`, `TaskUpdate` and `Task` (response) models. The enum provides automatic 422 on an invalid status. | FR-001, FR-004, FR-007 |
| Database | `src/database.py` | Resolve the DB path. Create the `tasks` table if missing (`init_db`). Provide the `get_db` dependency (one connection per request, rows as `sqlite3.Row`, closed after the request; write handlers commit explicitly). | FR-006, NFR-002, NFR-004 |
| Tests | `tests/test_tasks.py` | Exercise every endpoint through `TestClient` against an isolated temporary DB. | AC-001 to AC-008 |

### Schemas (`src/schemas.py`)

- `TaskStatus(str, Enum)`: `todo`, `in_progress`, `done`.
- `TaskCreate`: `title: str` (required), `description: str | None = None`, `status: TaskStatus = TaskStatus.todo`.
- `TaskUpdate`: `title: str | None = None`, `description: str | None = None`, `status: TaskStatus | None = None`. The handler applies only fields the client sent, using `model_dump(exclude_unset=True)`. A Pydantic `field_validator("title", "status")` raises `ValueError` when the client explicitly sends `null` for either field (validators do not run on unset defaults), so FastAPI returns 422. `description: null` is allowed and clears the description. (Design review DR-1.)
- `Task` (response model): `id: int`, `title: str`, `description: str | None`, `status: TaskStatus`.

## 4. Data Model

SQLite table `tasks` (FR-006, FR-007):

```sql
CREATE TABLE IF NOT EXISTS tasks (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT NOT NULL,
    description TEXT,
    status      TEXT NOT NULL DEFAULT 'todo'
                CHECK (status IN ('todo', 'in_progress', 'done'))
);
```

| Column | Type | Constraint | Requirement |
| --- | --- | --- | --- |
| id | INTEGER | PRIMARY KEY AUTOINCREMENT (ids never reused, so sequential POSTs return n and n+1) | FR-006, AC-002 |
| title | TEXT | NOT NULL | FR-001 |
| description | TEXT | nullable (optional per Q3) | FR-001 |
| status | TEXT | NOT NULL, default `todo`, CHECK on the three allowed values | FR-001, FR-007 |

The Pydantic enum is the primary status validation (it produces the 422). The SQL CHECK is only a safety net.

## 5. REST API Contract

All bodies are JSON. `{id}` is an integer path parameter (a non-integer id gives FastAPI's default 422, per A-005).

| Method | Path | Request body | Success | Errors | Requirements |
| --- | --- | --- | --- | --- | --- |
| POST | `/tasks` | `{"title": str, "description"?: str, "status"?: enum}` | 201, task JSON | 422 (missing title or invalid status) | FR-001, FR-006, FR-007, AC-002, AC-003, AC-005 |
| GET | `/tasks` | none | 200, JSON list of tasks (empty list if none) | none | FR-002, AC-006 |
| GET | `/tasks/{id}` | none | 200, task JSON | 404 | FR-003, FR-008, AC-004, AC-007 |
| PATCH | `/tasks/{id}` | any subset of `title`, `description`, `status` | 200, updated task JSON | 404, 422 (invalid status) | FR-004, FR-007, FR-008, AC-003, AC-004, AC-008 |
| DELETE | `/tasks/{id}` | none | 200, `{"message": "Task deleted"}` | 404 | FR-005, FR-008, AC-001, AC-004 |

Task JSON shape (same for POST, GET, PATCH responses):

```json
{"id": 1, "title": "Buy milk", "description": null, "status": "todo"}
```

Implementation details that match the requirements exactly:

- POST uses `status_code=201`. All other success responses use FastAPI's default 200.
- 404 body: `raise HTTPException(status_code=404, detail=f"Task with ID {id} does not exist")`. FastAPI renders this as `{"detail": "Task with ID {id} does not exist"}` (FR-008, A-004). The same lookup helper is used by GET, PATCH and DELETE.
- DELETE returns the literal dict `{"message": "Task deleted"}` (FR-005).
- Invalid status on POST or PATCH: the `TaskStatus` enum in the Pydantic model makes FastAPI return 422 automatically. No custom handler (FR-007, A-005).
- PATCH with an empty body `{}` changes nothing and returns 200 with the current task. This is not an error case in the requirements.
- PATCH with an explicit `"title": null` or `"status": null` returns 422 (the columns are NOT NULL, so accepting null would cause an unhandled sqlite error and a 500). PATCH with `"description": null` is valid and sets the description to NULL. This uses only Pydantic validation, no custom exception handler (A-005 holds). (Design review DR-1.)
- Python 3.10 or newer and Pydantic v2 (bundled with current FastAPI) are assumed (`str | None` syntax, `model_dump`).
- Handlers are plain `def` functions (sync), which suits blocking `sqlite3` calls (FastAPI runs them in a threadpool).

## 6. Database Access Approach

- Standard library `sqlite3` with parameterized SQL (`?` placeholders). Never string-format user input into SQL.
- `database.py`:
  - `get_db_path()` returns `os.environ.get("TASKS_DB_PATH", "tasks.db")`. It is read at call time, not import time, so tests can change it.
  - `init_db()` opens a connection and runs the `CREATE TABLE IF NOT EXISTS` statement.
  - `get_db()` is a FastAPI dependency (generator). It opens a connection with `check_same_thread=False` (FastAPI may run dependency setup, handler and teardown on different threadpool threads) and sets `row_factory = sqlite3.Row`. It yields the connection, then closes it in `finally`. Write handlers (POST, PATCH, DELETE) call `conn.commit()` explicitly before returning, so data is durable before the response is produced regardless of when FastAPI runs dependency teardown. (Design review DR-2.)
- `main.py` calls `init_db()` in a `lifespan` handler at app startup.
- SQL per endpoint:
  - POST: `INSERT INTO tasks (title, description, status) VALUES (?, ?, ?)`. Use `cursor.lastrowid` to read the new row back.
  - GET list: `SELECT * FROM tasks ORDER BY id`.
  - GET one: `SELECT * FROM tasks WHERE id = ?`.
  - PATCH: fetch the row (404 if missing). Build `UPDATE tasks SET <supplied cols> WHERE id = ?` from the supplied fields only (column names come from the fixed Pydantic field set, never from user input). If no fields are supplied, skip the UPDATE. Re-select and return the row.
  - DELETE: fetch the row (404 if missing), then `DELETE FROM tasks WHERE id = ?`.

## 7. Data Flow

1. The client sends an HTTP request to a `/tasks` route.
2. FastAPI validates the path parameter and body against the Pydantic models. An invalid status, missing title or non-integer id gives 422 and the handler is not called.
3. FastAPI injects a per-request `sqlite3` connection through `get_db`.
4. The handler runs the SQL. For `{id}` routes, a missing row raises `HTTPException(404)`.
5. The handler returns a dict or list of dicts. FastAPI serializes it through the `Task` response model to JSON with the right status code.
6. Write handlers have already committed; `get_db` closes the connection.

## 8. Architecture Diagram

```mermaid
flowchart LR
    Client["HTTP Client / pytest TestClient"]

    subgraph App["FastAPI application (single process, uvicorn)"]
        direction TB
        Routes["src/main.py<br/>Routes: POST/GET/PATCH/DELETE /tasks<br/>FR-001..FR-005, FR-008"]
        Schemas["src/schemas.py<br/>TaskCreate, TaskUpdate, Task, TaskStatus<br/>FR-001, FR-004, FR-007"]
        DB["src/database.py<br/>init_db, get_db (sqlite3)<br/>FR-006, NFR-002"]
        Routes -- "validated by" --> Schemas
        Routes -- "Depends(get_db)" --> DB
    end

    SQLite[("SQLite file<br/>tasks.db / TASKS_DB_PATH<br/>table: tasks")]

    Client -- "JSON request" --> Routes
    Routes -- "JSON response<br/>200/201/404/422" --> Client
    DB -- "parameterized SQL" --> SQLite
```

## 9. Test Approach and DB Isolation

Tests use Pytest and FastAPI `TestClient` (needs `httpx`). Tests live in `tests/test_tasks.py`. Only happy-path behavior is tested, plus the explicit JIRA error cases (404 and invalid status 422).

Isolation: each test gets its own empty temporary SQLite file.

```python
# in tests/test_tasks.py (sketch of the fixture, not final code)
@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("TASKS_DB_PATH", str(tmp_path / "test_tasks.db"))
    with TestClient(app) as c:   # entering the context runs the lifespan -> init_db()
        yield c
```

- `get_db_path()` reads `TASKS_DB_PATH` when called, so the monkeypatched value takes effect without reloading modules.
- `tmp_path` is unique per test, so tests never share data, never touch the real `tasks.db`, and ids start at 1 in every test.
- No dependency overrides or mocks are needed.

Planned test coverage (all happy path, each mapped to a requirement):

| Test | Checks | Requirements |
| --- | --- | --- |
| create task with title only | 201, status `todo`, description null, id present | FR-001, AC-005 |
| create task with all fields | 201, fields echoed back | FR-001, AC-005 |
| sequential creates | ids are n and n+1 | FR-006, AC-002 |
| list tasks | 200, list contains created tasks | FR-002, AC-006 |
| get task by id | 200, correct task | FR-003, AC-007 |
| patch single field | 200, only that field changed | FR-004, AC-008 |
| patch multiple fields | 200, supplied fields changed, others kept | FR-004, AC-008 |
| delete task | 200, `{"message": "Task deleted"}`, later GET gives 404 | FR-005, AC-001 |
| invalid status on POST and PATCH | 422 | FR-007, AC-003 |
| PATCH with `"title": null` | 422 (not 500) | DR-1 |
| unknown id on GET, PATCH, DELETE | 404, body `{"detail": "Task with ID 999 does not exist"}` | FR-008, AC-004 |

## 10. Requirements Coverage

| Requirement | Satisfied by |
| --- | --- |
| FR-001 | `POST /tasks` in `main.py`, `TaskCreate` in `schemas.py` |
| FR-002 | `GET /tasks` in `main.py` |
| FR-003 | `GET /tasks/{id}` in `main.py` |
| FR-004 | `PATCH /tasks/{id}` in `main.py`, `TaskUpdate` in `schemas.py` |
| FR-005 | `DELETE /tasks/{id}` in `main.py` |
| FR-006 | `INTEGER PRIMARY KEY AUTOINCREMENT` in `database.py` |
| FR-007 | `TaskStatus` enum in `schemas.py` (422), SQL CHECK as safety net |
| FR-008 | `HTTPException(404, ...)` in the shared lookup helper in `main.py` |
| NFR-001 | FastAPI app |
| NFR-002 | `sqlite3` in `database.py` |
| NFR-003 | FastAPI JSON responses |
| NFR-004 | Single local process, local SQLite file, no external services |

## 11. Out of Scope (Architecture)

No ORM, no Alembic migrations, no repository or service layers, no async DB driver, no Docker or cloud setup, no authentication, no pagination, no custom exception handlers, no logging framework.
