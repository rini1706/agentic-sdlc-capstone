# Code Review - KAN-1

Workflow ID: WF-2026-KAN-1
Review iteration: 1
Branch: feature/KAN-1-task-management-api
Method: static read of the code (tests were not executed by the reviewer).

Files reviewed: src/__init__.py, src/database.py, src/schemas.py, src/main.py, requirements.txt, pytest.ini, tests/test_tasks.py, .gitignore. Compared against requirements.md (APPROVED), architecture.md, design-review.md and impl-plan.md.

## 1. Requirements compliance

| Requirement | Result | Evidence |
| --- | --- | --- |
| FR-001 POST 201, title required, description/status optional, status default todo | Met | `create_task` uses `status_code=201`; `TaskCreate` defaults |
| FR-002 GET list 200 | Met | `list_tasks`, ordered by id |
| FR-003 GET one 200 | Met | `get_task` |
| FR-004 PATCH any subset 200; only supplied fields change | Met | `model_dump(exclude_unset=True)`; empty body returns the current task |
| PATCH explicit null for title/status gives 422 | Met | `reject_null` validator (mode="before") in `TaskUpdate`; `description: null` is allowed |
| FR-005 DELETE 200 `{"message": "Task deleted"}` | Met | `delete_task` |
| FR-006 auto-increment integer ids | Met | `INTEGER PRIMARY KEY AUTOINCREMENT` |
| FR-007 invalid status gives 422 on POST and PATCH | Met | `TaskStatus` enum; SQL CHECK as safety net |
| FR-008 404 detail "Task with ID {id} does not exist" | Met | `get_task_or_404` shared by GET, PATCH and DELETE |
| NFR-001 to NFR-004 | Met | FastAPI, sqlite3, JSON, local only |

## 2. Correctness, security, architecture

- All SQL values use `?` placeholders. The only dynamic SQL is the PATCH `SET` clause. Its column names come from the fixed `TaskUpdate` field names, never from client input, so there is no injection path.
- Write handlers (POST, PATCH with changes, DELETE) call `conn.commit()` explicitly, as required by DR-2. Connections are closed in `finally`. `check_same_thread=False` is set as designed.
- `get_db_path()` is read at call time, so the test fixture's `TASKS_DB_PATH` takes effect.
- `*.db` and `.env` are git-ignored. No secrets, credentials or tokens are present in the code.
- Layout and responsibilities match architecture.md (three modules, no ORM, no extra layers). No extra features or unnecessary complexity were found.
- `src/__init__.py` is empty, which is intended.

## 3. Findings

BLOCKER: none.

MAJOR: none.

MINOR:
- M-1 (tests): `test_invalid_status_returns_422` checks POST and PATCH in a single test. A failure would not show which one broke. Optional split.
- M-2 (tests): There is no test for PATCH with `"status": null` returning 422, or for `"description": null` clearing the description. These are covered by the same validator as the tested `title: null` case. Optional.
- M-3 (dependencies): `requirements.txt` has unpinned packages. This is acceptable for a capstone and was specified in the architecture. Pinning would give reproducible installs. Optional.

## 4. Test coverage (happy path)

The tests cover create (title only and all fields), sequential ids, list, get, patch (single and multiple fields), delete then 404, invalid status 422, title null 422, and 404 on GET, PATCH and DELETE with the exact body. This is adequate for the happy-path scope. Each test uses an isolated temporary DB. Test pass/fail status is not asserted here; the verification stage must run pytest.

## 5. Verdict

The implementation meets the approved requirements and follows the architecture and design review. No blocking issues were found.

BLOCKING FINDINGS: NO
