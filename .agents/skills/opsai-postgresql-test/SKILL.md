---
name: opsai-postgresql-test
description: 在明确授权的合成环境中盘点 PostgreSQL 测试需求、审查隔离与迁移回滚契约，并生成只读规划证据；不连接真实数据库或执行项目测试。
---

# OpsAI PostgreSQL Test

用于 OpsAI-IT 的 PostgreSQL 专项测试资产盘点、测试计划、隔离前置检查和迁移/回滚审查。当前版本是 planning/static-only：不导入项目代码，不读取 `.env` 或凭据，不连接 PostgreSQL，不执行 SQL、迁移、Docker、网络或真实项目测试。

## 安全边界

- 仅接受固定项目身份和仓库外合成根目录；路径必须通过边界、符号链接和重解析点检查。
- `inventory`、`plan`、`preflight`、`migration-review`、`evidence` 可生成规划或阻断证据；`execute` 固定返回 `FEATURE_DISABLED`。
- 不接受外部报告、任意 SQL、命令、数据库地址、驱动路径或连接字符串。
- 历史 S01-S07 报告只可作为参考，不能授权当前数据库执行。
- 缺少隔离条件、项目身份或负责人授权时 Fail-Closed，禁止猜测或自动补齐。

## 工作流

1. 先读取 `references/database-test-inventory.md` 和 `database-isolation-contract.md`。
2. 使用 `scripts/postgresql_test_runner.py` 做静态 inventory、plan、preflight 或 migration-review。
3. 按 `references/postgresql-test-case-matrix.md` 预先固定 S08-T01～T16 的预期。
4. 按 `references/migration-and-rollback-policy.md` 审查迁移风险；不可执行迁移，也不可声称回滚已验证。
5. 按 `references/report-contract.md` 区分 PLANNING_ONLY、BLOCKED、FEATURE_DISABLED、NOT_TESTED 和实际证据。

## 运行示例

```text
python -B scripts/postgresql_test_runner.py --mode inventory
python -B scripts/postgresql_test_runner.py --mode plan
python -B scripts/postgresql_test_runner.py --mode preflight
```

上述命令只产生 JSON 规划结果；不会启动 Django、数据库、Docker 或迁移。
