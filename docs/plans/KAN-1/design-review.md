# Design Review - KAN-1

Workflow ID: WF-2026-KAN-1
Inputs: docs/plans/KAN-1/requirements.md (APPROVED), docs/plans/KAN-1/architecture.md

## 1. Review Summary

The architecture is a single FastAPI process, three source modules (`main.py`, `schemas.py`, `database.py`), stdlib `sqlite3`, and one test file. It is appropriately small for five CRUD endpoints and respects CLAUDE.md (no ORM, no service or repository layers, no extra infrastructure). The endpoint contract matches the approved requirements. Two small design gaps were found and fixed in architecture.md (DR-1, DR-2). No scope was added.

## 2. Requirement Coverage

| Requirement | Covered | Notes |
| --- | --- | --- |
| FR-001 / AC-005 | Yes | POST `status_code=201`; `TaskCreate` with optional description and status default `todo` |
| FR-002 / AC-006 | Yes | `GET /tasks`, ordered by id, empty list when none |
| FR-003 / AC-007 | Yes | `GET /tasks/{id}` |
| FR-004 / AC-008 | Yes | PATCH with `exclude_unset=True`; only supplied fields change |
| FR-005 / AC-001 | Yes | DELETE returns 200 and `{"message": "Task deleted"}` |
| FR-006 / AC-002 | Yes | `INTEGER PRIMARY KEY AUTOINCREMENT` |
| FR-007 / AC-003 | Yes | `TaskStatus` enum gives 422 on POST and PATCH; SQL CHECK as backstop |
| FR-008 / AC-004 | Yes | Shared lookup helper raises `HTTPException(404, "Task with ID {id} does not exist")` for GET, PATCH, DELETE |
| NFR-001 to NFR-004 | Yes | FastAPI, sqlite3, JSON, local single process |

No requirement is uncovered. No architecture element lacks a requirement.

## 3. Findings

| ID | Severity | Finding | Resolution |
| --- | --- | --- | --- |
| DR-1 | Medium | PATCH with `"title": null` (or `"status": null`) was unspecified. With `TaskUpdate` fields typed `X | None`, Pydantic accepts null. `exclude_unset=True` keeps it in the dump, so the handler would run `UPDATE ... SET title = NULL` and hit the NOT NULL constraint, giving an unhandled `sqlite3.IntegrityError` and a 500. | Fixed in architecture.md. See decision D-1. |
| DR-2 | Low | The database module committed in `get_db` teardown, after the response is built. With generator dependencies, teardown timing relative to the response differs between FastAPI versions, so a client could theoretically read before commit. | Fixed in architecture.md. See decision D-2. |
| DR-3 | Info | Python 3.10+ and Pydantic v2 are implied by `str | None` and `model_dump` but were not stated. | Stated in architecture.md Section 5. |
| DR-4 | Info | Contract checks: POST 201, GET/PATCH/DELETE 200, DELETE body, 404 detail text and 422 handling are all correct and match requirements exactly. | No change. |
| DR-5 | Info | Testability: the `TASKS_DB_PATH` environment variable is read at call time. The fixture combines it with `tmp_path`, `monkeypatch` and `TestClient` used as a context manager (which runs lifespan and `init_db`). This gives a fresh DB per test with no mocks or reloads. | No change. Implementers must use `with TestClient(app)`. |
| DR-6 | Info | `check_same_thread=False` is justified for FastAPI threadpool dependencies. Each request has its own connection, so there is no shared-connection risk. | No change. |
| DR-7 | Info | Dynamic `UPDATE ... SET <cols>` is safe because column names come from the fixed Pydantic field set and values are parameterized. | No change. Implementers must not use client-supplied keys outside the model. |

## 4. Agreed Design Decisions

- D-1 (resolves DR-1, the architect's noted gap): PATCH with explicit `null` for `title` or `status` returns 422. A `field_validator` on `TaskUpdate` rejects null for those two fields. `description: null` is allowed and clears the description. This relies on Pydantic validation only, so A-005 (no custom error handling) and the "no custom exception handlers" rule hold. It avoids a 500 and is consistent with FR-007 and the NOT NULL columns. One small extra test was added to the plan (PATCH title null returns 422).
- D-2 (resolves DR-2): `get_db` only closes the connection. POST, PATCH and DELETE handlers call `conn.commit()` explicitly before returning.
- D-3: Keep the three-module layout, stdlib `sqlite3`, sync handlers, and no service or repository layer.
- D-4: Keep both Pydantic enum validation (primary) and the SQL CHECK (backstop).
- D-5: Test isolation uses the `TASKS_DB_PATH` environment variable with `tmp_path` and `monkeypatch`. No dependency overrides.
- D-6: Empty PATCH body `{}` returns 200 with the unchanged task.
- D-7: `tasks.db` must be added to `.gitignore`. `httpx` must be in `requirements.txt` for `TestClient`.

## 5. Changes Made to architecture.md

1. Section 3, Schemas, `TaskUpdate`: added a `field_validator("title", "status")` that rejects explicit null with 422. `description: null` is allowed.
2. Section 5, implementation details: replaced the bullet "PATCH with `"title": null` is not specified ... left to default behavior" with the D-1 behavior. Added a bullet stating Python 3.10+ and Pydantic v2.
3. Section 3 (Database row) and Section 6 (`get_db`): `get_db` now closes only. Write handlers commit explicitly.
4. Section 7, step 6: updated to match (handlers commit, `get_db` closes).
5. Section 9, test table: added one row, "PATCH with `"title": null`, 422".

## 6. Open Issues

None blocking. Minor: the test table row for PATCH null is a small addition beyond the strict happy path. It is retained because it guards against a 500 and costs one short test.

## 7. Final Review Status

APPROVED WITH CHANGES. The required changes were applied to architecture.md. The design is ready for implementation planning.
