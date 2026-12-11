# Approval gates

Require an explicit owner decision before:

- modifying business code or project rules;
- changing task state or task-pool files;
- installing dependencies;
- accessing databases, Docker, production services, or real configuration;
- running formal project tests that may load real settings;
- Git Add, Commit, Push, Fetch, Pull, Merge, Rebase, Reset, or configuration changes.

If a request conflicts with an existing task, current HEAD, AGENTS.md, PRD, or authorization boundary, report `BLOCKED` or `WAITING_FOR_USER` and stop the affected operation.
