---
name: opsai-dev-workflow
description: OpsAI 统一开发工作流与人工监督授权门禁。用于把需求、规划、开发、测试、安全、验收、交付、部署准备和交接路由到 S01-S11；不自动执行命令、业务开发、测试、部署、发布或生成授权。
---

# OpsAI 统一开发工作流

本 Skill 是人工监督下的半自动编排规范，不是无人监督执行器。先读取项目规则、任务控制文件、真实 Git/工作区和能力注册表，再选择最小 Skill 集合。

## 工作流阶段

W01 身份/状态核验；W02 需求分析；W03 任务拆解与影响；W04 负责人确认及实施授权；W05 后端/前端开发；W06 测试规划与独立授权验证；W07 安全审查；W08 功能验收；W09 Git 交付准备；W10 部署/发布准备；W11 交接；W12 阶段收口。跳过阶段必须说明理由。

## 路由

- 需求规划：S01 + S02。
- Django 后端：S01 + S02 + S03，按影响补 S05/S07/S08/S11。
- 前端：S01 + S02 + S04，按影响补 S03/S05/S06/S07/S11。
- 全栈：S01 + S02 + S03 + S04，按需补测试、安全、验收。
- 故障：S01 + S09；程序缺陷再选开发 Skill。
- 数据库问题：S03 + S08 + S09；当前只规划，不连真实数据库。
- 发布部署：S09 + S11；无发布授权时只做计划。
- 中断恢复：S10 + S01 + S02；不得信任历史交接直接继续。

不得自动调用所有 Skill，也不得在能力禁用时用其他工具绕过门禁。

## 授权、状态与 Fail-Closed

静态调查、文件实施、测试、迁移生成/执行、Docker、数据、Git 暂存/提交/推送、试点和生产发布均是独立授权。调用方输入的授权字段只是声明，不能证明负责人身份；S12 不生成批准。

任务状态、验证状态、审批/交付状态必须分开记录。需求不明、身份不明、任务冲突、Skill 缺失、能力禁用、关键失败、强制验证缺失、未知工作区变化、HEAD 变化或会话中断时停止受影响流程。禁止自动修复、无限重试、跳过门禁或把 UNKNOWN/NOT_TESTED 改成 PASS。

## 运行场景与证据

支持 `inspect`、`plan`、`next`、`review`、`resume`、`handoff` 的规划指导；`execute` 永久返回 `FEATURE_DISABLED`。`scripts/workflow_gate.py` 只做内存状态判断和 JSON 输出，不执行命令、不读文件、不连网络、不调用其他 Skill。

报告至少包含 `schema_version`、`workflow_id`、`task_id`、`task_type`、`project_identity`、`current_stage`、`task_status`、`required_skills`、`available_capabilities`、`disabled_capabilities`、`authorization_status`、`verification_status`、`blocking_issues`、`warnings`、`evidence_provenance`、`decision_requests`、`next_actions`、`delivery_status`。规划、合成验证和真实执行必须分离。

按需读取：`skill-capability-registry.md`、`workflow-state-machine.md`、`authorization-and-baseline-policy.md`、`task-routing-rules.md`、`execution-and-failure-policy.md`、`evidence-and-status-contract.md`、`resume-and-handoff-policy.md`、`workflow-acceptance-checklist.md`。
