---
name: opsai-task-planner
description: Use for read-only OpsAI project task inspection, requirement analysis, task decomposition, dependency validation, authorization checks, and planning recommendations; never use it to implement, approve, or start business work.
---

# OpsAI Task Planner

This Skill produces a traceable, read-only plan for an OpsAI-IT project. It separates project health, task state, and business implementation authorization. A plan is not approval and never changes project files.

## Use when

- Inspecting the current OpsAI task and project state.
- Planning a clearly requested feature or documentation task.
- Validating a proposed task plan, dependencies, acceptance criteria, and authorization boundaries.
- Preparing a read-only handoff recommendation.

## Do not use when

- Implementing business code, tests, migrations, deployment, database, or Docker work.
- Modifying `TASKS.yaml`, `CURRENT_TASK.md`, `HANDOFF.md`, PRD, AGENTS.md, or project state.
- Committing, pushing, merging, rebasing, resetting, or changing Git configuration.
- Automatically selecting or starting a candidate business task.

## Required workflow

1. Read the actual project root, branch, HEAD, working-tree state, control documents, and task metadata.
2. Invoke the project-level `opsai-project-doctor` Skill first when available, using its approved interpreter and JSON contract. If S01 cannot be loaded, its script is unavailable, its result is malformed, or its project/HEAD does not match the inspected root, stop with `BLOCKED` or `UNKNOWN`; never fall back to project commands.
3. Distinguish `doctor_status`, `current_task_status`, and `business_authorization_status`. `NO_ACTIVE_TASK` means the project explicitly has no authorized business implementation task; it does not authorize a suggested task.
4. For `inspect` and `next`, report facts and candidate recommendations only. For `plan`, analyze the user's explicit request and produce bounded, independently verifiable tasks. For `validate`, check a supplied plan without executing it. For `handoff`, produce advice only; do not write `HANDOFF.md`.
5. Surface missing requirements, semantic ambiguity, conflicting documents, dependency blockers, unauthorized operations, and required owner decisions as explicit questions.

## Fail-Closed boundaries

- Do not run `manage.py`, pytest, Ruff, migrations, Docker, database commands, downloaded scripts, or project automation as a fallback.
- Do not install dependencies or read `.env`, credentials, tokens, cookies, private keys, or secret values.
- Do not interpret `DONE`, `WARN`, or a successful health check as business implementation authorization.
- Do not start V12-02 or any candidate task. Do not modify task state.
- If the task state is unknown, conflicting, or the requested scope is not authorized, report the blocker and stop the affected planning or implementation recommendation.
- Use only read-only Git commands. A Git `dubious ownership` warning must remain within S01's exact-path, process-only handling; do not broaden trust or edit Git configuration.

## Modes

- `inspect`: identify project, task, dependencies, blockers, and authorization state.
- `next`: recommend candidate next tasks without selecting or starting one.
- `plan`: turn an explicit user request into bounded implementation, test, acceptance, and optional commit-planning units.
- `validate`: validate a supplied plan's IDs, dependencies, acceptance criteria, scope, and authorization.
- `handoff`: produce a read-only handoff recommendation containing evidence, blockers, decisions, and next actions.

Read the relevant references before producing a mode-specific result:

- [planning-rules.md](references/planning-rules.md) for state and authorization rules.
- [task-template.md](references/task-template.md) for task decomposition fields.
- [acceptance-template.md](references/acceptance-template.md) for acceptance and test criteria.
- [approval-gates.md](references/approval-gates.md) for owner decisions and stopping conditions.

## Output contract

The helper emits JSON with these fields:

`schema_version`, `project_root`, `git_branch`, `git_head`, `mode`, `current_task`, `current_task_status`, `doctor_status`, `planning_status`, `dependency_status`, `candidate_tasks`, `proposed_plan`, `decision_requests`, `authorization_required`, `blocking_issues`, `warnings`, and `next_actions`.

The helper validates deterministic structure. Codex must perform semantic requirement analysis and must not claim that the script made business decisions.
