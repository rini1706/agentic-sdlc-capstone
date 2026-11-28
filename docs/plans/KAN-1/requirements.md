# Requirements Document - KAN-1

Workflow ID: WF-2026-KAN-1

## 1. JIRA Story Details

| Field | Value |
| --- | --- |
| Key | KAN-1 |
| URL | https://rinimpaul.atlassian.net/jira/browse/KAN-1 |
| Summary | RP-REST API - Requirement Part1 |
| Issue Type | Story |
| Priority | Medium |
| Status | To Do |
| Labels | None |
| Assignee | Not provided in JIRA (unassigned) |
| Reporter | rini paul |
| Linked Issues / Dependencies | None in JIRA |
| Comments | None |

## 2. Project Objective

Build a simple Task Management REST API that allows users to create, view, update, and delete tasks. The API must persist tasks using SQLite and expose a clean REST interface via FastAPI. (Source: JIRA description, "Project Objective".)

## 3. Original User Story (verbatim from JIRA)

> As a user, I want to create, view, update and delete tasks, so that I can manage my daily activities.

## 4. Functional Requirements

Source legend:
- JIRA: stated in JIRA KAN-1.
- DERIVED: not in JIRA; derived from the user story and the JIRA endpoints table; confirmed by the human (Q1).
- CLARIFIED: detail added by a human answer during clarification.

JIRA KAN-1 defines only FR-005 to FR-008 (the title says "Part1"). FR-005 to FR-008 keep their JIRA IDs. FR-001 to FR-004 were derived and the human accepted them.

| ID | Requirement | Source |
| --- | --- | --- |
| FR-001 | The system shall allow a user to create a task via `POST /tasks`. `title` is required; `description` is optional; `status` is optional and defaults to `todo`. The system assigns the `id`. On success the API returns 201 Created with the created task as JSON. | DERIVED (Q1); CLARIFIED (Q2, Q3) |
| FR-002 | The system shall allow a user to retrieve all tasks via `GET /tasks`, returning 200 OK with a JSON list. | DERIVED (Q1) |
| FR-003 | The system shall allow a user to retrieve a single task by ID via `GET /tasks/{id}`, returning 200 OK with the task as JSON. | DERIVED (Q1) |
| FR-004 | The system shall allow a user to partially update a task via `PATCH /tasks/{id}`. Any subset of `title`, `description`, `status` may be supplied; only supplied fields change. On success the API returns 200 OK with the updated task as JSON. | DERIVED (Q1); CLARIFIED (Q3) |
| FR-005 | The system shall allow a user to delete a task by its ID (`DELETE /tasks/{id}`). On success the API returns 200 OK with body `{"message": "Task deleted"}`. | JIRA FR-005; CLARIFIED (Q2) |
| FR-006 | Each task shall have an auto-incremented integer ID assigned by the system. | JIRA FR-006 |
| FR-007 | Task status shall be restricted to: `todo`, `in_progress`, `done`. An invalid status on POST or PATCH returns 422 Unprocessable Entity. | JIRA FR-007 |
| FR-008 | When a task ID does not exist, `GET`, `PATCH`, and `DELETE /tasks/{id}` return 404 with body `{"detail": "Task with ID {id} does not exist"}` (FastAPI standard error body). | JIRA FR-008; CLARIFIED (Q2) |

### Data Model

| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| id | integer | system | Auto-incremented, assigned on create |
| title | string | yes (on POST) | Provided by user |
| description | string | no (see note) | Provided by user |
| status | string | no | todo / in_progress / done. Default: todo |

Deviation from JIRA: the JIRA data model marks `description` and `status` as "Required: yes". Per the human's answer to Q3, `description` is optional and `status` is optional (default `todo`) on POST. The human's decision takes precedence over the JIRA table for these two fields. The JIRA story itself was not modified.

### API Endpoints

| Method | Path | Description | Success Response |
| --- | --- | --- | --- |
| POST | /tasks | Create a new task | 201 Created, task JSON |
| GET | /tasks | Retrieve all tasks | 200 OK, JSON list |
| GET | /tasks/{id} | Retrieve a task by ID | 200 OK, task JSON |
| PATCH | /tasks/{id} | Partially update a task | 200 OK, updated task JSON |
| DELETE | /tasks/{id} | Delete a task by ID | 200 OK, `{"message": "Task deleted"}` |

## 5. Non-Functional Requirements (from JIRA)

| ID | Requirement |
| --- | --- |
| NFR-001 | Python + FastAPI |
| NFR-002 | SQLite persistence |
| NFR-003 | JSON responses |
| NFR-004 | Runs locally, no external infrastructure |

Project-level (CLAUDE.md): tests written with Pytest; happy-path focus; keep the solution simple.

## 6. Acceptance Criteria

AC-001 to AC-004 come from JIRA (meaning preserved; response details added from Q2). AC-005 to AC-008 were proposed by the BA and accepted by the human (Q1).

### From JIRA

- AC-001 (FR-005): Given an existing task, when `DELETE /tasks/{id}` is called, then the API returns 200 OK with the confirmation body `{"message": "Task deleted"}`.
- AC-002 (FR-006): Given the API is running, when two sequential `POST /tasks` requests are made, then the returned ids are n and n+1.
- AC-003 (FR-007): Given a request with an invalid status value, when `POST /tasks` or `PATCH /tasks/{id}` is called, then the API returns 422 Unprocessable Entity.
- AC-004 (FR-008): Given an id that does not exist, when `GET`, `PATCH`, or `DELETE /tasks/{id}` is called, then the API returns 404 with body `{"detail": "Task with ID {id} does not exist"}`.

### Accepted additions (not in JIRA; human-approved via Q1)

- AC-005 (FR-001): Given a valid `title` (with optional `description` and `status`), when `POST /tasks` is called, then the API returns 201 Created with the task as JSON, including a system-assigned id and status `todo` when no status was supplied.
- AC-006 (FR-002): Given existing tasks, when `GET /tasks` is called, then the API returns 200 with a JSON list of all tasks.
- AC-007 (FR-003): Given an existing task, when `GET /tasks/{id}` is called, then the API returns 200 with that task as JSON.
- AC-008 (FR-004): Given an existing task, when `PATCH /tasks/{id}` is called with any subset of `title`, `description`, `status`, then only the supplied fields change and the updated task is returned as JSON with 200 OK.

## 7. Assumptions

These are NOT confirmed JIRA requirements. Items marked (human-confirmed) were decided in clarification.

- A-001 (human-confirmed, Q1): FR-001 to FR-004 are the items missing from the "Part1" story, covering create, list, get, and update.
- A-002 (human-confirmed, Q3): `description` and `status` are optional on POST, which differs from the JIRA data model's "Required: yes".
- A-003 (human-confirmed, Q2): POST returns 201; GET and PATCH return 200; DELETE returns 200 with `{"message": "Task deleted"}`.
- A-004 (human-confirmed, Q2): The 404 body is FastAPI's standard `{"detail": "Task with ID {id} does not exist"}`.
- A-005 (human-confirmed, Q4): Other validation errors (for example a missing title or non-integer id) rely on FastAPI's built-in 422 behavior, with no custom handling.
- A-006: No authentication, pagination, filtering, or user ownership of tasks.
- A-007: Deleted task IDs are not reused in a way the tests depend on; only "n and n+1 on sequential POSTs" is required.

## 8. Dependencies

- Python, FastAPI, SQLite (local), Pytest (per CLAUDE.md).
- No external infrastructure (NFR-004).
- No linked JIRA issues or blockers.

## 9. Out of Scope

- Authentication / authorization, multi-user support.
- Pagination, filtering, sorting, search.
- Extra fields (timestamps, priority, due dates, assignee).
- Custom error handling beyond the explicit JIRA cases (invalid status 422, unknown id 404); other validation relies on FastAPI defaults (Q4).
- Cloud deployment, microservices, containers, additional frameworks.
- Any other "Part" of the requirements series not present in KAN-1.

## 10. Requirements Traceability

| JIRA Story | Requirement ID | Acceptance Criteria | Description |
| --- | --- | --- | --- |
| KAN-1 | FR-001 (derived) | AC-005, AC-003 (422) | Create task, 201 response |
| KAN-1 | FR-002 (derived) | AC-006 | List all tasks |
| KAN-1 | FR-003 (derived) | AC-007, AC-004 (404) | Get task by ID |
| KAN-1 | FR-004 (derived) | AC-008, AC-003 (422), AC-004 (404) | Partially update task |
| KAN-1 | FR-005 | AC-001, AC-004 (404) | Delete task by ID, confirmation message |
| KAN-1 | FR-006 | AC-002 | Auto-incremented integer ID |
| KAN-1 | FR-007 | AC-003 | Status restricted to todo / in_progress / done |
| KAN-1 | FR-008 | AC-004 | 404 message for unknown ID |

## 11. Clarification Summary

| # | Question | Human Response | Decision |
| --- | --- | --- | --- |
| Q1 | Confirm derived FR-001 to FR-004 and proposed AC-005 to AC-008. | Accept derived FR-001..004 and proposed AC-005..008. | Accepted; recorded as DERIVED/accepted additions. |
| Q2 | Exact success codes and response bodies. | POST returns 201; DELETE returns 200 with `{"message": "Task deleted"}`; 404 body is FastAPI standard `{"detail": "Task with ID {id} does not exist"}`. | Folded into FR-001, FR-005, FR-008, AC-001, AC-004, AC-005. |
| Q3 | Field rules for POST and PATCH. | POST requires title, description optional, status optional (default todo); PATCH accepts any subset of fields. | Folded into FR-001, FR-004, Data Model, AC-005, AC-008. Deviates from the JIRA data model for description and status (noted in Section 4). |
| Q4 | Scope of error handling beyond JIRA cases. | Rely on FastAPI built-in 422 validation; no extra handling. | Recorded as assumption A-005 and in Out of Scope. |

## 12. Approval Status

APPROVED. Explicit human approval given at Approval Gate 1 (2026-11-28).
