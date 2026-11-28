# KAN-1: Task Management REST API (FastAPI + SQLite)

## Summary

Implements JIRA KAN-1 ("RP-REST API - Requirement Part1"): a simple Task Management REST API that lets a user create, view, update and delete tasks. Built with Python, FastAPI and SQLite, with a happy-path Pytest suite. Workflow ID: WF-2026-KAN-1. Source branch: `feature/KAN-1-task-management-api`, target: `main`.

JIRA: https://rinimpaul.atlassian.net/jira/browse/KAN-1

## Changes Made

- `src/database.py`: SQLite setup, tasks table (auto-increment id, status CHECK constraint), DB path read from `TASKS_DB_PATH` at call time.
- `src/schemas.py`: `TaskStatus` enum (`todo`, `in_progress`, `done`), `TaskCreate`, `TaskUpdate` (explicit null rejected for `title` and `status`), `TaskOut`.
- `src/main.py`: endpoints `POST /tasks` (201), `GET /tasks`, `GET /tasks/{id}`, `PATCH /tasks/{id}`, `DELETE /tasks/{id}` (`{"message": "Task deleted"}`), and the 404 body `{"detail": "Task with ID {id} does not exist"}`.
- `requirements.txt`, `pytest.ini`, `src/__init__.py`: project setup.
- `tests/test_tasks.py`: 14 happy-path tests, each using an isolated temporary database.
- `docs/plans/KAN-1/`: requirements, architecture, design review, implementation plan, code review, verification, changelog and this PR draft.

## Requirement / Acceptance Criteria to Test Mapping

| Requirement | AC | Test | Result |
| --- | --- | --- | --- |
| FR-001 | AC-005 | test_create_task_title_only | PASSED |
| FR-001 | AC-005 | test_create_task_all_fields | PASSED |
| FR-002 | AC-006 | test_list_tasks | PASSED |
| FR-003 | AC-007 | test_get_task_by_id | PASSED |
| FR-004 | AC-008 | test_patch_single_field | PASSED |
| FR-004 | AC-008 | test_patch_multiple_fields | PASSED |
| FR-004 | AC-008 (null clears description) | test_patch_description_null_clears_description | PASSED |
| FR-005 | AC-001 | test_delete_task_then_get_404 | PASSED |
| FR-006 | AC-002 | test_sequential_ids | PASSED |
| FR-007 | AC-003 (POST) | test_post_invalid_status_returns_422 | PASSED |
| FR-007 | AC-003 (PATCH) | test_patch_invalid_status_returns_422 | PASSED |
| FR-007 | AC-003 (PATCH status null, supporting) | test_patch_status_null_returns_422 | PASSED |
| FR-004 / A-005 | Supporting (title null rejected) | test_patch_title_null_returns_422 | PASSED |
| FR-008 | AC-004 (GET, PATCH, DELETE unknown id) | test_unknown_id_returns_404 | PASSED |

All eight FRs and eight ACs have at least one executed, passing test.

## Test Evidence

Command: `.venv/Scripts/python.exe -m pytest -v` (Python 3.11.9, pytest 9.2.0).

Result: **14 passed, 0 failed, 0 errors, 1 warning in 0.58s.**

The warning is a third-party `StarletteDeprecationWarning` (httpx with `starlette.testclient`) and does not affect results. The orchestrator independently re-ran pytest and also got 14 passed with the same single warning. Full output is in `docs/plans/KAN-1/verification.md`.

## Code Review Outcome

Iteration 1: BLOCKING FINDINGS: NO (no blockers, no majors). Three minor findings:

- M-1: `test_invalid_status_returns_422` covered POST and PATCH in one test. Handled: split into `test_post_invalid_status_returns_422` and `test_patch_invalid_status_returns_422`.
- M-2: No tests for PATCH `status: null` (422) or `description: null` (clears). Handled: added `test_patch_status_null_returns_422` and `test_patch_description_null_clears_description` (12 to 14 tests).
- M-3: `requirements.txt` is unpinned. Not changed: acceptable for a capstone and per the architecture; recorded as a known limitation.

## Known Limitations

- Deviation from JIRA: `description` and `status` are optional on `POST /tasks` (status defaults to `todo`), while the JIRA data model says "Required: yes". Human-approved during requirements clarification (Q3). The JIRA story was not modified.
- FR-001 to FR-004 and AC-005 to AC-008 are derived (not in JIRA), human-approved.
- Happy-path scope only. No authentication, pagination, filtering or extra fields. Other validation errors rely on FastAPI's default 422.
- `requirements.txt` is unpinned (M-3).
- `test_unknown_id_returns_404` checks GET, PATCH and DELETE in one loop, so a failure would not say which method broke.
- NFR-001 to NFR-004 are not tested explicitly.
- One third-party deprecation warning appears in the pytest run.

## Reviewer Checklist

- [ ] Endpoints, status codes and bodies match requirements.md (201 on POST, 200 on DELETE with `{"message": "Task deleted"}`, 404 detail text).
- [ ] The `description`/`status` optional-on-POST deviation from JIRA is acceptable.
- [ ] SQL uses `?` placeholders; the dynamic PATCH `SET` clause only uses fixed schema field names.
- [ ] No secrets, `.env` or `*.db` files are committed.
- [ ] `pip install -r requirements.txt` then `pytest` shows 14 passed.
- [ ] Code stays simple (three modules, no ORM, no extra layers).

🤖 Generated with [Claude Code](https://claude.com/claude-code)
