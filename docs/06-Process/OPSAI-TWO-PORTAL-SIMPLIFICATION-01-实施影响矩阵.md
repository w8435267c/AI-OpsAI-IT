# OPSAI-TWO-PORTAL-SIMPLIFICATION-01 实施影响矩阵

基线：`fusion/wagtail-poc` / `edaace92b89dde3b43f4da2a1d9a074a10107cf3`。本文件是进入代码前的调查结论，不代表已完成实现或验收。

## 需求影响矩阵

| 范围 | 现有事实 | 本轮最小改动 | 验收边界 |
| --- | --- | --- | --- |
| 双端入口 | 用户端、知识管理、审核队列已存在 | 统一管理入口；审核入口降为兼容功能 | 普通员工不见管理入口，管理员不越权读取 |
| 知识管理员 | 现有管理员可编辑但无发布权限 | 新增独立 `self_publish_articleversion` 权限和服务端空间范围校验 | 编辑员、审核员、系统管理员均不自动取得该权力 |
| 自主发布 | 独立审核 Service 已有锁、CAS、媒体、事务、审计、Outbox、幂等 | 独立自主发布 Service 复用其安全校验与单一版本机制 | 不伪造 ReviewRecord；旧审核行为不变 |
| 数据语义 | ReviewRecord 仅表达审核结论 | 以最小新增“发布方式/操作事实”表达自主发布，历史记录不改写 | 迁移仅在隔离合成环境应用 |
| 任务治理 | Task 14A 已保存 | 暂停 Task 14；新增本专项为唯一当前任务；Task 14 依赖本专项 | 50 个唯一任务 ID、无循环依赖 |

## 精确代码白名单

候选修改：`apps/accounts/roles.py`、`apps/knowledge/models.py`、相应迁移、`apps/audit/models.py`、`apps/workflow/models.py`、`apps/workflow/services.py`、`apps/workflow/views.py`、`apps/workflow/urls.py`、管理模板/导航、相关测试。不得修改 `.env`、正式 Compose、持久数据库、真实账号或其他 Worktree。

## 兼容与回滚

旧审核 Service、Reviewer Scope、审核路由与历史 ReviewRecord 原样保留。新发布策略失败必须回滚同一事务中的版本指针、发布事实、审计、Outbox 与幂等结果；策略回退后仍可按旧审核链发布。未授权迁移真实员工角色。

## 分阶段验收

S01：V1.1B PRD、ADR、任务池及 YAML 结构校验。S02：角色迁移、权限矩阵和合成账号测试。S03：服务权限、CAS、幂等、媒体、回滚及旧审核回归。S04：桌面/手机管理页面验收。S05：独立 PostgreSQL 并发、浏览器和静态检查。每阶段仅报告实际执行结果。
