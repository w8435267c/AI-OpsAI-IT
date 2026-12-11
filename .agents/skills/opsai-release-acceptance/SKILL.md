---
name: opsai-release-acceptance
description: OpsAI 从单项任务到阶段、试点和生产发布的需求、工程、测试、安全、部署及审批验收规范。用于准备或审查发布门禁和验收报告；不自动发布、部署、迁移、回滚或批准生产。
---

# OpsAI 发布与交付验收

这是规范指导型 Skill。任何结论必须来自对应真实证据；Codex 声明、退出码、计划、合成测试、SQLite 结果或历史报告不能替代缺失的验收证据。

## 四层验收

- A 单项开发任务：只覆盖明确任务和其验收条件。
- B 项目阶段成果：覆盖阶段范围、兼容性和阶段证据。
- C 内网试点发布：覆盖试点环境、真实链路、数据保护和负责人验收。
- D 正式生产发布：覆盖生产环境、备份恢复、回滚、审批和维护窗口。

A 不等于 B，C 不等于 D；本轮不授予任何生产发布状态。

## 发布门禁

依次核验有效 PRD/需求、实施范围、实际文件和 Git 基线；真实专项/回归/浏览器/PostgreSQL 测试；身份、角色、受众、敏感信息、依赖和配置安全；版本、容器、迁移、备份、恢复和回滚；环境、负责人、范围、窗口、风险接受和停止条件。每项记录证据、状态和限制。

必须区分：`PASS`、`FAIL`、`BLOCKED`、`NOT_TESTED`、`NOT_APPLICABLE`、`ACCEPTED_WITH_LIMITATIONS`、`READY_FOR_REVIEW`、`NOT_APPROVED`。技术通过不等于负责人批准；关键门禁缺失不得靠改状态规避。

## 能力边界

S01/S02 仅人工监督项目检查/规划；S05 合成回归受限；S06 规划且禁止真实浏览器；S07 仅安全规划；S08 仅数据库测试规划；S03/S04 是开发指导；S09 是运维指导；S10 是交接指导。它们的安装不构成真实业务验收。

按需读取：`release-gate-policy.md`、`requirement-acceptance-matrix.md`、`quality-and-security-evidence-policy.md`、`deployment-and-rollback-readiness.md`、`release-acceptance-report-template.md`、`release-acceptance-checklist.md`。

本 Skill 不自动执行 Git、发布、部署、数据库、备份、恢复或数据操作。
