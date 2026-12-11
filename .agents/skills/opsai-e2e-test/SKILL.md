---
name: opsai-e2e-test
description: OpsAI-IT 端到端测试资产盘点、场景规划、合成校验与证据契约审查；当前版本禁止真实浏览器、登录、Django、Docker、数据库和网络执行。
---

# OpsAI E2E test planning

## R2 evidence boundary

External `--synthetic-report` ingestion is disabled. Supplying that option must return `BLOCKED` before opening the file; no external JSON, URL, credential, browser claim, or raw report may be read or echoed. Fixed synthetic cases remain available for static contract validation, while real browser and business E2E execution remain `NOT_TESTED`.

本 Skill 当前只做只读盘点、场景规划、固定合成校验和证据结构审查。`inspect`、`smoke`、`scenario`、`regression`、`evidence` 均不得启动浏览器、导入 Playwright、访问 URL、登录真实账号、运行 Django/pytest/Docker/数据库或执行任意调用方命令。

历史 S01/S02/S05 结果只能作为参考，不构成当前执行授权。所有当前结果必须区分 `SYNTHETIC` 与 `REAL_EXECUTION`；本版本没有真实执行能力，未执行不得报告 PASS。

执行入口：`scripts/e2e_runner.py`。输入只允许固定参数和固定测试资产，不接受任意脚本、URL、外部地址、项目外输入文件或命令字符串。正式业务项目和 Wagtail PoC 必须分开记录；无法确认的角色、预期或测试资产标记 UNKNOWN/NOT_TESTED。
