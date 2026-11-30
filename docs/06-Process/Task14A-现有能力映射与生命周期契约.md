# Task 14A：现有能力映射与知识生命周期契约

日期：2026-11-29

任务：Task 14「开发反馈、下架和复审」的唯一当前阶段 Task 14A。

基线：`fusion/wagtail-poc` / `894483ab1fd60ce72e8225d08a58a54586d9a80e`。

边界：本文件是静态代码、PRD、Git 与历史验收证据的映射和实施契约；不修改业务代码、模型、迁移、配置或运行环境，不启动 Task 14B。

## 1. 原始范围与验收映射

| PRD / Task 14 要求 | 当前依据 | 状态 | 真实缺口 | 建议阶段 |
| --- | --- | --- | --- | --- |
| KB-009：下架或不可见知识不得作为正常结果展示 | `selectors.visible_articles()` 限制 `ArticleStatus.ACTIVE`；首页、分类、搜索、详情、反馈、媒体均复用员工可见集合 | IMPLEMENTED（读取拒绝） | 没有授权操作入口、原因、事务、幂等和审计 | 14B |
| KB-010：已解决/未解决，可选原因 | `FeedbackRecord`、`submit_employee_feedback()`、详情 POST、`e16125c` | PARTIAL | MVP 已有结果和幂等；没有可选原因、管理端反馈队列/处理记录 | 14C |
| KB-011：未解决时受控服务跳转 | `service_desk.request_entry`、反馈 E2E | IMPLEMENTED | 真实 ITSM 与生产配置不在本任务范围 | 不新增 |
| KB-018：管理员紧急下架并填写原因 | `ArticleStatus.OFFLINE`、`ReviewDecision.OFFLINE` 与评论约束存在 | NOT_IMPLEMENTED | 没有 Service、角色入口、原因持久化、审计/Outbox 或并发保护 | 14B |
| KB-020：负责人、复审日期、到期规则 | `owner`、`review_due_at`、索引与编辑表单存在 | PARTIAL | 没有到期队列、复审操作、继续有效/修订/下架流程或提醒实现 | 14D |
| RBAC-003 / RBAC-004：服务端受众和私有媒体保护 | `employee_visible_articles()`、`can_read_article()`、`get_employee_media_link()` | IMPLEMENTED | 14B 必须回归验证状态变更即时收紧所有入口 | 14B 回归 |
| Task 14：归档、受控恢复、永久审计 | 模型枚举和 `ReviewRecord` 基础存在 | NOT_IMPLEMENTED | 无归档/恢复 Service、无生命周期审计事件、无受控恢复入口 | 14B / 14E |

`EMPLOYEE-RESOLUTION-FEEDBACK-MVP-01` 已由提交 `e16125c4329a366a88f872cd90e4de5058373dd5` 实现；其隔离 PostgreSQL 专项 10/10、桌面/390×844 以及负责人补验结论均为历史 `DONE / PASS`。不得在 14B 重复实现员工反馈。

## 2. 已有能力与边界

- `Article.article_status` 已有 `active`、`offline`、`archived`；`current_published_version` 和 `latest_working_version` 分别保存员工正式指针与工作版本指针。
- `Article.owner`、`review_due_at`、`effective_at` 及索引已存在；没有风险等级字段、复审周期字段或自动下架策略字段。
- `ReviewRecord` 已支持 `periodic_review`、`emergency_review` 与 `continue_valid`、`revision_required`、`offline` 枚举，并要求 `offline` 等决定填写意见；尚未有写入这些复审记录的正式 Service 或 Web 入口。
- `AuditEvent` 和 `WorkflowOutboxEvent` 为 Task 13 的追加式事务基础；现有事件枚举没有下架、归档、复审或恢复事件，幂等操作枚举也没有对应操作。
- 管理端列表可查看 offline/archived 文章，Django Admin 仅提供字段展示；没有生命周期操作按钮。直接改字段不满足 Task 14 的权限、审计、事务和幂等要求。

## 3. 员工与媒体访问契约

所有员工读取必须继续以 `employee_visible_articles()` / `visible_articles()` 为唯一业务可见性来源：`ACTIVE`、空间启用、生效时间、当前 `PUBLISHED` 版本及拒绝优先受众规则缺一不可。

| 入口 | 当前统一保护 | 14B 回归要求 |
| --- | --- | --- |
| 首页、分类、搜索与结果数量 | `employee_visible_articles()` | 下架/归档后不出现，数量同步收紧 |
| 知识详情、反馈、服务跳转 | `get_employee_article_detail()` / `employee_visible_articles()` | 旧链接返回不泄露存在性的拒绝；不写入反馈、不跳转 |
| 图片、附件与直接媒体 URL | `get_employee_media_link()` + 当前已发布版本 + clean 媒体 | 下架/归档后直接 URL 同样拒绝 |
| 审核与管理历史 | 专用 Reader/角色与空间 Scope | 员工不可见，授权管理人员可保留审计/历史查看 |

## 4. 生命周期契约

### 4.1 紧急下架

目标是锁定 `Article` 主记录并将 `article_status` 从 `active` 变为 `offline`，不删除、改写或取消当前已发布版本、草稿、审核记录、反馈或媒体关联。原因必填，并以 `ReviewRecord(review_type=emergency_review, decision=offline)`、追加式 `AuditEvent` 和去重 `WorkflowOutboxEvent` 在同一 `transaction.atomic()` 内持久化。

权限建议：知识库管理员具备全局执行权；审核员仅在既有 `ReviewerSpaceScope` 覆盖且拥有新增专用权限时可执行。编辑员、作者、普通员工和系统集成管理员不得执行。最终权限码与是否允许审核员下架需负责人确认。

重复下架使用 Idempotency-Key；同一目标/请求指纹安全重放，不同请求体冲突拒绝。批准发布和下架均以 Article 行锁为第一把锁，禁止在未持锁状态下检查或写入指针。若批准先完成且下架后获得锁，最终为 offline；若下架先完成，批准服务必须被 14B 增加的 active 前置条件安全拒绝，避免重新暴露员工内容。

### 4.2 归档

仅允许 `offline → archived`，必须填写归档原因；不允许从 `active` 直接归档。归档后员工侧仍完全拒绝，授权管理人员可通过后续专用 Reader 查看历史、审核、反馈和媒体元数据；严禁硬删除。归档与复审竞争时同样先锁 Article，复审发现 `archived` 必须安全拒绝。

### 4.3 到期复审

`review_due_at` 到期本身不等于下架：现有选择器已经证明逾期文章仍可见。低风险继续展示、高风险自动下架、风险等级来源、提前提醒时间、复审周期和到期策略属于 PRD TBD-06/TBD-12，尚未冻结，不在 14B 擅自实现。

14D 应在负责人裁决后实现：到期候选查询、复审待办、继续有效（更新 `review_due_at`）、需要修订（创建/复用工作版本并走 Task 13 提交审核）与紧急下架（复用 14B Service）。通知投递由 Task 16，不在 Task 14 新建 Worker。

### 4.4 受控恢复

offline/archived 不得直接改回 `active`。恢复必须创建或使用新的 `DRAFT`，复核受众、负责人、复审日期和 clean 媒体，再复用 Task 13 提交/审核/批准发布；只有批准发布事务可以使文章重新对员工可见。恢复事件、原因、前序状态和来源版本必须追加审计。该能力留给 14E。

## 5. Task 14 子任务路线

| 阶段 | 交付边界 | 依赖 | 独立验收 |
| --- | --- | --- | --- |
| 14A | 能力映射、契约与 14B 白名单 | 已完成 | 本文档、治理状态、YAML 校验 |
| 14B | 紧急下架与归档 | 14A + 权限裁决 | 事务/权限/幂等/审计、员工和媒体隔离、PostgreSQL 并发、浏览器验收 |
| 14C | 管理端反馈队列与处理记录 | 现有反馈 MVP | 不重复员工反馈；安全队列、脱敏处理与审计 |
| 14D | 到期复审机制 | 14B + 风险策略裁决 | 到期候选、继续有效、修订重审、紧急下架复用 |
| 14E | 受控恢复 | 14B、14D | 仅经 Task 13 审核发布恢复可见性 |
| 14F | 管理端集成与完整验收 | 14B–14E | 角色/移动端/隔离 PostgreSQL 全链验收 |

## 6. Task 14B 精确开发任务书（待单独授权）

### 目标与范围

实现紧急下架与归档的唯一事务 Service 及管理端最小入口；不实现反馈队列、到期提醒、复审批处理、恢复、通知 Worker 或真实钉钉/ITSM。

### 待负责人裁决后才可实施的事项

1. 审核员是否可在其 ReviewerSpaceScope 内紧急下架，或仅知识库管理员可执行；建议前者采用新专用权限、后者采用管理员专用权限。
2. 下架/归档原因是否使用新增不可变生命周期记录模型，还是复用 `ReviewRecord` 并增补 Article 级关联。现有 `ReviewRecord` 强制关联版本，不能完整表达“无当前发布版本的归档”场景；建议新增最小 `ArticleLifecycleRecord` 模型和迁移，保存前序/后继状态、动作、原因、操作者、关联版本与时间。

### 预期文件白名单

修改：

- `apps/knowledge/models.py`：仅在裁决采用新生命周期记录时定义模型/枚举。
- `apps/knowledge/migrations/0011_task14_article_lifecycle.py`：仅在需要新模型时新增迁移。
- `apps/accounts/roles.py`：新增获裁决的最小权限码与角色映射。
- `apps/audit/models.py`：增加下架/归档审计事件类型。
- `apps/workflow/models.py`：增加生命周期 Outbox/幂等操作枚举。
- `apps/workflow/services.py`：Article 行锁、权限、事务、幂等、状态机、审计和 Outbox。
- `apps/workflow/readers.py`、`apps/workflow/views.py`、`apps/workflow/urls.py`：最小管理端读取与 POST 操作入口。
- `templates/workflow/review_detail.html` 或新增 `templates/workflow/article_lifecycle_detail.html`：仅展示获授权动作、原因表单与安全结果。
- `apps/workflow/tests/test_lifecycle_service.py`（新增）、`test_lifecycle_web.py`（新增）、`test_pg_concurrency.py`：行为、权限、幂等、回滚和 PostgreSQL 竞争。
- `apps/knowledge/tests/test_employee_readers.py`、`test_employee_article_detail.py`、`test_employee_feedback.py`、媒体相关测试：员工读取/反馈/媒体隔离回归。

不修改：现有 Task 13 提交、驳回、批准发布 Service 的业务语义；员工反馈 MVP 模型/接口；私有媒体扫描机制；`.env`、Docker、依赖、正式 PRD 和既有 ADR。

### 验收与测试

- 权限矩阵：普通员工/编辑员/无 Scope 审核员拒绝；获授权执行者允许；作者身份不构成越权。
- 状态矩阵：`active → offline → archived` 合法；重复操作幂等；非法跃迁、不同 idempotency payload、已归档复审/发布均拒绝。
- 原子性：Article 状态、生命周期记录或 ReviewRecord、AuditEvent、Outbox、幂等结果任一失败均整体回滚。
- 员工侧：所有列表、搜索、详情、反馈、服务跳转、图片与附件 URL 在状态变更后立即拒绝；历史和媒体不删除。
- PostgreSQL：下架 vs 批准发布、下架 vs 反馈、归档 vs 复审/重复归档，验证行锁次序、最终状态、审计与 Outbox 唯一性。
- 浏览器：1280×720 与 390×844 完成获权下架、原因提示、员工旧链接/媒体拒绝，以及获权归档；在安全隔离环境使用合成数据。
- 回滚：回滚 14B 代码或迁移不得删除历史记录、已下架/归档文章或私有媒体；恢复业务可见性必须走 14E + Task 13 审核链。
