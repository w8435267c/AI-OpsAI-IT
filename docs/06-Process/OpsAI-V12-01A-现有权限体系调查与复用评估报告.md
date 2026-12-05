# OpsAI V12-01A：现有权限体系调查与复用能力评估报告

> 调查性质：只读摸底、代码证据核对与权限设计准备。本文的第 9 节保留为批准前的历史问题清单；D01～D09 已在 V12-01 正式契约中裁决，不实施角色迁移或权限改造。
>
> 调查日期：2026-12-05

## 1. 结论摘要

当前代码具备可复用的 Django Group/Permission、空间 Scope、受众选择器、发布事务和钉钉免登基础，但产品角色尚未收敛为 V1.2 目标的“双端三角色”。代码中仍存在四个历史系统 Group：`employee`、`editor`、`reviewer`、`knowledge_admin`。因此本轮结论是：

- 可以复用现有权限基础设施和大部分服务端安全边界；
- 不能把现有四角色直接宣称为 V1.2 三角色；
- 不能把 `is_staff`、`is_superuser` 或现有 Group 名称直接等同于 V1.2 产品角色；
- 直接发布能力已有受控 Service；V1.2 角色映射、Scope 边界、旧角色迁移和历史待审核数据策略已由 D01～D09 形成设计裁决，实施仍须由后续任务授权；
- V12-01A 是调查证据；V12-01 已完成设计封板，权威结论以 V12-01 正式契约为准。

## 2. 基线、范围与限制

| 项目 | 实际结果 |
|---|---|
| 项目路径 | `D:\Desktop\OpsAI\AI-OpsAI-IT-fusion-integration-01` |
| 分支 | `fusion/wagtail-poc` |
| 负责人授权基线 | `66c55f8ac02f2883ea13d2bde52103a8e8b826cc` |
| 实际开工 HEAD | `47c192f0832853ed7baec8c1eabbe3d263851ab9` |
| 基线差异 | 实际 HEAD 比授权 HEAD 多一个 `docs(v12-01)` 文档治理提交；未擅自切换、回滚或恢复历史 |
| 工作区 | 仅三个既有 `apps/accounts` 文件有未提交修改；本轮未修改、未暂存、未 stash |
| 暂存区 | 开工和完成核验均为空 |
| 执行限制 | 未运行 Django、pytest、迁移、数据库、Docker、真实 `.env` 或权限同步命令 |

本报告读取了项目规则、接力资料、V1.2 PRD、相关 ADR、账户/知识/工作流/钉钉代码及现有测试证据。测试文件只作为已有证据阅读，未在本轮执行。由于实际 HEAD 与授权 HEAD 不一致，所有“当前代码”结论均以实际 `47c` 工作树为准，并将差异单独列为风险。

## 3. 当前数据模型与权限关系

### 3.1 账户、系统角色和受众组

`apps/accounts/models.py:23-97` 的 `User` 继承 Django `AbstractUser`，同时保存钉钉身份、员工编号、显示名称、`account_status`、`is_active`、`is_staff`、`is_superuser`、Django `groups` 与直接 `user_permissions`。账号状态为 `ACTIVE`、`DISABLED`、`DEPARTED`（`apps/accounts/models.py:17-20`）。

`UserGroup`/`UserGroupMembership`（`apps/accounts/models.py:220-299`）专门用于内容受众，代码注释明确其不是系统操作角色。系统角色使用 Django `Group`/`Permission`；受众组不能替代系统角色。

部门关系使用 `UserDepartment`（`apps/accounts/models.py:157-217`），有主部门唯一性和有效期字段；受众选择器只使用当前有效部门和启用的受众组。系统 Group/空间 Scope 本身没有统一的生效起止日期模型，只有 Group/Scope 或目标对象的启用状态，这一点必须纳入后续兼容设计。

### 3.2 当前四个系统角色

证据：`apps/accounts/roles.py:13-105`，角色同步测试：`apps/accounts/tests/test_roles.py:119` 附近。

| 当前 Group/代码 | 代码权限数 | 主要能力 | V1.2 解释 |
|---|---:|---|---|
| `employee` | 0 | 账号有效性下的员工端阅读路径 | 可作为普通用户候选，但仍需按 V1.2 三角色重新命名/映射 |
| `editor` | 9 | 空间/分类/文章/版本查看、创建和修改，提交版本 | 历史编辑职责，不应自动成为 V1.2 普通管理员 |
| `reviewer` | 10 | 查看版本、查看/新增审核记录、审核、批准、驳回、发布 | 历史审核职责；V1.2 已取消强制审核前置，按 D06.A 保留历史并由兼容入口处理 |
| `knowledge_admin` | 20 | 知识空间、分类、文章、版本、受众、审核记录管理；查看用户和 Group | 普通管理员/超级管理员映射未决，不应仅按旧名称直接复用 |

角色实现故意不含 delete 权限，也不含 `accounts.change_user`、`auth.change_group`、`knowledge.change_reviewrecord` 等高风险权限（`apps/accounts/roles.py:28-39`）。这是可保留的安全下限。

### 3.3 Django 技术标志与产品角色的区别

- `is_staff` 只代表 Django Admin 技术入口；当前固定开发用户只有 `dev_knowledge_admin` 为 staff，其他开发身份均非 staff。
- `is_superuser` 是 Django 技术特权，不应作为 V1.2 产品角色或发布授权旁路。
- 自定义管理端使用业务 Permission、账号状态、Group 和对象/空间访问检查，不应以模板隐藏、URL 猜测或 `is_staff` 替代服务端授权。
- `apps/accounts/admin.py:31-65` 对知识维护对象提供受控 Admin 能力，但不隐式授予硬删除；`UserAdmin` 和 `GroupAdmin` 的新增/修改/删除仅允许超级用户（`apps/accounts/admin.py:68-125`）。

## 4. 角色权限与入口调查

### 4.1 登录、退出和跳转

| 入口 | 当前实现 | 关键边界 |
|---|---|---|
| 普通本地登录 | `apps/accounts/views.py:100` 的 `employee_login` | 使用 Django `auth.login`；`_safe_next`（`views.py:47-58`）限制同主机、协议和安全跳转 |
| 开发登录 | `apps/accounts/views.py:133` 的 `dev_login` | 仅 DEBUG 且显式开启开发开关；固定开发身份由 `create_dev_users` 管理；不代表生产登录 |
| 钉钉免登 | `apps/dingtalk/services.py`、`apps/dingtalk/authentication.py:13-32` | 一次性 state、TTL、已使用标记、同站跳转；按 corp/user 精确映射已存在且 ACTIVE 的账户，不自动建号、不自动改角色 |
| Django Admin | `config/urls.py` 的 `/admin/` | 由 `is_staff` 和模型 Admin 权限控制；不等同业务管理端 |
| 自定义管理端 | `config/urls.py` 的 `/manage/knowledge/` | 使用管理页、Reader、Service 的正式权限合同；不能因可访问 URL 就推断有权 |

当前三个未提交文件存在一项未验收的登录跳转实验：`views.py` 增加知识管理员默认跳转 `/manage/knowledge/`，两个测试文件增加对应断言。其来源无法从 Git 证据确认，记为 `UNKNOWN`；本轮未将其视为 V1.2 已批准设计。

### 4.2 管理端知识操作

管理端路由和视图位于 `apps/knowledge/manage_urls.py`、`apps/knowledge/manage_views.py`。`manage_views.py` 的创建、导入、自动保存、手动保存、预览、发布、历史、恢复、媒体上传/读取等入口，均调用正式 Reader/Service，而不是只依赖前端显示。

`apps/knowledge/manage_readers.py:62-155` 通过 `_resolve_writer_actor` 检查有效账户、写入权限和管理范围；非管理员主要受文章作者或空间负责人边界限制，管理员可见范围更大。`apps/knowledge/services.py:64-85` 定义创建、文章/版本写入和保存所需权限集合。当前编号生成服务尚未纳入 Admin 新增旁路，`apps/knowledge/admin.py:116-119` 明确关闭文章 Admin 新增。

### 4.3 提交、审核、发布和版本

- 提交审核：`apps/workflow/services.py:347` 的 `_resolve_submit_actor` 和相关 Service 检查有效账户、历史角色及版本写入权限。
- 审核/批准/驳回：`apps/workflow/services.py:766` 的 `_resolve_reviewer_actor` 与 `:813` 的 Scope 校验要求审核角色和有效 `ReviewerSpaceScope`，并保留不能审核自己提交内容的边界。
- 直接发布：`apps/workflow/services.py:1754` 的 `self_publish_article_version` 明确为知识管理员发布当前草稿且不生成 `ReviewRecord`；该 Service 仍执行事务、CAS、版本切换、媒体状态、审计、Outbox、幂等和历史版本保护。
- 自发布授权：`apps/knowledge/self_publish_authorization.py` 要求有效知识管理员 Group、直接 `knowledge.self_publish_articleversion` 权限和有效 `KnowledgeManagerSpaceScope`；不接受 superuser 隐式旁路，也不接受仅有 Group 继承权限。
- 历史审核：`ReviewRecord`、`IN_REVIEW`、审核 Service/路由和历史记录必须保留；V1.2 迁移策略尚未批准。

## 5. 普通用户端与内容受众

`apps/knowledge/selectors.py:265` 的 `visible_articles` 和 `apps/knowledge/readers.py:54-68` 的员工读取路径把“系统角色”和“内容受众”分离：账号必须有效，文章必须有 `current_published_version`，然后按空间策略、部门、用户组、用户和拒绝优先规则计算可见集合。

现有测试证据覆盖 staff、superuser、编辑员、审核员、知识管理员、作者、空间负责人不能绕过受众规则（`apps/knowledge/tests/test_employee_readers.py:221` 附近）。因此：

- 管理员拥有管理能力不代表自动可读全部受众内容；
- 普通用户端不能通过管理端 URL、草稿、历史版本或媒体直链扩大可见范围；
- `UserGroup` 是内容受众组，不能按 Group 名称把用户提升为系统管理员；
- V1.2 三角色映射不能削弱现有“拒绝优先”受众边界。

## 6. 直接发布能力复用评估

### 6.1 可直接复用

1. `self_publish_article_version` 的事务边界、CAS、幂等、版本 supersede、媒体 clean 校验、审计和 Outbox。
2. `require_self_publish_authorization` 的有效账户、显式直接权限和空间 Scope 三重门槛。
3. `ReviewRecord` 与历史版本保留机制，用于兼容旧数据和追溯，不作为新版直接发布前置。
4. 员工端只读取 `current_published_version` 的正式读取路径。

### 6.2 必须适配后才能复用

1. 将 V1.2 的“授权管理员”映射到当前 `knowledge_admin` 或新的业务角色，不能仅改 Group 名称。
2. 明确普通管理员的空间范围、是否允许本人编辑后直接发布，以及是否需要直接 Permission。
3. 处理旧 editor/reviewer 账户、旧 `IN_REVIEW` 版本、拒绝版本和已有审核记录。
4. 为 V1.2 的可选质量检查定义独立流程，不把它重新变成发布硬门槛。

## 7. 复用矩阵

| 能力 | 现有实现 | 复用结论 | V1.2 后续任务 |
|---|---|---|---|
| 账号有效性 | `User.account_status`、`is_active`、钉钉映射 | KEEP | V12-01/V12-03 |
| Django Group/Permission | `apps/accounts/roles.py`、同步命令 | REUSE WITH ADAPT | V12-01/V12-02 |
| 空间管理范围 | `KnowledgeManagerSpaceScope` | REUSE WITH ADAPT | V12-02/V12-03 |
| 审核范围 | `ReviewerSpaceScope` | 历史兼容，非直接发布前置 | V12-05/V12-10 |
| 受众权限 | deny-first selectors、UserGroup | KEEP，不得削弱 | V12-07/V12-12 |
| 管理端 CRUD | manage Readers/Services | REUSE WITH ADAPT | V12-03 |
| 草稿、自动保存、预览 | knowledge manage views/services | REUSE | V12-03 |
| 审核与版本历史 | workflow、ReviewRecord、ArticleVersion | KEEP + 兼容适配 | V12-05/V12-10 |
| 授权管理员直接发布 | self-publish Service | REUSE WITH ADAPT | V12-04/V12-08/V12-11 |
| 钉钉免登 | state + identity mapping | REUSE WITH ADAPT | V12-01/V12-03 |
| Django Admin | 受控只读/维护边界 | 不作为产品授权主路径 | V12-03/V12-11 |
| 删除/高风险权限 | 角色白名单排除 | KEEP | V12-10/V12-11 |

## 8. 三个既有未提交文件专项分析

本轮仅执行 `git diff HEAD`、内容阅读和 SHA-256 核对，未修改、暂存、提交、还原或 stash。

| 文件 | 实际修改 | 与 V12-01A 关系 | 来源/风险判断 | 建议 |
|---|---|---|---|---|
| `apps/accounts/views.py` | 增加按知识管理员 Group 将无 `next` 登录跳转到管理端；保留安全 `next` | 与登录入口和角色映射重叠 | 来源 `UNKNOWN`；可能固化旧 Group 语义，且不是三角色批准结果 | 保留现状，作为 V12-03 登录适配调查输入；不得并入本轮 |
| `apps/accounts/tests/test_dev_login.py` | 增加知识管理员跳转测试；调整 unsafe-next 预期 | 与开发登录行为和历史测试重叠 | 来源 `UNKNOWN`；测试断言依赖未批准跳转规则 | 保留现状，后续与实现一起独立验收 |
| `apps/accounts/tests/test_employee_login.py` | 增加知识管理员登录测试，调用角色同步并断言管理入口 | 与普通登录、角色同步和管理入口重叠 | 来源 `UNKNOWN`；没有证明属于某个已授权任务 | 保留现状，后续 V12-03 或独立登录任务处理 |

三个文件的当前 SHA-256（调查前后相同）分别为：

- `apps/accounts/views.py`：`006B6C0F6F400555DB44A9EB4A82C4790F0A0AC286E6DCFF9EFA407675717A5A`
- `apps/accounts/tests/test_dev_login.py`：`00E2AF9EC75F363A6CD85523D0617CB00D14BB7E78850C035F1D0997BD2BB2B7`
- `apps/accounts/tests/test_employee_login.py`：`82633767ABEAE78202C7D851D5A0D9DDB0233E928DA93BF07180AF99B2AA35A7`

## 9. 批准前的历史选择题（已由 D01～D09 裁决）

本节完整保留调查时的问题，不能再被理解为当前待负责人裁决事项。对应裁决、B01～B16 追溯和唯一有效设计结论见 `V12-01-双端三角色权限矩阵与实施契约.md` 的第 4 节。

以下问题不在本轮代为决定：

1. V1.2“普通管理员”是否复用 `knowledge_admin` 的现有权限集合，还是新建最小权限集合？
2. “超级管理员”是否保留为产品角色，还是仅作为受控运维职责，不直接等同 `is_superuser`？
3. 普通管理员是否必须通过显式空间 Scope 才能管理和发布？
4. 授权管理员本人编辑的知识是否允许直接发布？
5. 直接发布是否要求直接 Permission，且禁止仅靠 Group 继承？
6. 是否保留独立 reviewer 作为历史兼容角色？
7. 旧 editor/reviewer 账户采用人工映射、只读过渡还是暂不迁移？
8. 旧 `IN_REVIEW` 和 rejected 版本进入兼容队列还是继续原状态？
9. 可选质量检查是否完全独立于发布门槛？
10. 历史审核记录是否永久只读保留？建议保留。
11. 管理员默认登录是否进入管理端，还是按上次安全入口决定？
12. 普通用户是否始终禁止管理端 URL，并采用不泄露资源存在性的 403/404 策略？建议保持。
13. 钉钉角色变更是否只由同步/治理流程完成，免登过程不自动授予权限？建议保持。
14. Scope 是否需要未来增加生效/失效时间，而不只使用 `is_active`？
15. 是否接受当前实际 HEAD `47c` 作为本轮调查基线，还是先恢复到授权 HEAD `66c` 后再验收？本轮不执行恢复。

## 10. 后续任务建议与前置关系

| 任务 | 建议范围 | 本报告前置结论 |
|---|---|---|
| V12-01 | 负责人批准三角色矩阵、兼容策略和权限边界 | 本报告仅提供证据，不替代批准 |
| V12-02 | 账户/角色/旧角色迁移和有效性策略 | 依赖 V12-01 选择题结果 |
| V12-03 | 双端入口、管理端登录和管理权限适配 | 依赖 V12-01；需单独审查三个 dirty 文件 |
| V12-04 | 直接发布适配 | 依赖 V12-01/02/03；必须复用既有 Service 安全门槛 |
| V12-05 | 历史审核兼容与可选质量检查 | 依赖负责人决定旧数据策略 |
| V12-07 | 普通用户端、受众和正式读取 | 不得削弱现有 deny-first |
| V12-08 | 审计、通知和统计适配 | 直接发布上线前置，不应被推迟到上线后 |
| V12-10 | 数据兼容、迁移预演与回滚 | 依赖角色和旧状态策略 |
| V12-11 | 安全审计与权限反向测试 | 覆盖 staff/superuser/受众/Scope 越权 |
| V12-12 | 最终验收 | 依赖 V12-07、V12-08、V12-09、V12-10、V12-11；本轮不得启动 |

所有后续代码任务均需负责人单独授权；本报告不授权 V12-01B、V12-01C、V12-02 或任何业务实现。

## 11. 证据索引

- 角色定义与权限白名单：`apps/accounts/roles.py:13-105`
- 角色同步：`apps/accounts/management/commands/sync_system_roles.py`
- 开发账号约束：`apps/accounts/management/commands/create_dev_users.py`
- 账户、部门、受众组模型：`apps/accounts/models.py:17-299`
- 登录安全跳转：`apps/accounts/views.py:47-165`
- 钉钉身份映射：`apps/dingtalk/authentication.py:13-32`、`apps/dingtalk/services.py`
- 自发布授权：`apps/knowledge/self_publish_authorization.py`
- 自发布事务：`apps/workflow/services.py:1754`
- 提交与审核角色解析：`apps/workflow/services.py:347`、`:766`、`:813`
- 管理端范围读取：`apps/knowledge/manage_readers.py:62-155`
- 正式管理入口：`apps/knowledge/manage_views.py`、`apps/knowledge/manage_urls.py`
- 员工受众读取：`apps/knowledge/selectors.py:265`、`apps/knowledge/readers.py:54-68`
- Admin 安全边界：`apps/accounts/admin.py:31-125`、`apps/knowledge/admin.py:116-218`
- 角色测试证据：`apps/accounts/tests/test_roles.py:119` 附近
- 受众越权测试证据：`apps/knowledge/tests/test_employee_readers.py:221` 附近
- 当前 HEAD 新增但未获批准的设计草案：`docs/06-Process/V12-01-双端三角色权限矩阵与实施契约.md`

## 12. 调查记录与后续封口

- 本轮只新增本报告，未修改业务代码、测试、模型、迁移、数据库、Docker、`.env` 或权限配置。
- 三个既有未提交文件前后 SHA-256 一致，未进入暂存区。
- 未运行测试、Django 命令、迁移、同步角色命令或真实环境操作，不能据此宣称运行态权限验证通过。
- 授权 HEAD `66c` 与实际 HEAD `47c` 不一致；该差异已明确记录，不能宣称授权基线已原样核验。
- V12-01A 调查报告已形成；负责人随后批准 D01～D09 并完成 V12-01 设计封板。该结论不表示代码、账号、数据库或权限数据已经适配。
