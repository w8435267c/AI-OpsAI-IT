---
name: opsai-regression-test
description: 安全盘点、规划并在明确授权的隔离合成环境中执行 OpsAI 回归测试；不用于自动运行真实项目测试或替代项目负责人授权。
---

# OpsAI 自动化回归测试

## SK-012-R3 evidence boundary

`--result-file` 外部 JSON 读取已禁用。提供该参数时必须在打开文件前返回 `FEATURE_DISABLED`，不得读取、解析、回显或依据外部报告生成 PASS。`inventory`、`plan`、静态 `preflight` 和授权合成 `execute` 保持可用；真实业务 pytest 仍禁止。

## R3 rolling-baseline and preflight boundary

`preflight` is static-only: it must not probe Python or pytest and must not create a validation directory. Only an explicitly authorized synthetic `execute` may create a fresh run directory and verify interpreter and pytest provenance. The fixed `AUTHORIZED_HEAD` is updated only by an explicit owner-authorized rolling baseline; it must never accept an arbitrary current HEAD.

用于 OpsAI-IT 测试资产盘点、变更范围规划、隔离环境前置检查、受控合成回归和证据化报告。默认只读；任何真实项目测试必须由负责人另行明确授权，并通过独立隔离检查。execute 默认创建固定验证根目录下的新运行目录。

## 强制边界

- 不读取真实 `.env`、凭据、数据库、Docker 数据卷或生产资源。
- 本项目本轮只允许执行仓库外固定合成测试；禁止真实 Django、pytest、Ruff、迁移、Docker、数据库及网络业务调用。
- 不修改业务代码、测试、S01/S02、任务或状态文件；不执行 Git 写操作，不安装依赖。
- 不把历史 S01/S02 结果、退出码 0 或模型推断当作当前授权或通过证据。
- 不接受输入文件、配置或变更列表中的任意命令；命令必须由脚本固定生成并以 argv 数组调用，带超时和 Python `-B`。
- execute 只接受固定正式项目身份、固定受保护路径和可信解释器白名单；`--owner-authorized` 只是调用方声明，不是身份认证。
- 不复用已有 synthetic/evidence 目录，不覆盖文件，不跟随符号链接、Junction 或 Windows 重解析点。
- pytest 使用固定配置、`--noconftest`、`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`、清理后的环境和实际 JUnit XML；网络、文件系统和数据库并未因此成为操作系统级沙箱。
- 关键前置条件未知时必须 BLOCKED；未运行时计数使用 `NOT_OBTAINED`/`NOT_EXECUTED`，不得填充为通过。

## 模式

- `inventory`：只读识别测试配置和资产，区分正式业务、Wagtail PoC、PostgreSQL 专项、浏览器 E2E 和 Skill 集成。
- `plan`：仅依据明确的 changed-file 列表推荐范围；未知模块不得猜测，不执行命令。
- `preflight`：检查路径、解释器、隔离、授权和目标；关键条件不确定即阻断。
- `execute`：本 Skill 只执行固定合成 pytest；必须同时具备负责人授权声明和独立安全门禁，禁止将真实项目作为目标。
- `evidence`：只分析实际输出文件并生成结构化结果；不得反向生成预期或臆造通过数。

详细契约见：

- [test-inventory.md](references/test-inventory.md)
- [test-isolation-policy.md](references/test-isolation-policy.md)
- [regression-selection-rules.md](references/regression-selection-rules.md)
- [report-contract.md](references/report-contract.md)

执行入口为 `scripts/regression_runner.py`。测试定义必须先固定，逐项记录定义、输入、预期、实际命令、退出码、JUnit 解析、断言、脚本 SHA256、证据路径和状态。外部 JSON 不能替代当前 JUnit 证据。保留 AC-01～AC-12 编号，不另行重定义。
