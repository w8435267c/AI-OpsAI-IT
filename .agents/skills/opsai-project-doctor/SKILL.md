---
name: opsai-project-doctor
description: Use for read-only health checks of an OpsAI-IT project, including project identity, Git safety state, task authorization, test and runtime prerequisites, configuration exposure, and project-level Skill discovery. Do not use for ordinary programming questions, business feature work, document-only editing, or Git commit/push requests.
---

# OpsAI Project Doctor

This skill performs traceable, read-only project checks. It never auto-fixes, edits project files, changes task state, accesses databases or Docker, or performs Git write operations.

## Use when

- Checking whether an OpsAI project is ready for the next authorized development task.
- Checking project identity, Git safety, task authorization, test configuration, and runtime prerequisites.
- Providing read-only prerequisites to planning, testing, security, Django, Docker, or release workflows.

## Do not use when

- The request is ordinary programming advice, business feature development, or document-only editing.
- The request is Git commit, push, merge, rebase, reset, clean, or branch switching.
- The request requires database, Docker, production, or real-service operations.

## Inputs and prerequisites

Use the current working directory when it is unambiguous. Otherwise require an explicit project root. The helper can be called directly:

```powershell
python scripts/project_doctor.py --root D:\Desktop\OpsAI\AI-OpsAI-IT-fusion-integration-01
python scripts/project_doctor.py --root D:\Desktop\OpsAI\AI-OpsAI-IT-fusion-integration-01 --json
```

When YAML parsing is required on the approved Windows host, prefer the existing independent interpreter at `C:\Users\Administrator\.codex\tooling\opsai-skill-tools\.venv\Scripts\python.exe`; do not install dependencies. If that interpreter is unavailable, report the YAML check as blocked rather than changing the environment.

The path must be a Git repository and clearly belong to OpsAI. If required documents are missing, the current task state cannot be identified, dependencies are invalid, or an unauthorized high-risk prerequisite is found, report it and stop. An explicitly documented normal idle state with no authorized business implementation task is not itself a health-check failure; report it separately as `NO_ACTIVE_TASK` and `NOT_AUTHORIZED`.

If this Skill or its bundled script cannot be loaded or located, stop and report `BLOCKED`; never substitute another Skill, generic project audit, tests, migrations, or repair workflow.

## Workflow

1. Resolve `scripts/project_doctor.py` relative to this loaded Skill directory (not the inspected project root), then run it to collect project identity, branch, HEAD, and working-tree state.
2. Check locks, merge/rebase markers, worktrees, and tracked sensitive filenames; do not query remotes by default.
3. Safely parse `tasks/TASKS.yaml`, checking duplicate IDs, missing/self/cyclic dependencies, and legitimate `WAITING_FOR_USER` states.
4. Check control documents, PRD/ADR presence, Python/Django/pytest/Ruff metadata, and test isolation risks without executing project code.
5. Check Docker/Compose and database configuration presence without expanding secrets, starting services, or connecting to databases.
6. Record system, user, project Skill paths and PyYAML availability; distinguish disk presence, discovery, loading, and invocation.
7. Emit a readable or JSON report. Preserve evidence and do not make decisions when sources conflict.

## Safety and stopping rules

- Never read `.env`, passwords, tokens, cookies, private keys, or secret values; only inspect existence and tracking status.
- Do not access the network by default. Remote read-only queries require separate explicit authorization.
- If Git reports `dubious ownership` in a read-only Codex sandbox, do not edit Git configuration. When the outer task explicitly permits it, retry only the child process with `GIT_CONFIG_COUNT=1`, `GIT_CONFIG_KEY_0=safe.directory`, and the exact inspected root as `GIT_CONFIG_VALUE_0`; otherwise report `UNKNOWN`.
- Do not execute project scripts, Git hooks, migrations, full test suites, Docker commands, or downloaded scripts.
- If the path is not a valid OpsAI Git repository, the path is unsafe, the task is unknown, the dependency graph is invalid, or a write is requested, report `BLOCKED` or `FAIL` and stop.
- Existing changes, pending approval, or test isolation risks are project findings, not automatic implementation failures. Project health, current-task state, and business implementation authorization are separate dimensions.

## Output contract

The report includes project root, branch, HEAD, current task, `current_task_status`, `business_authorization_status`, overall status, checks, blocking issues, warnings, and next actions. Each check contains `check_id`, `category`, `status`, `summary`, `evidence`, and `remediation_suggestion`. `NO_ACTIVE_TASK` means the project explicitly documents that no business implementation task is currently authorized; it never authorizes a suggested or candidate task.

Use `PASS`, `WARN`, `FAIL`, `BLOCKED`, `NOT_TESTED`, `NOT_APPLICABLE`, or `UNKNOWN`. Exit codes are 0 for no failure/blocker, 1 for a definite failure, 2 for a prerequisite blocker, and 3 for invalid arguments or an unrecognized project.

## Collaboration

This skill supplies read-only prerequisites to `opsai-task-planner`, regression testing, E2E testing, security audit, Django development, Docker operations, and release acceptance. It may reference project-documentation, systematic-debugging, powershell-windows-ops, and testing-workflow, but it does not claim to implement multi-skill orchestration.

## Examples

```text
$opsai-project-doctor
Please perform a complete read-only health check of the current OpsAI project.
```
