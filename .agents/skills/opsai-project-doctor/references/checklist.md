# opsai-project-doctor checklist

## Read-only boundary

- Do not read secret values; only inspect whether sensitive files exist or are tracked.
- Do not query remotes unless the outer task explicitly authorizes it.
- Do not run project code, migrations, full tests, Docker, or database operations.
- Do not modify, stage, commit, push, merge, reset, clean, or switch Git.

## Check order

1. Project root and Git identity.
2. Branch, HEAD, working tree, index, untracked files, and locks.
3. AGENTS, project state, handoff, task pool, and current task.
4. Task IDs, states, dependencies, duplicate IDs, missing dependencies, and cycles.
5. Python, Django, pytest, Ruff, and test configuration metadata.
6. Docker, Compose, database configuration, and test/production separation clues.
7. Sensitive tracking and Skill discovery paths.

## Interpretation

- `WAITING_FOR_USER` is a legitimate approval state, not automatically a system failure.
- An explicit project statement that there is no authorized business implementation task is a valid `NO_ACTIVE_TASK` state, but its authorization status remains `NOT_AUTHORIZED`.
- Existing changes and untracked files are warnings; never clean or overwrite them.
- Unrun Docker, database, migration, or test checks must be reported as `NOT_TESTED`.
- Report evidence and stop when requirements, architecture, tasks, or rules conflict.
