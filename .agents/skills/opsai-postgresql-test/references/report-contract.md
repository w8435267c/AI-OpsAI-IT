# S08 报告契约

JSON 必须包含 `schema_version`、`mode`、`project_identity`、`planning_status`、`isolation_status`、`authorization_required`、`database_execution_status`、`migration_execution_status`、`evidence_provenance`、`blocking_issues`、`limitations` 和 `next_actions`。

`PASS` 仅表示本次明确允许且有原始证据的检查通过；本版本不输出数据库执行 PASS。`FEATURE_DISABLED` 表示能力被安全关闭，`PLANNING_ONLY` 表示仅规划，`BLOCKED` 表示前置条件失败，`NOT_TESTED` 表示没有实际执行证据。
