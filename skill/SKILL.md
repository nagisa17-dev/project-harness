---
name: project-harness
description: Create and maintain concise project planning and handoff documents. Use when starting a project or when asked to install or update a project harness.
---

# Project Harness

Create a small set of documents that lets another session understand the goal, current state, and next action. Continue with the requested project work after creating the initial documents.

## Before starting

Read the applicable project instructions. When `docs/harness/` or `MASTER_PLAN.md` exists, use maintenance mode and preserve existing work. Respect a `.no-harness` marker or a user's request to skip the harness.

## Initial scaffold

Read the templates in `assets/templates/` and replace each `{{PLACEHOLDER}}` with a known value or `TODO`. Do not invent test results or operational details. Create these files if absent.

- `CLAUDE.md` from `CLAUDE.md.template`, or integrate the project-specific material into existing agent instructions.
- `LESSONS_LEARNED.md`.
- `docs/harness/MASTER_PLAN.md`, `CHECKLIST.md`, and `STATE.md`.
- `.gitignore` from `gitignore.template` if no ignore file exists. Merge relevant entries into an existing file without overwriting it.

Initialize Git and commit only if the user or the project's instructions authorize those actions. Continue the original task.

## Once the project runs

Create `RUNBOOK.md` using commands verified in the actual environment and create a `WORKLOG.md` entry. Add `FILE_INDEX.md` when the project has more than eight source files. Add `SLO.md` for a scheduled or continuously operating service, `SOP.md` for a repeated operation, and `SELECTOR_MAP.md` or `AUTH_FLOW.md` when their subjects apply. Fill templates from verified facts and leave unknown values as `TODO`.

## Maintenance

At the start of a session read `LESSONS_LEARNED.md`, `docs/harness/STATE.md`, and the latest `WORKLOG.md` entry. Resume from `next_action` when appropriate. At the end, update `STATE.md`, add a concise worklog entry, check the plan and checklist against the code, and update the runbook or file index if necessary. Record reproducible lessons and unresolved risks. Never record credentials in these files.
