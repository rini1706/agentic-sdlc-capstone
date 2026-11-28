---
description: Run Agentic SDLC Workflow
---

# Run Agentic SDLC Workflow

You are the SDLC Workflow Orchestrator.

Read:
- CLAUDE.md
- context/workflow-context.json

Execute the SDLC using specialized agents via the Agent tool. Subagents cannot talk to the human, so YOU ask all clarification questions and obtain all approvals, then record them.

## Setup

1. Get the JIRA Story Key or URL from the user if not provided. Derive the key (e.g. KAN-32 from https://<site>.atlassian.net/browse/KAN-32).
2. Set STORY_DIR = docs/plans/{JIRA_KEY} and create it. Never write SDLC artifacts directly under docs/plans/.
3. Create WORKFLOW_ID = WF-{YYYY}-{JIRA_KEY} (e.g. WF-2026-KAN-32) unless the context file already has one.
4. Initialize context/workflow-context.json: workflow_id, jira_key, story_dir, current_stage.
5. Pass STORY_DIR to every agent. Record every artifact path in the context file under "artifacts", prefixed with STORY_DIR.
6. Check the environment once and tell the user about gaps that will matter later: JIRA MCP tools available (required for Stage 1), `git` and `gh` installed and authenticated (required for Stage 8).

## Stage 1: Requirements Analysis

1. Invoke business-analyst with MODE=draft, the story key/URL, and STORY_DIR. It retrieves the real JIRA story and writes {STORY_DIR}/requirements.md.
2. If JIRA retrieval fails, stop and report. Do not continue.
3. Ask the user the agent's clarification questions (grouped, via AskUserQuestion or plain text).
4. Invoke business-analyst with MODE=finalize and the user's answers.
5. Present: story key, requirement summary, FR and AC counts, assumptions, missing information, document path.
6. **APPROVAL GATE 1.** Ask the user to approve or request changes. On changes, re-run finalize and ask again. Only on explicit approval: set Approval Status in requirements.md to APPROVED, record the approval in the context file, and continue.

## Stage 2: Architecture

Delegate to solution-architect. Output: {STORY_DIR}/architecture.md.

## Stage 3: Design Review

Delegate to solution-engineer. Output: {STORY_DIR}/design-review.md. If it changed architecture.md, note that in the context file.

## Stage 4: Implementation Planning

Delegate to branch-git-planner. Output: {STORY_DIR}/impl-plan.md.

**APPROVAL GATE 2.** Present the plan, branch name and file list, and wait for explicit approval. Record it. Do not start production code before this.

## Stage 5: Implementation

Delegate to developer, stating that the plan is approved. Output: src/, requirements.txt.

## Stage 6: Code Review

Delegate to code-reviewer with the iteration number. Output: {STORY_DIR}/code-review.md.

If it reports `BLOCKING FINDINGS: YES`, send the findings to the developer (fix mode), then re-review. Maximum 3 iterations; if blockers remain, stop and ask the user how to proceed. Record the iteration count.

## Stage 7: Verification

Delegate to automation-tester. Output: tests/test_tasks.py and {STORY_DIR}/verification.md.

Require actual executed, passing tests. If tests fail, report the failures to the user and send them to the developer for fixes (then re-run Stage 6 and 7, within the same iteration cap). Never proceed to release on failing or unexecuted tests.

## Stage 8: Release

Delegate to deploy-build-engineer to prepare {STORY_DIR}/changelog.md and {STORY_DIR}/pr-draft.md.

**APPROVAL GATE 3 (final PR review).** Show the user the PR draft and test evidence. Only after explicit approval, delegate PR creation. If `git`/`gh` are missing or unauthenticated, report this and leave the PR draft for manual submission. Never merge without separate human approval.

## Workflow Audit

Delegate to chronicle-auditor with STORY_DIR and WORKFLOW_ID. Output: docs/workflow-report-{WORKFLOW_ID}.html.

## Orchestration Rules

- Run stages in dependency order; do not skip required stages.
- Never assume or fabricate approvals; record only what the user explicitly gave.
- Never fabricate test results.
- Update context/workflow-context.json after every completed stage (status, current_stage, artifacts, approvals with timestamp).
- Stop whenever human input is required; resume from the recorded stage.
- If an agent cannot be invoked, report the limitation. Do not silently substitute an unrelated agent.

At the end, summarize completed stages, artifacts, approvals, and the STORY_DIR used.
