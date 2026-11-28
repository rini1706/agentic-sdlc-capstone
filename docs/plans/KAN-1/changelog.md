# Changelog - KAN-1

Workflow ID: WF-2026-KAN-1
Branch: feature/KAN-1-task-management-api
Date: 2026-11-28

## Added

- Project setup: `requirements.txt`, `pytest.ini`, `src/__init__.py`.
- SQLite database module `src/database.py` (tasks table with `INTEGER PRIMARY KEY AUTOINCREMENT` and a status CHECK constraint; DB path read from `TASKS_DB_PATH` at call time).
- Pydantic schemas `src/schemas.py` (`TaskStatus` enum, `TaskCreate`, `TaskUpdate`, `TaskOut`; PATCH rejects explicit null for `title` and `status`).
- FastAPI endpoints in `src/main.py`:
  - `POST /tasks` (201)
  - `GET /tasks` (200)
  - `GET /tasks/{id}` (200)
  - `PATCH /tasks/{id}` (200, partial update)
  - `DELETE /tasks/{id}` (200, `{"message": "Task deleted"}`)
  - 404 `{"detail": "Task with ID {id} does not exist"}` for unknown ids.
- Happy-path Pytest suite `tests/test_tasks.py` (14 tests, isolated temp DB per test).
- SDLC documents under `docs/plans/KAN-1/`: requirements, architecture, design review, implementation plan, code review, verification report, changelog, PR draft.

## Changed

- Tests refined during verification (code-review M-1, M-2): `test_invalid_status_returns_422` split into POST and PATCH tests; added PATCH `status: null` 422 test and PATCH `description: null` clears-description test (12 to 14 tests). No `src/` changes.

## Deviations from JIRA

- `description` and `status` are optional on `POST /tasks` (status defaults to `todo`), whereas the JIRA data model says "Required: yes". Human-approved during requirements clarification (Q3).

## Test evidence

`.venv/Scripts/python.exe -m pytest -v`: 14 passed, 0 failed, 0 errors, 1 warning (third-party StarletteDeprecationWarning about httpx with the Starlette TestClient). The orchestrator independently re-ran pytest with the same result.

## Known limitations

- Happy-path scope only; no authentication, pagination, filtering, or extra fields.
- `requirements.txt` is unpinned (code-review M-3, left as is).
- `test_unknown_id_returns_404` checks GET, PATCH and DELETE in one loop.
- NFR-001 to NFR-004 are not tested explicitly.
- The Pytest run emits one third-party deprecation warning.
