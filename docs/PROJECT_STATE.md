# OpsAI 项目当前状态

## 2026-12-07：V12-03C 双端联合技术验收通过，等待负责人操作验收

- V12-03B 实现提交 `eede86f4a6952315dcc96dc1410719fe5820cd25` 已逐项按原始 B01--B18 含义复核；三个原候选账户文件实际已在该提交内，本轮已更正 V12-03B 报告的错误暂存描述，不改写 Git 历史。
- 本轮在专用合成 PostgreSQL 环境实际执行产品入口、Scope 与授权专项 `21 passed`，并执行 Django check 与 `makemigrations --check --dry-run`；最终业务源码与 `source-r4` 在忽略行尾差异后匹配。SQLite `1009 passed, 36 skipped, 740 subtests passed` 和 PostgreSQL `1045 passed, 740 subtests passed` 为可继承的历史全应用回归证据，不是本轮重跑结果。
- 真实 Edge 再次读取 1280×720 与 390×844 管理端布局；手机为 `innerWidth=390`、`innerHeight=844`、`clientWidth=375`、`scrollWidth=375`，无影响核心操作的横向溢出。负责人验收入口与安全合成账号操作见 `docs/06-Process/V12-03-管理端与统一登录验收手册.md`。
- `V12-03` 当前为 `VERIFY / OWNER ACCEPTANCE PENDING`；V12-03A 为 DONE，V12-03B 为 `DONE / IMPLEMENTATION VERIFIED`，V12-03C 为 `TECHNICAL ACCEPTANCE PASS / OWNER ACCEPTANCE PENDING`。这不表示 V12-04～V12-12 开工、真实生产上线或远端同步。

## 2026-12-07：V12-03B 统一登录与管理端整合完成

- `V12-03B` 已在负责人一次性专项授权下完成，不改变通用 Skill 政策。统一登录会按真实产品角色与当前授权跳转；普通用户不取得管理入口，正常管理员进入知识管理端，技术超级用户或旧 Group/作者/空间负责人不构成 V1.2 产品端旁路。
- 管理端读写合同为“有效产品角色 + 显式 Permission + 活动空间 Scope”；所有三项均在运行时重新校验。已修复并覆盖非空间负责人但具有效 Scope 的产品管理员创建知识场景，且产品管理员不能指定其他负责人。
- 最终隔离源码快照在专用合成环境通过：SQLite `1009 passed, 36 skipped, 740 subtests passed`；PostgreSQL `1045 passed, 740 subtests passed`；Django check、迁移漂移检查、任务范围 Ruff lint/format、`git diff --check` 均通过。真实 Edge 已完成 1280×720 与 390×844 入口/管理主链路；手机最终实测 `innerWidth=390`、`innerHeight=844`、`clientWidth=375`、`scrollWidth=375`。
- 专用 ClamAV、私有媒体和 loopback Web 服务均为合成验收资源；未读取真实 `.env`、未操作真实数据库、未 Push。验收详情见 `docs/06-Process/V12-03B-统一登录与管理端整合验收报告.md`。
- `V12-03` 主任务保持 `IN_PROGRESS`。V12-03B 已完成独立本地提交，下一项只建议负责人基于新的精确 HEAD 单独授权 V12-03C；不得自动启动。

## 2026-12-05：V12-02 旧角色兼容与迁移设计

- V12-02 已完成旧 Group、直接 Permission、技术标志、两类空间 Scope、受众读取与直接发布门槛的只读复核，设计成果位于 `docs/06-Process/V12-02-旧角色兼容与迁移回滚方案.md`。
- 结论采用“显式产品角色授予 + 活动空间 Scope + 直接高风险 Permission”的最小兼容路线；旧四角色、审核历史与 deny-first 内容受众均保留，不能按名称自动提权。
- V12-02 状态为 `DONE / MIGRATION DESIGN PASS`，仅表示设计完成；仓库外纯 Python 合成规则验证通过，不代表真实账号盘点、Django 测试、迁移、数据库或生产验证。V12-03 仍须基于本次收口后的精确 HEAD 单独授权。

## 2026-12-05：V12-01 双端三角色权限矩阵设计

- V12-01 已按负责人授权完成资料和代码只读调查，设计契约位于 `docs/06-Process/V12-01-双端三角色权限矩阵与实施契约.md`；未修改业务代码、测试、迁移、数据库、Docker、`.env` 或真实账号。
- V12-01A 调查、V12-01B 16 项历史记录与 D01～D09 正式裁决、V12-01C 契约已通过负责人最终设计验收，V12-01 状态为 `DONE / DESIGN APPROVED`；仅完成权限设计，未实施业务代码。V12-02 仍需基于本次收口后的精确 HEAD 单独授权。
- 当前实现可复用 S03/S04 直接发布事务、安全 Scope、CAS、媒体、幂等、审计、Outbox 与版本保护；它们仍是旧角色实现/历史证据，不等同 V1.2 已适配。
- V12-03～V12-12 仍为 BACKLOG；Task 14 仍为 PAUSED，8J 仍为 BLOCKED，ADR-0007 未因本设计草案改为 Accepted。

## 2026-12-05：OPS-CR-001-CLOSEOUT-R2 V1.2 治理收口

- PRD V1.2 已建立并指定为当前唯一有效产品需求基线；V1.1B、V1.1A 及更早版本保留为历史资料。
- 目标产品结构为管理端/普通用户端，目标业务角色为超级管理员、普通管理员、普通用户；D01～D09 已确定产品边界，具体 Permission、迁移、数据预览和受控 Service 实现仍由后续任务承担。
- V1.2 取消强制审核作为发布前置，授权管理员直接发布属于新目标；当前代码仍可能保留 V1.1B 的自主发布、旧审核角色和兼容接口，尚未完成 V1.2 适配。
- 本轮只修改资料和任务元数据，未修改业务代码、测试、迁移、部署、`.env`、数据库或第三方源码。
- OPS-CR-001 收口时，仓库外独立 Python 3.13.13 + PyYAML 6.0.3 已实际安全解析 `tasks/TASKS.yaml`：63 个任务、重复映射键/重复 ID/缺失依赖/自依赖/循环均未发现；当时 V12-01～V12-12 均为 BACKLOG，Task 14 保持 PAUSED；V12-01C 最终验收后仅 V12-01 转为 DONE，其他任务状态不变。
- V1.1B 历史负责人验收记录保留为 8 项通过、5 项失败、6 项待验；未提供逐项复现细节，S05-P1-01 不再按旧角色语义实施，仍有效的验收要求由 V12 后续任务承接。

本文档回答“项目现在做到哪里、哪些能力已经正式接入、哪些仍是隔离实验、当前有哪些阻塞和验证证据”。长期项目定位、产品范围和技术路线见 `docs/PROJECT.md`；强制开发规则见根目录 `AGENTS.md`。

## 1. 状态快照

| 项目 | 当前状态 |
| --- | --- |
| 快照日期 | 2026-12-05 |
| 当前工作区 | `D:\Desktop\OpsAI\AI-OpsAI-IT-fusion-integration-01` |
| 当前分支 | `fusion/wagtail-poc` |
| 本轮开工基线 HEAD | `47c192f0832853ed7baec8c1eabbe3d263851ab9`（V12-01C；父提交 `66c55f8ac02f2883ea13d2bde52103a8e8b826cc`） |
| 最近远端证据 | 历史记录为 GitHub 与 Gitee 的 `fusion/wagtail-poc` 均曾指向 `894483ab1fd60ce72e8225d08a58a54586d9a80e`；本轮未查询或 Push 远端 |
| 当前阶段 | `OPS-CR-001` V1.2 资料同步 `DONE / DOCUMENTATION CLOSED`；V12-01 权限设计 `DONE`，V1.2 代码适配仍未授权 |
| 正式技术主体 | Python 3.13 + Django 5.2 LTS 模块化单体 |
| Wagtail 状态 | 融合方向已确认，F02～F08 已形成隔离 PoC 证据，尚未进入正式根依赖、正式 settings 或正式路由 |
| 电脑 B 环境 | Python、正式项目依赖、WSL 2、Docker Desktop、Docker Engine 和 Docker Compose 已恢复；根目录 `.env` 存在、被 Git 忽略且未跟踪，内容与适用性未验证 |
| 最近完成开发 | `KB-MULTI-FORMAT-IMPORT-01`，`DONE`；实现提交 `4589dbd` 已在正式分支历史中 |
| 当前开发任务 | 无已授权业务实施任务；V12-02 为建议下一项，须基于 `47c192f` 单独授权；V12-02～V12-12 未授权 |
| Task 10 功能 | PASS |
| Task 10 安全 | PASS |
| Task 10 视觉 | PASS |
| Task 11 Owner Visual Acceptance | PASS |
| Task 11 PostgreSQL 隔离专项 | PASS；PostgreSQL 17.11，临时资源已全部清理 |
| Task 12D PostgreSQL 并发补证 | PASS；PostgreSQL 17.11、临时端口 15432、tmpfs、六类竞争与 Lock wait 均通过，资源已清理；不等同 8J |
| Task 12E 真实浏览器验收 | `PASS_WITH_VISUAL_FINDINGS`；P0/P1/P2 均为 0，P3 为 2 |
| 当前业务主线 | 本地演示数据、Service 闭环和审核 Web 已实现；Task 12 与 Task 13 已按 Django V1 范围完成正式证据收口为 DONE |
| Task 13 代码现状 | 六个既有提交及 13-08 修复保留；四项原始验收标准均有可追溯证据，Task 13 已为 DONE；历史 13-07 FAILED/BLOCKED 不被改写 |
| 当前交接状态 | V12-01C 已完成权限设计封板并准备本地文档提交；提交后等待负责人基于新 HEAD 单独授权 V12-02 |

### 2026-12-01：V1.1B S05 双端联合技术验收

- S05 开工实际基线为 `b1b392a2019abea4fcdcf9c01e89712b23c2fb12`，工作区干净；S01～S04 均是该基线祖先，本轮未读取 `.env`、未连接持久 PostgreSQL，也未操作其他 Worktree 或既有 S02/S03 环境。
- 实物补验：在 S04 专用 SQLite、私有媒体和真实 ClamAV 中生成新的合成 DOCX；缺少 Word 关系清单的首个样本被安全拒绝且未创建草稿，结构完整的第二个样本扫描为 `clean` 后导入为 `KB-000002` 草稿，保留表格文本。该草稿经既有 S03 Service 自主发布后，`dev_employee` 可读取正式版本；临时样本保留在隔离目录且未进入 Git。
- 复现并修复一个 P1 HTTP 幂等缺陷：首次自主发布成功但响应丢失时，旧实现会在 View 层将原草稿与新后继草稿不一致直接判为冲突，无法返回 S03 已持久化的幂等结果。现仅在 HTTP 层确认版本属于 URL 对应 Article，再委托 S03 Service 判断授权、请求指纹、CAS 与重放；提示版本来自 Service 返回的确切发布/后继版本，不重新读取可被并发改变的当前指针。
- 新增 HTTP 重放、撤权重放和跨文章伪造测试。隔离 SQLite 专项 `10 passed, 3 skipped`；专用 PostgreSQL 同一专项 `13 passed, 3 subtests passed`；隔离全 `apps` 回归在临时合成 settings 导入变量下为 `982 passed, 26 skipped, 740 subtests passed`。26 个 skipped 全为 SQLite 下明确标注 PostgreSQL 专属锁/并发测试，未计为通过。
- S04 专用源码快照仅同步本轮两份修复文件，SHA-256 与正式工作区相同；快照无 `.env`。专用 PostgreSQL `127.0.0.1:15442` 和 ClamAV `127.0.0.1:3316` 均仍是独立合成资源。浏览器复核：知识管理员用户端可进入管理端；普通员工不显示管理入口，直访管理列表返回统一拒绝页面；S04 既有 1280×720 与 390×844 创建、媒体扫描、发布与员工读取证据可继承。
- 已保留本机负责人验收环境和手册 `docs/06-Process/OpsAI-V1.1B-双端化负责人验收手册.md`。专项状态转为 `VERIFY / OWNER ACCEPTANCE PENDING`；Task 14 继续暂停、8J 继续 BLOCKED、WAGTAIL-FORMAL-INTEGRATION-01 继续 BACKLOG，不启动 S06 或 Push。

### 2026-12-01：V1.1B S04 管理端入口整合验收收口

- S04 以 `8bf44439fecaefc3f90b617fd48108f8b6885cea` 为唯一开工基线；本轮只修改管理端路由/视图、编辑器接线、用户端导航、确认模板及专项测试，未修改模型、迁移、S03 Service、独立审核 Service 或 Reader 可见性契约。
- 管理员确认页只接受当前草稿的 `draft_id`、CAS `expected_lock_version` 与幂等键，并重新执行 S02 直接权限与活动空间范围校验；POST 仅调用 `self_publish_article_version()`。编辑器有未保存修改时先走既有自动保存，再进入确认页；状态、媒体、权限或草稿变化会由 HTTP 边界或 S03 Service 拒绝。
- 独立审核入口、审核队列、提交/批准/驳回与 `ReviewRecord` 保留不变。合成浏览器发布后，正式 v1 有一条 `SelfPublishRecord`、一条 Outbox、零条伪造 `ReviewRecord`，并创建 v2 工作草稿；上传并扫描通过的合成 PNG 已映射到正式版本。
- 隔离快照为 `D:\Desktop\OpsAI\isolated-test-environments\two-portal-s04-01\source`，由 `git archive` 的 S03 收口 HEAD 加本轮七个显式文件构成；这些文件 SHA-256 与正式工作区一致，快照无 `.env`。独立 SQLite/私有媒体、专用 ClamAV `opsai-two-portal-s04-01-clamav`（127.0.0.1:3316）和专用 PostgreSQL `opsai-two-portal-s04-01-postgres`（127.0.0.1:15442）均只含合成数据，未操作 S02/S03 资源、真实账号、真实媒体或持久库。
- 实际验证：隔离 SQLite 全 `pytest apps -q` 为 `980 passed, 26 skipped, 740 subtests passed`；S04/管理/审核/媒体定向回归为 `140 passed, 3 skipped, 258 subtests passed`；独立 PostgreSQL 空库迁移、check、迁移一致性及 S03 并发/审核/页面专项为 `23 passed, 3 subtests passed`。Ruff 静态/格式及 `node --check static/js/knowledge_editor.js` 通过。
- 真实浏览器：桌面和 `390×844` 均完成合成管理员登录→用户端进入管理端→新建草稿→上传并经专用 ClamAV 扫描→自动保存→确认自主发布→v2 后继编辑；手机 `scrollWidth=clientWidth=375`，无横向溢出。合成普通员工只见已发布知识，首页不出现管理入口，直访 `/manage/knowledge/` 为 403。
- 当前结论：S04 验收通过，本轮变更仅形成独立本地提交；主专项仍为 `IN_PROGRESS`。S05 必须获得负责人基于 S04 完整 Commit 的单独授权；Task 14 继续暂停，8J 继续 BLOCKED，Gitee TLS 继续 UNKNOWN，未 Push。

### 2026-12-01：V1.1B S03 自主发布 Service 验收收口

- 起始 HEAD 为 `8f10eb5676df8cc0214362de4261de6c46718527`；S03 在该基线未提交补丁上实现，不改写 S02 Commit `ea09b48562be90286a1495ab0a9c5ae31bdffa72`。
- 已在独立 SQLite 与 PostgreSQL 合成资源完成 Service、权限、CAS、幂等、审计/Outbox、媒体扫描、空库迁移、升级库迁移及 PostgreSQL 并发验证；历史完整 SQLite 套件 `975 passed, 23 skipped, 737 subtests passed` 为此前相同代码快照的有效证据，本轮对变动范围补跑 `33 passed, 3 skipped` 与 PostgreSQL 自主发布专项 `7 passed`。
- S02 历史业务数据演练使用新的合成库 `opsai_s02_upgrade_data_01` 和升级目标 `opsai_s03_upgrade_data_01`，媒体文件复制至隔离私有媒体目录；未读取真实 `.env`、未访问真实持久数据库或真实员工/媒体。
- 升级后保留历史 Article/KB 编号、版本、ReviewRecord、媒体 SHA-256 与扫描状态、受众、角色、Audit、Outbox；迁移不伪造 `SelfPublishRecord`。新自主发布仅为后续业务事实，准确关联 `SelfPublishRecord`，不创建伪造 `ReviewRecord`。
- `selectors.py` 不在 S03 最终差异中且与 HEAD 一致：当前 Reader 契约未把证据表作为历史可读前置，合法独立审核历史仍由 `ReviewRecord` 保存；自主发布事实由 Service 与 `SelfPublishRecord` 保存。该结论不降低账号、文章状态、正式指针或拒绝优先受众过滤。
- PostgreSQL 并发覆盖：原审核链继续由 `test_pg_concurrency.py` 覆盖提交/自动保存、重复请求、审核批准/驳回、锁等待、回滚与约束；S03 新增两管理员竞争、同键并发重放及自主发布/自动保存竞争。自主发布与审核批准不能同时对同一版本成立：前者仅接受 `DRAFT`，后者仅接受 `IN_REVIEW`，冲突由状态检查拒绝。
- 当前结论：S03 `DONE / LOCAL COMMIT 27a48a2993fa4ac9d73e92728497b0d59f0e1ecb`；双端化主专项仍为 `IN_PROGRESS`，S04 管理端入口整合须单独授权。8J 继续 `BLOCKED`，Task 12/13 保持 `DONE`，Task 14 保持暂停，WAGTAIL-FORMAL-INTEGRATION-01 保持 `BACKLOG`。

### 2026-11-30：V1.1B S02 权限与升级验收收口

- `OPSAI-TWO-PORTAL-SIMPLIFICATION-01` 继续为 `IN_PROGRESS / codex`；S01 已完成，S02 已完成本地实现与隔离验收，代码 Commit 为 `ea09b48562be90286a1495ab0a9c5ae31bdffa72`。
- 新增 `KnowledgeManagerSpaceScope` 与 `knowledge.self_publish_articleversion` 不改变原系统角色默认 Permission。旧版合成 PostgreSQL 数据库从真实 `c870d6a`/0010 经 `ea09b48` 实际迁移至 0011，存量用户、Group、直接权限、ReviewerScope、发布文章/指针/版本、ReviewRecord、Audit 和 Outbox 均保持。
- 迁移后实测：旧管理员拒绝；显式直接 Permission + 活跃空间范围允许；组合唯一约束拒绝重复；停用范围即时拒绝。真实账号、真实 `.env`、持久 PostgreSQL 均未读取或操作。
- S03 仅为待单独授权的设计建议：复用既有发布事务与草稿/CAS/媒体前置，新增明确的自主发布操作事实；不得伪造 ReviewRecord 或改变 `kb_ver_submitted_ck`、独立审核自审限制。Gitee TLS 状态为 `UNKNOWN`，本轮未 Push。

本快照的总体结论是：Task 10、Task 11、`KB-MULTI-FORMAT-IMPORT-01`、Task 12 与 Task 13 均有已提交实现及可追溯验收证据。Task 12 以 ADR-0003 的 Django V1 业务能力为封板范围，负责人于 2026-11-29 最终验收 PASS；P1 修复提交为 `230e57cb14ba3e981d13617c1260e8945b32e390`，OAT-R3 三项补测实际通过。Task 13 的四项原始验收标准已由正式入口、隔离 PostgreSQL、Web E2E、13-08 后继修复和本轮增量回归共同支持，主任务现为 `DONE`；Task 13-07 历史 FAILED/BLOCKED 保留。Wagtail 正式融合仍按 ADR-0005 独立 BACKLOG，不表示已正式接入；Task 14 已获授权进入 Task 14A 规划阶段。正式内容权威保持 `Article + ArticleVersion`，8J 仍为 `BLOCKED / unassigned`。

## 2. 状态证据规则

当前状态按以下证据优先级维护：

1. 当前分支中的实际代码、配置、迁移和文件；
2. 当前环境中实际执行的测试与检查；
3. Git 历史；
4. 后续建立的任务、状态与交接记录；
5. 历史聊天或口头说明。

文件存在只证明仓库中存在对应实现或声明，不自动证明迁移已应用、服务已启动、持久数据已验证或能力已生产可用。SQLite 内存测试、静态检查和隔离 PoC 也不能替代 PostgreSQL、并发、部署或生产验证。

## 3. 已正式接入的工程基础

### 3.1 Django 工程与运行入口

- 正式配置以 Django 为主体，根 `pyproject.toml` 要求 Python `>=3.13,<3.14`、Django `>=5.2,<5.3`。
- 正式 `INSTALLED_APPS` 包含 `core`、`accounts`、`knowledge`、`search`、`workflow`、`dingtalk`、`service_desk`、`audit` 八个项目 App；未注册 Wagtail。
- 正式根路由已包含 Django Admin、`/health/live`、`/health/ready` 和受开发开关保护的本地模拟登录入口；未挂载 Wagtail 路由。
- 默认自动测试使用 `config.settings.test` 和 SQLite 内存数据库；Task 11 搜索和 Task 12D 版本链另有 PostgreSQL 17.11 仓库外临时隔离专项证据，但均不代表真实持久 PostgreSQL 或生产环境已经验收。

### 3.2 账号、角色与本地开发身份

- `accounts.User`、`Department`、`UserDepartment`、`UserGroup`、`UserGroupMembership` 已存在于正式模型。
- 系统操作角色继续使用 Django `Group` / `Permission`；内容受众使用独立的 `UserGroup`，两者不混用。
- 本地模拟登录仅允许在 `DEBUG=True` 且显式开启 `DJANGO_DEV_LOGIN_ENABLED` 时使用；生产设置硬编码关闭。
- Task 9A 已完成 Django Admin 维护入口与服务端权限边界加固；用户、系统角色、文章生命周期字段、文章版本和审核记录继续受保护。对应 Commit 为 `cab3fc74544ae2199eb64be1e2e7c181269994ba`。
- `wagtail-poc` 角色配置档是显式的实验增量入口；相关代码不导入 Wagtail，也不表示 Wagtail 已进入正式配置。

### 3.3 知识核心模型与受众过滤

- `KnowledgeSpace`、`Category`、`Article`、`ArticleVersion`、`ArticleAudience`、`ReviewRecord` 已存在于正式模型。
- 仓库中存在 `accounts.0001`～`0002`、`knowledge.0001`～`0006`、`audit.0001` 与 `workflow.0001` 迁移文件；迁移文件存在不代表它们已在当前电脑 B 的持久数据库中应用。
- `apps/knowledge/selectors.py` 已实现 `visible_articles` 和 `can_read_article`，读取语义遵循账号门槛、文章策略与拒绝优先规则。
- 文章后台已具备受控的联合编辑和受众校验能力；Task 12C 已通过 Service 实现 KB 编号与原子 Article 创建，新增入口不得绕过该正式写入服务。Task 9B-1 当时未创建 Article 样本，并将 Article demo 记为 `N/A - SAFE STOP`。
- Task 9B-1 已新增开发环境专用的幂等最小演示数据命令，使用稳定业务标识创建组织、内容用户组、知识空间和分类样本；一致数据保持不变，冲突数据失败关闭并整体回滚。对应 Commit 为 `9f214d30d6b2934302602bc7a152b27f00274968`。
- 正式员工首页 `/`、分类页 `/categories/<category_id>/`、知识详情页 `/kb/<kb_no>/` 和搜索页 `/search/` 已接入。Task 13 已存在 Service 层提交、驳回、原子批准发布、审核 Reader、AuditEvent、Outbox 与幂等基础；`TASK13-REVIEW-WEB-E2E-01` 已验证审核 HTTP/UI、隔离 PostgreSQL 并发/幂等回归与浏览器链路。Outbox Worker/通知和完整生产入口仍未实现；附件仍未接入。
- 员工列表使用 `employee_visible_articles`，详情使用 `get_employee_article_detail`，正式版本来源为 `current_published_version`；Task 10 V1 正文展示使用 `body_plaintext → body_text`，不直接渲染未知 `body` JSON。
- Task 10 V1 正式前端基线为 Django Templates + 项目自有 `static/css/opsai.css`；Bootstrap / HTMX 为 `NOT REQUIRED FOR TASK 10 V1`，后续如有真实需求再以可信固定版本本地接入。
- Task 11A、11B 已完成并双端同步，Task 11 已正式封板为 `DONE / codex`。V1 在 `employee_visible_articles` 返回的当前员工可见正式集合中搜索 `current_published_version.title`、`summary` 和 `body_plaintext`，并实现确定性排序、每页 20 条分页、空查询、零结果、可见结果数量和 KB 详情跳转；草稿、历史版本、全库匹配总数和无权限内容不进入该链路。
- 当前正式模型没有已确认可用的标签或别名字段，Task 11 V1 不实现标签、别名或同义词搜索，也不为其新增 Model / Migration；详情跳转继续使用 `/kb/<kb_no>/` 及 `get_employee_article_detail` 权限链。
- `apps/search` 当前没有可复用的搜索或点击日志模型；`apps/audit` 已存在 Task 13 的 `AuditEvent` 基础，但不等同于搜索/点击日志或完整审计运维能力。搜索日志不能作为访问授权凭据。
- SQLite 已完成 Task 11 通用功能与安全契约验证；PostgreSQL 17.11 仓库外临时隔离专项进一步确认当前 ORM 查询、中文 substring、特殊字符、权限与状态边界、确定性排序、`NULLS LAST`、count、pagination、查询数量、EXPLAIN/ANALYZE 及 1,000 篇合成数据性能均符合 V1 契约。当前 V1 未使用 PostgreSQL FTS、SearchVector、SearchRank、GIN 或 tsvector；专项结果不替代 8J 的真实持久环境核验。
- Task 12A 已冻结正式写入架构，Task 12B～12D 已按该基线实现并验证：autosave 使用 `expected_lock_version` 乐观 CAS，过期 token 不会 last-write-wins；manual save 将 `DRAFT(n)` 固化为不可变 `SAVED(n)` 并创建新 `DRAFT`；后续版本号在 Article 行锁下按最大值加一；restore 创建带 `restored_from_version` 血缘的新 `DRAFT`，不修改历史来源。Task 12D 不改变 `current_published_version`，员工仍只读取正式 `PUBLISHED` 版本。
- Task 12E 已完成管理端知识列表、新建 Article、Draft 编辑器、Autosave、Manual Save、History、History Detail、Restore 与 Draft Preview，并保持 Employee Published-only 隔离。Task 12E-09A 使用仓库外独立 SQLite 与真实 Chromium 完成主链、权限隔离和双标签 CAS 验收，结论为 `PASS_WITH_VISUAL_FINDINGS`；详细证据见 `docs/06-Process/Task12E-管理端知识编辑链验收.md`。
- Task 13 的六个既有提交依次实现 Reviewer 空间授权与约束、Audit/Outbox/幂等底座、提交审核、驳回、原子批准发布和审核 Reader；这些是当前代码事实，不代表历史授权或正式验收已补齐。

### 3.4 容器化开发声明

- `deploy/compose.yaml` 定义 `db` 和 `web` 两个服务。
- PostgreSQL 镜像固定为 `postgres:17.11-alpine3.24`。
- Compose 使用命名卷 `postgres_data`，并要求由未跟踪的真实 `.env` 提供数据库变量。
- 该配置已经过无插值、无 env 解析、无路径解析的结构校验；这只证明 Compose 配置结构可解析，不证明真实变量、镜像、容器、数据卷或数据库可用。

### 3.5 LOCAL-DEMO-DATA-01 独立演示能力

- 实现 Commit `d184033ee06630c1b1e23081c8060eb12848f4dd` 只新增 `deploy/compose.local-demo.yaml`、演示配置样例、演示初始化命令、对应测试和操作 SOP 五个文件。
- `opsai-local-demo` 使用独立 Project、8001 端口、PostgreSQL 数据卷、媒体卷、网络和仓库外配置；实施证据显示原 `opsai-it` 容器、原数据卷、原数据库、原账号与迁移前备份未被修改。
- 演示初始化通过正式 Service 完成文章创建、手动保存、提交审核和独立审核员批准发布；重复执行保持幂等，外部通知发送次数为 0。
- 自动证据为专项 `10 passed`，正式 `apps/tests` 回归 `837 passed`、`23 skipped`、`712 subtests`；Ruff、格式、Python 编译、Compose 解析、Django check 与差异检查通过。
- 实际运行证据包括 live/ready 200、员工首页、搜索、正式详情、未登录和无权隔离的浏览器验收，以及演示数据库备份恢复成功。
- 这是一套本地隔离演示能力，不是生产上线。审核 Web 页面现已实现，但本轮无法启动 Docker Engine，独立演示环境浏览器验收仍为 `NOT TESTED`。

## 4. Wagtail 融合状态与边界

### 4.1 已有隔离 PoC 证据

`experiments/wagtail_f02`～`experiments/wagtail_f08` 已形成分阶段隔离验证，覆盖的主要方向包括：

- Python、Django 与 Wagtail 版本兼容及隔离运行环境；
- 复用现有 `accounts.User` 的认证与 Wagtail 后台准入；
- 候选一对一 `KnowledgeContent` Snippet、Revision 与草稿/正式版本隔离；
- 受控后台编辑、提交、驳回、重提、批准、发布与禁止自审；
- 正式修订快照读取、员工内容受众过滤和实验 HTTP 详情；
- 旧内容迁移演练、正文编码转换、可读文本输出和空正文审核拦截。

这些实验使用合成配置、隔离 runner、SQLite 内存数据库和合成数据。它们提供继续融合的技术证据，但不代表正式 URL、正式模型切换、生产迁移、PostgreSQL、并发、部署或生产安全已经验证。

### 4.2 尚未正式接入

- Wagtail 当前没有进入正式根 `pyproject.toml` 依赖。
- 正式 `config/settings` 没有注册 Wagtail，正式 `config/urls.py` 没有挂载 Wagtail。
- 实验 `KnowledgeContent`、审核发布服务、迁移演练和员工详情仍位于 `experiments/wagtail_*`。
- 旧 `ArticleVersion`、`ReviewRecord` 及业务指针仍须保留；正式切换前不得删除、伪造替代或维护两套独立可编辑的发布状态。
- Wagtail 是否以及何时进入正式根依赖，必须由后续正式融合任务决定；不得为消除测试收集错误而提前加入。

## 5. 电脑 B 开发环境证据

以下环境事实来自 2026-09-24 在电脑 B 上的实际恢复，Task 10 最终验证与负责人验收证据更新于 2026-10-04；它们属于当前机器证据，不自动代表其他电脑或生产环境。

| 检查项 | 当前证据 | 状态 |
| --- | --- | --- |
| Python | Python 3.13.13 x64，安装于 `D:\Software\Python313` | READY |
| 项目虚拟环境 | 仓库根目录 `.venv` 已建立，解释器为 Python 3.13.13 | READY |
| 正式项目依赖 | 已在 `.venv` 中执行 `pip install -e ".[dev]"` | READY |
| 依赖一致性 | `pip check` 输出 `No broken requirements found.` | PASS |
| 正式工程自动测试 | DATA-01 实现提交记录：`apps/tests` 为 `837 passed`、`23 skipped`、`712 subtests`；本轮文档治理未重跑业务测试 | HISTORICAL PASS |
| Django system check | `System check identified no issues (0 silenced).` | PASS |
| 迁移一致性检查 | `No changes detected` | PASS |
| Ruff 静态检查 | `All checks passed!` | PASS |
| Ruff 格式检查 | Task 10 范围 `36 files already formatted` | PASS |
| WSL | WSL 2 已启用并可用 | READY |
| Docker Desktop | 4.92.0，WSL 2 backend | READY |
| Docker Engine | 29.8.0，`docker info` 可正常响应 | READY |
| Docker Compose | v5.5.1 | READY |
| PostgreSQL Compose 声明 | `postgres:17.11-alpine3.24` 已在配置中定义 | READY TO CREATE |
| 真实 `.env` | 根目录文件存在，被 Git 忽略且未跟踪；未读取或验证内容、来源、变量完整性及 PostgreSQL 适用性 | BLOCKED / WAITING OWNER |

正式工程测试使用 SQLite test settings。Task 12E 累计正式自动化证据为 `717 passed`、`9 skipped`、`571 subtests`、`0 failed`；Task 13 六个提交逐步记录至 `827 passed`、`9 skipped`、`712 subtests`、`0 failed`；DATA-01 实现提交进一步记录 `apps/tests` 为 `837 passed`、`23 skipped`、`712 subtests`。这些均是对应历史提交证据，本轮文档治理不重跑业务测试。DATA-01 的独立 PostgreSQL 演示与备份恢复证据只适用于 `opsai-local-demo`，不解除 8J 的原持久环境阻塞。

## 6. 测试范围与 Wagtail 收集边界

### 6.1 正式 Django 工程

电脑 B 已执行正式工程范围测试：

```powershell
.\.venv\Scripts\python.exe -m pytest apps tests
```

Task 12E-08 及此前阶段累计形成的最终证据为 `717 passed`、`9 skipped`、`571 subtests`、`0 failed`。Django system check、`makemigrations --check --dry-run`、Ruff、Format、`git diff --check` 与 `node --check` 均通过。该结果不是 Task 12E-09A 重新执行；Task 12E-09A 单独提供真实 Chromium 页面验收证据。

Task 9A 与 Task 9B-1 的实施级结论分别记录在 Commit `cab3fc74544ae2199eb64be1e2e7c181269994ba` 和 `9f214d30d6b2934302602bc7a152b27f00274968`。Article demo 因正式 KB 编号服务尚未实现而按规则记为 `N/A - SAFE STOP`；未创建 Article、ArticleAudience、ArticleVersion 或 ReviewRecord 样本，未通过硬编码、随机值或临时拼接伪造编号。

Task 10 的 10A～10E 分别对应 Commit `cf8bf1ff1692dedd69e5fbf97f0632a460d66c0b`、`9721e2817135a4e6002d9a2d39e151fdc480b8f7`、`8435b4255e459ede018bee2dc6771caf89b6c76e`、`5fb5c1f9cedd6a347e1f240cb41d404b84125dec` 和 `807028ef3d5c2092fa679c811128acd3c07a30fc`，均已完成本地、GitHub、Gitee 三端同步。Desktop `1440 × 900` 与 Mobile `390 × 844` 验收通过；首页在 3 篇和 23 篇时均为 4 queries，分类均为 5 queries，详情为 3 queries，无异常 N+1。项目负责人最终人工确认首页、“电脑故障”分类、KB-900001 正式详情和 Published A 均正常，Draft B、隐藏分类及 KB-900003 无权限内容未泄露，统一 404 文案符合预期；临时 8765 服务、SQLite 数据库和验收目录已安全清理，8000 服务未受影响，正式数据库未操作。

### 6.2 根目录无限定 pytest

在仓库根目录无范围限制执行：

```powershell
.\.venv\Scripts\python.exe -m pytest
```

会同时收集 `experiments/wagtail_*`。由于正式根 `pyproject.toml` 环境尚未安装 Wagtail，当前实际结果是在收集阶段出现 Wagtail 导入错误及部分实验包导入错误。

该结果必须按以下边界解释：

- 不能描述为“正式 Django 工程测试失败”；当前正式工程已有 Task 10 `460 passed` 证据。
- 不能把测试收集成功或失败描述为 Wagtail 正式接入证据。
- 不能为消除 PoC 收集错误而擅自把 Wagtail 加入正式项目依赖。
- 后续正式融合任务应决定 Wagtail 根依赖、测试发现边界和实验测试运行入口。

## 7. PostgreSQL 与持久数据状态

电脑 B 的原 `opsai-it` 环境与 DATA-01 隔离演示环境必须分开解释：

- 仓库根目录 `.env` 当前存在、被 Git 忽略且未跟踪；本项目未读取或验证其内容、来源、变量完整性及 PostgreSQL 适用性。
- 未为 OPS-H05 创建或复制 `.env`。
- 原 `opsai-it` 环境的根 `.env` 安全来源和适用性仍未纳入 8J 验收；DATA-01 没有把演示配置或结论写回原环境。
- `opsai-local-demo` 已在独立数据库执行迁移、创建演示数据并完成备份恢复；这些写入受 DATA-01 授权且仅属于隔离演示资源。
- DATA-01 不证明原持久数据库、生产数据库、数据库注释、生产容量或 Wagtail PostgreSQL 行为已通过验收。

在项目负责人确认 `.env` 的安全来源和使用范围，并明确授权 PostgreSQL 启动、migration 状态检查、持久数据验证范围及回退边界前，后续 Agent 不得自行填写假密码、启动 PostgreSQL、执行迁移或修改持久数据。

## 8. 尚未完成或尚未正式接入

- Wagtail 正式依赖、正式 settings、正式路由、正式内容模型和统一 Service 接入。
- 旧内容批量迁移、正式切换、失败恢复和回退方案。
- PostgreSQL 下的查询、排序、迁移状态、数据库注释和 Wagtail 行为验证。
- 并发写入、锁策略和冲突处理；现有 `atomic()` 不能单独证明并发安全。
- Task 13 的 Outbox Worker/通知发送、原持久数据库迁移前置检查及负责人对完整主任务范围的独立整体验收。Service、Reader、审核 HTTP/UI、Task 13-08 行锁核心修复及 DATA-01/E2E 的隔离验收已存在，不得再描述为“尚未开始”。
- PG07 正式测试归档已完成，不再属于未完成项；Commit `a066b8e158d53770b2f9dab5e2c7e70c87817975` 仅新增该测试文件，已归档 SHA-256 为 `4C994737B880CDFE1E75391B99C601F94D702F149B4EFBBEB6AC9C500260854A`。
- 附件与完整生产审核发布生命周期；审核 Web 已完成独立 E2E 验收，但不等同生产上线。员工首页、分类、详情、P0 搜索、Task 12E 管理端知识编辑链和 DATA-01 隔离演示服务链已完成。
- `DINGTALK-H5-SSO-MVP-01` 已登记但未开始：钉钉 H5 免登、员工身份映射和既有受众权限复用属于其拟议最小范围；通讯录同步、工作通知及真实钉钉联调仍未开发。
- `workflow` 已有 Task 13 Service/Reader/Outbox/幂等基础，`audit` 已有 AuditEvent 基础；两者的完整 HTTP/UI、Worker 与运行闭环仍未形成。`dingtalk`、`service_desk` 仍主要处于骨架或规划状态，`search` 的标签/别名、高亮和日志能力尚未纳入 V1。
- 生产部署、移动端 Task 12E 视觉验收、正式持久 PostgreSQL、容量和上线安全验证；DATA-01 的演示备份恢复不能替代生产备份恢复。

## 9. 阻塞、风险与技术债

### 9.1 当前阻塞

- 任务 8J 因根目录 `.env` 的内容、来源、变量完整性及 PostgreSQL 适用性尚未验证，且没有 PostgreSQL 启动、真实 migration 或持久数据访问授权，保持 `BLOCKED / unassigned`；当前不能启动本地 PostgreSQL 开发环境或验证真实 Compose 变量。
- 8J 的阻塞继续影响真实 PostgreSQL 持久环境补充核验，但不影响已使用临时隔离 PostgreSQL 完成并封板的 Task 11；Task 11P-1 PASS 不解除 8J。
- Wagtail 正式接入方案和迁移边界仍待后续正式融合任务决定；Task 10 未改变该边界。

### 9.2 主要风险

- 仓库迁移文件和历史报告不能证明电脑 B 的持久数据库已应用相同迁移。
- Wagtail PoC 使用 SQLite 内存库和合成数据，不能外推为 PostgreSQL 或生产可用。
- 正式员工首页、分类、详情、P0 搜索读取路径和 Task 12E 管理端知识编辑链已经形成；DATA-01 又在独立演示环境中完成了一篇文章的 Service 审核发布、员工搜索/详情、权限隔离和备份恢复。Task 13 已有发布事务、审核证据、Reader 与审核 Web，Task 13-08-002 的修正夹具隔离并发 14 项通过，且 `TASK13-REVIEW-WEB-E2E-01` 已运行 114 项隔离 PostgreSQL 回归与浏览器验收；但 Worker/通知、原持久环境和完整主任务验收仍未形成生产闭环，Task 12E 窄屏视觉、附件和生产容量仍未验证。
- Task 12D 已覆盖六类真实竞争与 Lock wait；更大规模批量数据、生产失败恢复和正式切换仍缺少实际运行证据。

### 9.3 已知技术债与待决策项

- 正式 `KnowledgeContent` 的 App、表名、字段归属和迁移依赖图。
- 旧 `ArticleVersion` / `ReviewRecord` 的长期历史关联和切换策略。
- Wagtail 根依赖、正式测试发现范围及隔离实验的长期保留方式。
- 正式内容正文结构、旧数据转换和人工复核流程。

## 10. Git 与任务编排状态

- OPS-H05 已建立本文件，Commit 为 `e12add28540e9611facb14ca2eee143ebc2f00e3`。
- OPS-H06 已建立 `tasks/TASKS.yaml`，Commit 为 `d512e5791c5dfaacf80a18553babb51953bcc7e3`。
- OPS-H07 已建立 `tasks/CURRENT_TASK.md`，Commit 为 `2c9748fbe0c84ffd42d54a811636429502ee65fb`，并由项目负责人选择任务 9 作为唯一接力业务任务。
- OPS-H08 已建立 `docs/HANDOFF.md`，Commit 为 `78bfda06bf39dc7106529c6c23ad08215087b43c`；OPS-H09 执行前已实时核验本地、GitHub 与 Gitee 三端均为该完整哈希，工作区干净。
- Task 9A 已完成 Django Admin 维护入口和服务端权限边界加固，Commit 为 `cab3fc74544ae2199eb64be1e2e7c181269994ba`。
- Task 9B-1 已完成幂等最小演示数据命令，Commit 为 `9f214d30d6b2934302602bc7a152b27f00274968`。
- Task 9 VERIFY 状态 Commit `c1b32334a7f9d3928d8c6722675accbf553b6b6f` 已完成 GitHub、Gitee 与本地三端同步。
- 2026-09-30，项目负责人完成最终验收并确认 `FINAL ACCEPTANCE: PASS`；Task 9 状态为 `DONE`，负责人为 `codex`，任务 8J 单独保持 `BLOCKED`。
- Task 9 封板后元数据一致性 Commit `91c2e587a3e9c3513a7ed3d9674e69162c04809a` 已完成 GitHub、Gitee 与本地三端同步。
- Task 10 开工状态 Commit `706ece9e5ba3e86e28410ac5e02011d7d9ee266f`、10A～10E 业务 Commit 及 VERIFY 状态 Commit `713bb150d40bcf39cfcaf3be54d6e12a74e68a2e` 已完成双端同步。
- Task 10 的功能、安全、性能、正式工程回归、桌面和手机视觉验收以及项目负责人最终人工验收均已通过，当前状态为 `DONE / codex`。
- 当前无真实 Agent 切换；`docs/HANDOFF.md` 记录当前活动任务、实施基线与下一阶段安全边界。
- Task 11A Commit `6240147054f909c9f88c14d67e99f7c55ccc83d1`、Task 11B Commit `7ac5cd894db052dc3c7eb7e2721dbcc4f34d7ea6` 与 VERIFY 状态归档 Commit `56364d2dbde10d707df8f86aad463e9b1dd3d51c` 已完成双端同步；负责人视觉验收与 Task 11P-1 PostgreSQL 隔离专项均 PASS，Task 11 已正式封板为 `DONE / codex`。
- Task 12E-02～12E-08 分别对应 Commit `eababf6f19043fe44a925bd86e3142f38c80805a`、`b239e0186ae999e99fa3c51e18965d6a56eee4b9`、`a49bbf5fadea6c17ad2429adbbb149816d23240d`、`9c514983698a9e3edcfe76af129ffe2eb543cd75`、`a8238954d3f7639bdb9b0eb6f494eede2b7c317b`、`4b565784dbcbb8f0d9aa005797cf3cac1668f7b1` 和 `4e4a0bd25abed587c587c8bfc419b3ebe583198d`；历史记录显示这些提交当时已完成三端同步，但不替代本轮 Gitee 当前远端核验。
- Task 12E-09A 真实 Chromium 验收为 `PASS_WITH_VISUAL_FINDINGS`：Manage → Create → Edit → Autosave → Manual Save → History → Restore → Preview 主链、Employee Published-only 隔离和双标签 CAS 冲突均 PASS；P0/P1/P2 为 0，P3 为 2。Task 12E 当前为 `DONE / ACCEPTED`。
- Task 12E-09B 收口 Commit 为 `411535b32db4a40991e3c64228d018e9cebb17ed`；其父提交为 `4e4a0bd25abed587c587c8bfc419b3ebe583198d`，仅更新验收与治理文档。
- Task 13 六个线性提交为 `031a4fca26cebcaf5b67091142ac6b3b82c9cbaa`、`95af9ca7c06eced103a7a034482959c97df04852`、`6d6bb9808ef68b87de63cf1d1762105aa9f8485a`、`e88bf8e065807343a5b78a0a49c29d0824980b67`、`e422b16ba0826064a629604a217b93978101d5f7`、`5bf0632af3dd19163b7ac0fe0f6d126b6a19b19e`。负责人决定保留，但统一按已有实现、待治理确认与独立验收登记，不追认现有资料未证明的历史开工授权。
- Task 13-08 核心修复 Commit `1050b8fbf1fc384a79a90fcc86ae9320e5afb67e` 只修改 `apps/workflow/services.py` 及 Submit/Reject 两个测试文件；提交内 RED 2 项、GREEN 2 项及 199 项唯一回归通过。
- Task 13-08-001 为 PostgreSQL 13 PASS、1 FAIL；Task 13-08-002 的修正夹具为 14 PASS、0 FAIL。二者均为保留的隔离 Evidence；正式归档由后续单文件 Commit 独立完成，不得把归档描述成重新运行 PostgreSQL。
- Task 13-08-ARCHIVE Commit `a066b8e158d53770b2f9dab5e2c7e70c87817975` 的父提交为 `8049e17eabf97148b42a6c6b0196ac098bf1613c`，只新增 `apps/workflow/tests/test_pg_concurrency.py`；SHA-256 为 `4C994737B880CDFE1E75391B99C601F94D702F149B4EFBBEB6AC9C500260854A`，Git 提交统计为新增 993 行。Python 编译、Ruff lint、format check 和 Git 检查通过，归档时没有重新执行 PostgreSQL；原始版本已在独立 Evidence 目录备份。
- LOCAL-DEMO-G01 治理 Commit 为 `60408cdda7a281066eb1cd043e91ff13a2d7e005`；G02 治理 Commit 为 `04d9cea907d3b35e143a3475568aa05291115243`；DATA-01 实现 Commit 为 `d184033ee06630c1b1e23081c8060eb12848f4dd`。
- DATA-01 实现提交只新增五个授权文件；专项 10 PASS、正式 `apps/tests` 837 PASS、浏览器验收和备份恢复证据均已写入提交及 SOP。
- 最近一次实时远端核验中，GitHub `fusion/wagtail-poc` 为 `5bf0632af3dd19163b7ac0fe0f6d126b6a19b19e`，本地 DATA-01 基线相对其纯领先 11 个提交；Gitee 因 SSL 连接失败为 `UNKNOWN`。本状态不宣称三端同步，G03 不执行 Push。
- 历史快照曾记录 Task 12 为 `PAUSED / IN_PROGRESS HISTORY PRESERVED`、Task 13 为 `BACKLOG / unassigned`；后续分别经 P1/OAT-R3/负责人验收和本轮正式证据收口，二者现均为 `DONE`。`TASK13-REVIEW-WEB-E2E-01` 保持 `DONE / PASS`，任务 8J 保持 `BLOCKED / unassigned`。
- `KB-MULTI-FORMAT-IMPORT-01` 已于 2026-11-28 完成状态收口：实现提交 `4589dbd71885b27309e9be9ec51000d5981135a2` 为当前正式分支的祖先，最终验收报告为 `docs/KB-MULTI-FORMAT-IMPORT-01_最终验收报告.md`。历史 `pytest apps -q` 为 965 passed、23 skipped、737 subtests passed；P1 媒体专项、Django check、迁移一致性、Ruff 与 JS 检查通过。根目录 pytest 的 Wagtail PoC 误收集 16 错误、Windows 对 18027 内部 CA 未信任及镜像标签不可单独证明字节一致性均继续保留。
- `LOCAL-DEMO-REVIEW-WEB-01` 已完成离线实现：审核队列、详情、本人已审核记录、提交、批准与驳回页面均复用既有 Reader/Service；专项与关联测试 `51 passed`、`118 subtests`，全量离线回归 `846 passed`、`23 skipped`、`712 subtests`。
- Task 12D-00 为 `DONE / SYNCED`，12D-01 为 `DESIGN PASS`，12D-02～12D-06 均为 `DONE / SYNCED`；PostgreSQL 17.11 临时并发补证使用端口 15432 与 tmpfs，六类竞争和 Lock wait 均 PASS，资源已完全清理，且不构成 8J 验收。

## 11. 下一步边界

### 2026-11-29：Task 14A 开工登记

- Task 14 已由 `BACKLOG / unassigned` 更新为 `IN_PROGRESS / codex`；当前唯一执行阶段为 Task 14A，起始 HEAD 为 `894483ab1fd60ce72e8225d08a58a54586d9a80e`。
- 已确认员工反馈 MVP、受控服务跳转、员工/媒体服务端访问过滤和生命周期字段基础均已存在；Task 14B 不得重复实现这些能力。
- 紧急下架、归档、复审和受控恢复尚无正式事务 Service、管理入口、生命周期审计/幂等闭环及 PostgreSQL 并发证据。Task 14A 仅形成契约与白名单，等待负责人针对 14B 单独授权。

### 2026-11-29：Task 13 正式验收证据收口

- Task 13 对 Task 12 的显式依赖未修改；Task 12 已正式 `DONE`，依赖满足。
- 原始四项验收条件已逐项复核：Reviewer Scope 和自审/越权拒绝、批准版本与 Published-only 读取隔离、状态/审核/审计/Outbox 事务边界、幂等/冲突与 PostgreSQL 并发。相关实现提交均为当前 HEAD 的祖先。
- 历史隔离 PostgreSQL 证据包括 Task 13-08-002 的 `14 PASS` 与 `TASK13-REVIEW-WEB-E2E-01` 的 `114` 项定向回归及桌面/390×844 浏览器验收。本轮在 18013 合成 SQLite 隔离快照实际执行 Django check 和增量回归，结果为 `104 passed, 134 subtests passed`；不把该 SQLite 结果表述为 PostgreSQL 或生产验证。
- Task 12 P1 提交 `230e57cb14ba3e981d13617c1260e8945b32e390` 未触及审核 Service、审核 Reader、路由、模型或 PostgreSQL 并发测试；隔离快照相关 Task 13 文件与当前 HEAD 一致。Task 13-07 的 `FAILED / BLOCKED` 作为历史失败记录保留，13-08 修复与后继复验不改写历史。
- Task 13 收口时，Task 14 仍为 `BACKLOG / unassigned`。其后负责人已授权 Task 14A，当前主任务为 `IN_PROGRESS / codex`；Outbox Worker/通知投递属于 Task 16，反馈、下架与复审仍属于 Task 14，均未因 Task 13 收口提前完成。

### 2026-11-29：Task 12 正式封板

- 项目负责人已确认最终验收 `PASS`；Task 12 由 `VERIFY / OWNER ACCEPTANCE PENDING` 更新为 `DONE`。此前暂停、P1 与 VERIFY 记录均为历史事实并已保留。
- Django V1 正式能力覆盖 Article 稳定身份与 KB 编号、原子创建、草稿/版本链、自动保存、手动保存、CAS、历史恢复、草稿预览和员工 Published-only 隔离；`230e57cb14ba3e981d13617c1260e8945b32e390` 修复手动保存响应与富文本媒体交接。
- 独立 ClamAV 与合成 SQLite/Web 环境的 AT12-03 新图片上传关联、AT12-11 私有媒体权限隔离、AT12-13 实际 390×844 窄屏交互均 PASS。该隔离结果不代表生产上线、真实持久 PostgreSQL 或 8J 验收。
- ADR-0005 将 Wagtail 正式融合拆分为 `WAGTAIL-FORMAL-INTEGRATION-01 / BACKLOG`；该任务不阻塞 Task 13～20。下一项仅建议 Task 13 正式验收证据收口，须取得独立授权。

### 2026-11-29：Task 12 安全隔离验收追加结论

- 当前 HEAD 的仓库外隔离快照已完成 `check`、迁移、专项回归和浏览器验收；自动化结果为 `757 passed, 23 skipped, 682 subtests passed`，SQLite 跳过的 PostgreSQL 专项不替代历史 PostgreSQL 并发证据。
- 发现 P1：390×844 中手工保存的服务端已成功生成 SAVED 和后继 DRAFT，但前端显示“服务器返回的版本状态与当前页面不一致”并禁用编辑。Task 12 继续 `PAUSED / IN_PROGRESS HISTORY PRESERVED`，不进入 VERIFY/DONE。
- 证据报告和可复用 SOP 分别为 `docs/06-Process/Task12-安全隔离测试与最终验收-2026-11-29.md`、`docs/06-Process/OpsAI安全隔离测试环境启动与验收SOP.md`；未修改业务代码、真实 `.env`、Docker、持久数据库或其他 Worktree。

DATA-01、审核 Web E2E 与多格式导入均已有各自独立证据；当前没有获授权的后继业务任务。Task 13 正式验收证据收口已经完成，后续如需开展 Task 14，必须由负责人基于本次收口后的完整 HEAD 单独授权。Task 12、Task 13 均已 DONE；Task 13 六个既有提交及其历史证据保留，E2E 子任务不被表述为生产上线。

当前边界继续禁止自动执行：

- 创建或填写真实 `.env`、读取 `OpsAI.env`；
- 启动 PostgreSQL 或 OpsAI Compose；
- 执行真实 `migrate` 或修改持久数据；
- 把 Wagtail 加入正式根依赖、settings 或路由；
- 创建 Task 11C、修改已完成的 Task 11 / Task 12E / DATA-01 业务范围，或未经逐文件实施授权实现后续审核功能、附件、钉钉或生产部署；
- 创建 Article 假数据或绕过正式编号规则；
- 继续开发 Task 13、自动重做 DATA-01、Task 13-08 或审核 Web、自动恢复 Task 13-07、重复归档 `apps/workflow/tests/test_pg_concurrency.py`、执行 P3-UI-02 或扩大已冻结的 Task 12 V1 范围；
- 未经单独授权创建 Commit 或 Push。
## 2026-11-28：Task 12 范围裁决与封板准备

- 项目负责人已批准方案 B，正式记录见 `docs/07-ADR/0005-Task12范围裁决与Wagtail正式融合拆分.md`。Task 12 V1 封板范围以 ADR-0003 的 Django `Article + ArticleVersion` 业务能力为准；原始 Wagtail 融合范围、ADR-0002 与 F01～F08 历史成果保持完整保留。
- 新增 `WAGTAIL-FORMAL-INTEGRATION-01`，状态 `BACKLOG / unassigned`。该任务覆盖正式 Wagtail 依赖、迁移、权限、历史映射、持久 PostgreSQL 和回退演练；不作为 Task 13～20 的强制依赖。Task 13 仍依赖 Task 12，Task 14 仍依赖 Task 13。
- 已恢复当前默认工作区的 Python 3.13 `.venv`，根据 `pyproject.toml` 安装声明依赖并完成 `pip check`。未修改依赖声明、业务代码、Docker、数据库、迁移或 `.env`。
- 本轮未执行 Django check 或 pytest：`config.settings.test` 继承 `base.py`，而后者无条件加载根目录 `.env`，不符合本轮“不得读取真实 .env”的安全隔离前置条件。该配置加载边界是 Task 12 封板前仍需处理或经负责人批准的验证缺口。
- 未补齐 390×844 当前正式代码浏览器验收。运行中的 18027 是 multi-import 隔离环境，镜像标签和页面可达性均不足以证明其与当前正式分支字节一致，不能用作 Task 12 封板证据。
- Task 12 保持 `PAUSED / IN_PROGRESS HISTORY PRESERVED`，未提前标记 DONE 或 VERIFY；Task 13、Task 14 均未启动。

## 12. 2026-11-29：Task 12 P1 修复后 VERIFY

- `TASK12-MANUAL-SAVE-P1-01` 已在独立合成 SQLite/Web 环境完成技术补验：连续手工保存、自动保存与刷新、含图表恢复后继续保存、CAS 冲突、员工发布版隔离和私有草稿媒体拒绝、1280×720 与 390×844 交互均通过，未发现新 P0/P1。
- Task 12 主任务状态更新为 `VERIFY / OWNER ACCEPTANCE PENDING`；只等待负责人对现有 `http://127.0.0.1:18013/` 环境完成最终人工验收，不得提前标记 DONE。
- Task 13 仍为 `BACKLOG / unassigned`，Task 14 未授权，`WAGTAIL-FORMAL-INTEGRATION-01` 保持 `BACKLOG`。真实持久 PostgreSQL、8J、18027 CA 与镜像一致性限制均不因本次隔离验收解除。

## 2026-12-05：V12-01C 权限矩阵与实施契约

- V12-01A 只读调查已形成报告；负责人已确认 V12-01B 的 16 项业务决策，本轮完成 V12-01C 契约文件 `docs/06-Process/V12-01-双端三角色权限矩阵与实施契约.md`。
- 契约覆盖双端三角色、普通管理员基础/扩展权限、Django Group/Permission/直接权限/Scope/受众关系、直接发布复用、旧角色与历史审核兼容、登录入口、后台防提权和权限验收用例设计。
- 当前代码仍保留 `employee/editor/reviewer/knowledge_admin` 四个历史系统角色；权限矩阵是目标设计，不代表代码已适配或权限数据已变更。
- V12-01A 调查、V12-01B 16 项决策和 V12-01C 契约已通过负责人最终设计验收，V12-01 标记为 `DONE`；该状态仅表示权限设计完成，不表示业务代码已适配。V12-02～V12-12 继续保持原有未授权状态。
- 以 `47c192f0832853ed7baec8c1eabbe3d263851ab9` 作为本轮候选开发基线；其父提交为 `66c55f8ac02f2883ea13d2bde52103a8e8b826cc`，差异仅为文档/任务治理提交。工作区三个 `apps/accounts` 既有修改和项目级未跟踪 `.agents/` 均未触碰。
- 当前没有已授权业务实施任务；下一项仅建议 V12-02“旧角色兼容与迁移方案”，必须由负责人基于本次新 HEAD 单独授权。未执行业务代码、测试、迁移、数据库、Docker、真实 `.env` 或权限同步命令。
# V12-03A 授权安全基础（2026-12-06，进行中）

## 2026-12-07：V12-03A 最终验证完成

- 历史 ArticleVersion PostgreSQL CAS 缺陷已独立修复并提交 `2aba4c739591f2287076f5499812677e0689d0a7`；修复以文章与当前草稿行锁事务取代跨表 `QuerySet.update()` 子查询 CAS，真实 PostgreSQL 并发复现由 RED 变为 GREEN。
- 最终候选在专用合成 PostgreSQL 上完成产品授权/Admin/可信时间矩阵 `36 passed`，正式 `apps` 回归 `970 passed, 737 subtests passed`；PG01--PG30 的角色、范围、最后长期超级管理员、审计失败回滚与入口防绕过证据已登记于 V12-03A 验收报告。
- V12-03A 为 `DONE / AUTHORIZATION FOUNDATION VERIFIED`；V12-03 主任务仍为 `IN_PROGRESS`，V12-03B 未获授权。未读取真实 `.env`、未操作真实数据库或其他 Worktree，也未 Push。
- R5-FINAL-VERIFY 已补齐 PG27--PG30：空间授权/撤销审计失败回滚、真实唯一约束冲突回滚和独立连接并发失败无残留均通过。此前 `c35d153` 早于四项专属证据创建的执行偏差已如实保留并由后续测试/治理提交纠正；不改写已有 Git 历史。

- 负责人已授权 `V12-03` 从 `BACKLOG` 变更为 `IN_PROGRESS`；当前仅完成其内部阶段 V12-03A 的模型、迁移、受控授权服务、Admin 防旁路及基础测试实现，尚未创建本地提交或推送。
- 关键安全契约为：有效产品 `SUPER_ADMIN` 加显式直接 Permission 才能执行高风险写入；任一受支持的授权变更后保留至少一名长期合格超级管理员。技术数据库管理员的直接 SQL 操作属于明确的基础设施信任边界，不构成业务入口。
- 当前阻塞：已恢复独立合成 PostgreSQL，且 PG11/PG13 双连接锁等待到期复验与 PostgreSQL 授权专项 `32 passed` 已通过。A/B 对照显示旧基线和候选均出现相同 16 项失败；其中 15 项为 PostgreSQL 测试夹具在 TestCase 事务内重复关闭已消费 FileResponse 所致，已最小修复。最终候选 PostgreSQL `apps` 回归现为 `965 passed, 1 failed, 737 subtests passed`；余下文章版本 CAS 并发失败在旧基线同样复现，尚未获独立知识业务修复授权。真实扫描私有媒体旧库升级已通过：旧业务 Service 实际生成 clean 媒体、ReviewRecord、SelfPublishRecord、Outbox 与 Audit，候选迁移后 SHA-256、媒体关联、版本指针和受众 200/404 拒绝优先边界均保持且无自动产品角色授予。PG01～PG30 完整矩阵仍未完成；因此不能宣称 V12-03A 验收通过或创建提交。
- 最终候选快照 SQLite 应用回归（排除三份受保护的 V12-03B 候选账户文件）：`938 passed, 28 skipped, 737 subtests passed`；其中新增的 2 项 PostgreSQL 专属可信时间测试在 SQLite 下按设计跳过。独立 PostgreSQL 空库迁移与 Django check 通过，任务 YAML 已由 PyYAML 6.0.3 实际解析，63 项任务依赖无环。
