# ADR-0005：Task 12 范围裁决与 Wagtail 正式融合拆分

- 状态：Accepted
- 决策日期：2026-11-28
- 决策人：项目负责人
- 适用范围：Task 12 封板判定、Task 13～20 的依赖边界及后续 Wagtail 正式融合

## 背景

Task 12 的历史登记同时保存了 Django V1 写入链成果和 Wagtail 融合方向。ADR-0003 已明确 Task 12 V1 的正式实现为 Django `Article + ArticleVersion`，而 F01～F08 是隔离 PoC，尚未进入正式依赖、settings、路由或数据迁移。两类材料若不区分，会使 Wagtail 正式融合被错误当作 V1 封板的未完成条件。

本 ADR 是 2026-11-28 项目负责人批准的新增范围治理决定；它不删除、覆盖或否定 ADR-0002、ADR-0003、Task 12 原始历史登记、F01～F08 实验、历史提交或历史验收结果。

## 决策

1. OpsAI V1.1A 继续采用当前正式 Django 架构。
2. Task 12 的有效 V1 封板范围以 ADR-0003 为准：稳定 Article 身份、KB 编号、原子创建、草稿与版本链、自动/手动保存、CAS、管理端列表与编辑、草稿预览、历史管理与恢复、权限隔离、员工 Published-only 读取，以及对应隔离 PostgreSQL 与浏览器验收。
3. Task 12 的 390×844 窄屏浏览器验收仍为必需条件，不予豁免。
4. Wagtail 正式融合拆分为 `WAGTAIL-FORMAL-INTEGRATION-01`，状态为 `BACKLOG / unassigned`；未获单独实施授权。
5. 该新任务不作为 Task 13～20 的强制依赖。Task 13 对 Task 12 的既有依赖保持不变，Task 14 对 Task 13 的既有依赖保持不变。
6. Wagtail 正式融合必须另行完成正式依赖、settings/路由、模型与数据映射、唯一权威读写来源、权限封口、事务/发布链、持久 PostgreSQL、回退方案及演练的独立验收。

## 后果与边界

- 不维护 Django `ArticleVersion` 与 Wagtail Revision 的长期双写或双权威状态。
- 不降低既有权限、事务、版本隔离、安全或数据一致性要求。
- F01～F08 继续作为技术研究和后续任务输入，不能表述为正式接入或生产上线。
- 本 ADR 不使 Task 12 自动 DONE；仍须完成本轮实际安全回归、390×844 验收和项目负责人最终确认。
- 本 ADR 不授权 Task 13、Task 14 或 Wagtail 正式融合开发。

## 回滚

撤销本 ADR 只会恢复任务治理边界，不会回滚任何业务代码、数据库、迁移、Docker 配置或历史实验成果；如需重新把 Wagtail 融合纳入 Task 12，必须由项目负责人作出新的书面决策并重新评估依赖关系。
