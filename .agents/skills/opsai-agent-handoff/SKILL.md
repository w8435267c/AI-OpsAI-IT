---
name: opsai-agent-handoff
description: OpsAI 跨会话、跨设备及跨 AI 工具的项目交接与恢复门禁。用于编写或审查交接材料、核对 Git/工作区/任务授权和处理恢复冲突；不自动迁移、拉取、推送或启动业务任务。
---

# OpsAI 跨会话与跨设备项目交接

这是规范指导型 Skill，不是迁移工具。先读取 `AGENTS.md`、`docs/PROJECT.md`、`docs/PROJECT_STATE.md`、`docs/HANDOFF.md`、`tasks/TASKS.yaml` 和 `tasks/CURRENT_TASK.md`（存在时），再核对真实 Git 与工作区。

## 信息优先级与停止规则

当前负责人授权、有效 `AGENTS.md`、PRD/ADR、当前任务控制文件、实际 Git/工作区、当前会话证据、历史交接、AI 推测依次承担不同职责。冲突时记录双方、影响和证据，保持 UNKNOWN/待确认，不覆盖状态、不恢复或删除文件。历史交接不构成当前授权。

交接不等于实施授权。不得自动 Clone、Pull、Fetch、Push、数据库迁移、启动测试或业务任务；Git 写操作、环境变更和跨设备复制均需新的明确授权。

## 三类交接

- 同机换会话：当前任务、已/未完成、修改文件、技术决策、测试、缺陷、下一步、授权和停止条件。
- 跨电脑：另加真实路径、仓库/分支/HEAD、未提交与未跟踪文件、环境差异、未交付成果、数据库/媒体边界及目标机复核项。
- 跨 AI：使用可独立理解的材料；不上传源码、凭据或业务数据，不转移历史授权，不把历史状态写成实时状态。

## 接收恢复门禁

新会话必须核验项目身份、规则、分支、HEAD、工作区、交接与现场一致性、任务和授权，再报告恢复结果与冲突，并获取必要的新授权。使用 `references/handoff-report-template.md` 生成模板，不生成正式项目交接报告。

按需读取：`context-source-priority.md`、`handoff-workflow.md`、`handoff-report-template.md`、`cross-device-handoff-policy.md`、`resume-and-conflict-policy.md`、`handoff-acceptance-checklist.md`。

禁止在交接材料写入密码、Token、私钥、`.env` 正文或业务数据。状态必须区分 DONE、READY、WAITING_FOR_USER、BLOCKED、NOT_TESTED 等含义。
