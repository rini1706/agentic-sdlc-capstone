# Implementation Plan - KAN-1

Workflow ID: WF-2026-KAN-1
Inputs: requirements.md (APPROVED), architecture.md (revised by design review), design-review.md (APPROVED WITH CHANGES)
Approval Status: APPROVED (Approval Gate 2, 2026-11-28, explicit human approval).

## 1. Environment Facts

> Snapshot at planning time. Superseded after Gate 3: the repo now has commits, `gh` is available, and PR #1 (https://github.com/rini1706/agentic-sdlc-capstone/pull/1) was created on the user's request. Section 6 is kept as originally written.

- The git repo is on `main` with no commits yet and no remote.
- `gh` is not installed.
- Working tree is untracked only: `.claude/`, `.gitignore`, `.mcp.json`, `CLAUDE.md`, `context/`, `docs/`.
- `.gitignore` already ignores `*.db`, `__pycache__/`, `*.pyc`, `.venv/`, `venv/`, `.env`, `.pytest_cache/` (satisfies design decision D-7; no change needed).
- No `src/` or `tests/` exist yet.

## 2. Branch Strategy

Feature branch: `feature/KAN-1-task-management-api`

Because `main` has no commits, a branch cannot be created from it yet. Sequence (performed by the Developer step, not by this planner):

1. Before committing, inspect `.mcp.json` and `context/workflow-context.json` for secrets or tokens. Do not commit any secret. If `.mcp.json` holds a credential, exclude it from the commit and add it to `.gitignore`.
2. Create a baseline commit on `main` containing only the SDLC scaffolding and planning artifacts: `CLAUDE.md`, `.gitignore`, `.claude/` (excluding `settings.local.json`, already ignored), `.mcp.json` (if safe), `context/`, `docs/plans/KAN-1/`. Stage by explicit path, not `git add -A`.
3. Create and switch to `feature/KAN-1-task-management-api` from that baseline commit.
4. All application code, tests and later deliverables are committed on the feature branch. This keeps `main..feature` a clean diff for the PR.

## 3. Ordered Implementation Steps

Each step lists dependencies, files, and the requirements it satisfies. Steps are sequential.

| Step | Task | Depends on | Files | Satisfies |
| --- | --- | --- | --- | --- |
| T-01 | Create baseline commit on `main` and create the feature branch (Section 2). | none | (git only) | process |
| T-02 | Project setup: `requirements.txt` with `fastapi`, `uvicorn`, `pytest`, `httpx`. `pytest.ini` with `[pytest]` and `pythonpath = .`. Empty `src/__init__.py`. | T-01 | `requirements.txt`, `pytest.ini`, `src/__init__.py` | NFR-001, NFR-004, D-7 |
| T-03 | Database module: `get_db_path()` (reads `TASKS_DB_PATH` at call time, default `tasks.db`), `init_db()` with the `tasks` table (`INTEGER PRIMARY KEY AUTOINCREMENT`, NOT NULL title, nullable description, status default `todo` with CHECK), and `get_db()` generator (`check_same_thread=False`, `sqlite3.Row`, close in `finally`, no commit). | T-02 | `src/database.py` | FR-006, NFR-002, NFR-004, AC-002 |
| T-04 | Schemas: `TaskStatus(str, Enum)`, `TaskCreate`, `TaskUpdate` (with `field_validator("title", "status")` rejecting explicit null; `description: null` allowed), `Task` response model. | T-02 | `src/schemas.py` | FR-001, FR-004, FR-007, AC-003, DR-1/D-1 |
| T-05 | App and create/read endpoints: `FastAPI` app with `lifespan` calling `init_db()`, shared row lookup helper raising `HTTPException(404, "Task with ID {id} does not exist")`, `POST /tasks` (201, explicit commit), `GET /tasks` (ORDER BY id), `GET /tasks/{id}`. Plain `def` handlers, parameterized SQL. | T-03, T-04 | `src/main.py` | FR-001, FR-002, FR-003, FR-006, FR-008, NFR-003, AC-002, AC-004, AC-005, AC-006, AC-007 |
| T-06 | Update and delete endpoints: `PATCH /tasks/{id}` (`model_dump(exclude_unset=True)`, update only supplied columns, skip UPDATE on empty body, explicit commit, re-select), `DELETE /tasks/{id}` (200 `{"message": "Task deleted"}`, explicit commit). | T-05 | `src/main.py` | FR-004, FR-005, FR-007, FR-008, AC-001, AC-003, AC-004, AC-008, D-2, D-6 |
| T-07 | Tests: `client` fixture (`tmp_path` + `monkeypatch.setenv("TASKS_DB_PATH", ...)` + `with TestClient(app)`), then the 11 happy-path tests from architecture Section 9: create title-only, create all fields, sequential ids n/n+1, list, get by id, patch single field, patch multiple fields, delete then GET 404, invalid status 422 on POST and PATCH, PATCH `title: null` 422, unknown id 404 on GET/PATCH/DELETE. | T-06 | `tests/test_tasks.py` | AC-001 to AC-008, DR-1 |
| T-08 | Run `pytest` locally and record the real output (installing `requirements.txt` into a venv first if needed). Fix any failures. Do not claim a pass unless executed. | T-07 | none (results go to `docs/plans/KAN-1/test-results.md`) | NFR-001 to NFR-004, all ACs |
| T-09 | Post-development deliverables: code review, verification report, workflow execution report, and PR description (Section 5) under STORY_DIR. | T-08 | `docs/plans/KAN-1/code-review.md`, `verification-report.md`, `workflow-execution-report.md`, `pr-description.md` | CLAUDE.md final output |

Total: 9 steps (T-01 to T-09). T-02 to T-07 are the code steps; T-03 and T-04 are independent of each other but are ordered sequentially for simplicity.

## 4. Expected File List

Application and config:
- `requirements.txt`
- `pytest.ini`
- `src/__init__.py`
- `src/database.py`
- `src/schemas.py`
- `src/main.py`
- `tests/test_tasks.py`

STORY_DIR docs (`docs/plans/KAN-1/`):
- `requirements.md`, `architecture.md`, `design-review.md` (exist)
- `impl-plan.md` (this file)
- `test-results.md`
- `code-review.md`
- `verification-report.md`
- `workflow-execution-report.md`
- `pr-description.md`

Not committed (git-ignored): `tasks.db`, `.pytest_cache/`, `__pycache__/`, `.venv/`.

## 5. Commit Plan

Commits use the trailer `Co-Authored-By: Claude Code <noreply@anthropic.com>`. No hooks are skipped. Commits only happen after explicit instruction from the orchestrator.

On `main` (baseline):
1. `chore: add SDLC workflow scaffolding and KAN-1 planning docs` (T-01).

On `feature/KAN-1-task-management-api`:
2. `feat(KAN-1): add project setup and SQLite database module` (T-02, T-03).
3. `feat(KAN-1): add task schemas and create/read endpoints` (T-04, T-05).
4. `feat(KAN-1): add task update and delete endpoints` (T-06).
5. `test(KAN-1): add happy-path API tests` (T-07, plus T-08 fixes if any).
6. `docs(KAN-1): add test results, code review, verification and workflow report` (T-08, T-09).

The code review and verification steps may require follow-up fix commits on the same branch; these are added as extra commits rather than amending.

## 6. PR Hand-off (no remote, no gh)

- A GitHub PR cannot be created automatically. There is no remote and `gh` is missing.
- Preparation done in the repo: the feature branch with the commits above, and `docs/plans/KAN-1/pr-description.md` (title, summary, requirement-to-test mapping, real test output, and the attribution line).
- Manual hand-off for the human (Approval Gate 3 at final PR review):
  1. Create an empty GitHub repository.
  2. `git remote add origin <repo-url>`
  3. `git push -u origin main` and `git push -u origin feature/KAN-1-task-management-api`
  4. Open a PR from `feature/KAN-1-task-management-api` into `main` in the GitHub UI, pasting `pr-description.md`.
  Alternatively, install `gh`, authenticate, and run `gh pr create`.
- The orchestrator must not claim a PR was created unless the human confirms it. The workflow report should record the PR as "prepared, pending manual submission" until then.
- Pushing is never done without explicit user instruction.

## 7. Requirement Traceability

| Requirement | Steps | Verified by (T-07 test) |
| --- | --- | --- |
| FR-001 / AC-005 | T-04, T-05 | create title-only, create all fields |
| FR-002 / AC-006 | T-05 | list tasks |
| FR-003 / AC-007 | T-05 | get by id |
| FR-004 / AC-008 | T-04, T-06 | patch single field, patch multiple fields |
| FR-005 / AC-001 | T-06 | delete then GET 404 |
| FR-006 / AC-002 | T-03, T-05 | sequential creates |
| FR-007 / AC-003 | T-04, T-06 | invalid status on POST and PATCH |
| FR-008 / AC-004 | T-05, T-06 | unknown id on GET, PATCH, DELETE |
| DR-1 / D-1 | T-04, T-06 | PATCH `title: null` returns 422 |
| NFR-001 to NFR-004 | T-02, T-03, T-05 | whole suite runs locally |

## 8. Implementation Constraints (from design review)

- Use `with TestClient(app)` so lifespan runs `init_db()` (DR-5).
- Parameterized SQL only; PATCH column names come only from the fixed `TaskUpdate` fields (DR-7).
- Write handlers commit explicitly; `get_db` only closes (D-2).
- No ORM, service layer, custom exception handlers, pagination, auth, or extra fields.
- Python 3.10+ and Pydantic v2.
