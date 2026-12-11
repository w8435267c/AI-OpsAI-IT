# Planning rules

- Project health, current-task state, and business implementation authorization are separate.
- `NO_ACTIVE_TASK` is valid when the project explicitly documents that no business implementation task is active. It never authorizes a candidate task.
- `WAITING_FOR_USER` and `OWNER ACCEPTANCE PENDING` require owner confirmation.
- `DONE` means the recorded task is complete; it does not authorize the next task.
- `UNKNOWN`, conflict, invalid YAML, missing dependencies, mismatched HEAD, or missing S01 evidence blocks affected planning.
- Suggestions are not approvals. V12-02 and other candidate tasks must not be started automatically.
- Do not read secrets or execute project code, tests, migrations, Docker, database, or Git write operations.
