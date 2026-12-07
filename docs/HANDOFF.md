# OpsAI AI Handoff

> 2026-12-07：V12-03C 已完成双端联合技术验收与负责人操作验收准备，当前主任务为 `VERIFY / OWNER ACCEPTANCE PENDING`。实际本轮 PostgreSQL 定向入口/Scope/授权测试为 `21 passed`；Django check、迁移漂移检查通过。SQLite `1009 passed, 36 skipped, 740 subtests passed` 与 PostgreSQL `1045 passed, 740 subtests passed` 是经最终业务源码快照比对后继承的历史全应用回归证据。真实 Edge 已再次验证 1280×720 和 390×844 管理端；负责人手册为 `docs/06-Process/V12-03-管理端与统一登录验收手册.md`，隔离入口为 `http://127.0.0.1:18015/`。仅可在负责人给出操作验收结论后再决定后续；不得自动启动 V12-04、Push、触碰 `.agents/`、真实 `.env`、真实数据库或其他 Worktree。

> 2026-12-07：V12-03B 已完成统一登录与管理端整合的独立验收和本地提交。专用合成 SQLite 全 apps 回归为 `1009 passed, 36 skipped, 740 subtests passed`，专用合成 PostgreSQL 全 apps 回归为 `1045 passed, 740 subtests passed`；Django check、迁移漂移检查、任务范围 Ruff 与 `git diff --check` 通过。真实 Edge 已完成桌面和 390×844 手机入口验证，最终手机数值为 `390×844 / clientWidth 375 / scrollWidth 375`。专用 ClamAV 和 `http://127.0.0.1:18015/` 仅为合成 loopback 验收资源，保留但不得影响其他环境。`V12-03` 仍为 `IN_PROGRESS`；当前无后继实施授权，等待负责人基于本阶段新 HEAD 独立授权 V12-03C。三个候选账户文件、`.agents/`、真实 `.env`、真实数据库和其他 Worktree 均未触碰。

> 2026-12-07：V12-03A 已完成最终收口。历史 PostgreSQL CAS/媒体回归修复为独立提交 `2aba4c739591f2287076f5499812677e0689d0a7`；最终合成 PostgreSQL 授权矩阵 36 passed、正式 apps 回归 970 passed/737 subtests passed。V12-03A 状态为 `DONE / AUTHORIZATION FOUNDATION VERIFIED`，V12-03 仍为 `IN_PROGRESS`；不得启动 V12-03B，须等负责人基于新 HEAD 授权。三个候选账户文件与 `.agents/` 保持未提交且未触碰，未操作真实 `.env`、真实数据库或其他 Worktree。
> R5-FINAL-VERIFY：已补齐 PG27--PG30 的专属 PostgreSQL 事务/约束/并发证据（10 passed），并记录 `c35d153` 早于最终四项证据提交的执行偏差；保留历史，不 amend。第三个提交只包含补验测试和治理纠正。

> 2026-12-05 更新：V12-02 已完成旧角色兼容、迁移预览及安全回滚设计，状态为 `DONE / MIGRATION DESIGN PASS`。设计文件为 `docs/06-Process/V12-02-旧角色兼容与迁移回滚方案.md`；未实施业务代码、真实迁移、数据库或账号权限变更。当前没有已授权实施任务，下一项仅建议 V12-03，必须基于本次收口后的精确 HEAD 单独授权。

> 2026-12-05 更新：`OPS-CR-001-CLOSEOUT-R2` 已完成，当前资料状态为 `DONE / DOCUMENTATION CLOSED`。V12-01A 调查、V12-01B 16 项历史记录与 D01～D09 正式裁决、V12-01C 权限矩阵与实施契约已完成最终设计验收，V12-01 状态为 `DONE / DESIGN APPROVED`；仅完成权限设计，未实施业务代码。当前没有已授权业务实施任务，下一项仅建议 V12-02，必须由负责人基于本次收口后的精确 HEAD 单独授权。新 Agent 必须以 PRD V1.2 为唯一有效需求基线；V1.1B/V1.1A 仅作历史参考。V1.2 代码适配尚未完成，不得把当前旧角色、审核实现或隔离验收证据描述为新版完成。

## 2026-12-05：V12-01 最终设计验收完成

- 接受 `47c192f0832853ed7baec8c1eabbe3d263851ab9` 为正式开发基线；其父提交为 `66c55f8ac02f2883ea13d2bde52103a8e8b826cc`。
- V12-01C 契约已覆盖 B01～B16 与 D01～D09 的统一追溯、三角色矩阵、普通管理员基础/扩展权限、Scope 与临时授权、直接发布、受众拒绝优先、旧角色/历史审核兼容、登录安全、后台防提权和后续测试设计。
- V12-01 标记为 `DONE` 仅表示权限设计完成；未修改权限代码、账号、数据库或迁移。本段的 V12-02 `BACKLOG` 为当时历史状态，已由本文件顶部的 V12-02 `DONE / MIGRATION DESIGN PASS` 更新取代。
- 三个既有 `apps/accounts` 未提交文件及未跟踪 `.agents/` 均未纳入本轮提交；远端状态未核验，不能声称同步完成。

> `OPSAI-TWO-PORTAL-SIMPLIFICATION-01` 为历史 V1.1B 专项，S01～S05 证据保留。负责人实际验收记录为 8 项通过、5 项失败、6 项待验；仓库未保存五项失败的逐项复现细节，不得将其当作已确认代码缺陷或改写为 PASS。S05-P1-01 已停止，分别由 V12-01/V12-03/V12-04/V12-07/V12-12 承接仍有效验收要求。V12-01 设计阶段现已封板；V1.2 代码改造须另行授权。

## 2026-12-01：S05 技术验收完成，等待负责人操作验收

- S05 起始 HEAD 为 `b1b392a2019abea4fcdcf9c01e89712b23c2fb12`，开工工作区干净。发现的唯一 P1 是成功发布后的 HTTP 重放被 View 的当前草稿预检错误拦截；已在 `apps/knowledge/manage_views.py` 最小修复，并在 `apps/knowledge/tests/test_self_publish_web.py` 增加重放、撤权和跨文章覆盖。
- 实物补验使用 S04 专用合成 DOCX：不完整关系清单样本被安全拒绝且无草稿残留；完整样本经真实 ClamAV 得到 `clean` 后导入 `KB-000002`，表格文本保留。随后经既有 S03 Service 发布，`dev_employee` 读取正式版本成功；样本仅留在隔离目录，未进入 Git。
- 关键结果：SQLite 自主发布专项 `10 passed, 3 skipped`；专用 PostgreSQL 自主发布 HTTP/并发专项 `13 passed, 3 subtests passed`；隔离全 `apps` 为 `982 passed, 26 skipped, 740 subtests passed`。SQLite 跳过的 26 项均为明确 PostgreSQL 专属并发/锁测试。S04 历史 PostgreSQL、ClamAV、桌面和 390×844 主链证据保持有效。
- 验收资源继续运行且不得清理：`D:\Desktop\OpsAI\isolated-test-environments\two-portal-s04-01\source`、服务 `http://127.0.0.1:18014/`、专用 PostgreSQL `127.0.0.1:15442`、专用 ClamAV `127.0.0.1:3316`。无 `.env`；全部是合成数据和 loopback。
- 负责人操作手册：`docs/06-Process/OpsAI-V1.1B-双端化负责人验收手册.md`。`s04_manager` 为专用合成知识管理员；密码须由负责人在隔离环境中安全设置，不能写入文档、Git 或报告。普通员工、编辑员和审核员可经受控 `/dev/login/` 模拟切换；生产设置始终关闭该入口。
- 当前状态为 `VERIFY / OWNER ACCEPTANCE PENDING`。不要自动启动 S06、Task 14B、Task 14、Push、部署或清理任何隔离资源；负责人完成手册操作后需另行给出结论或 S06 授权。

## 2026-12-01：S04 管理端入口整合与隔离验收

- 开工基线：`fusion/wagtail-poc` / `8bf44439fecaefc3f90b617fd48108f8b6885cea`。S04 只新增管理端自主发布确认页面与专项测试，并调整用户端导航文案；没有模型、迁移或 Service 实现变更。
- 发布 POST 严格白名单化，只接受当前 `draft_id`、CAS 锁版本与幂等键；会重新验证直接 Permission 和活动 `KnowledgeManagerSpaceScope`，随后仅委托 S03 的 `self_publish_article_version()`。不直接写 Article/Version，不伪造 ReviewRecord，也不改变审核入口。
- 隔离快照：`D:\Desktop\OpsAI\isolated-test-environments\two-portal-s04-01\source`；无 `.env`，本轮同步七个明确文件的 SHA-256 均与正式工作区相同。独立 SQLite、私有媒体、ClamAV 3316 与 PostgreSQL 15442 只保存合成数据；不要清理、覆盖或复用 S02/S03 资源。
- 实测：SQLite 全 apps `980 passed, 26 skipped, 740 subtests passed`；定向回归 `140 passed, 3 skipped, 258 subtests passed`；PostgreSQL 空库迁移及并发/审核/页面专项 `23 passed, 3 subtests passed`。Django check、迁移一致性、Ruff、格式和 JS 检查均通过。
- 浏览器：1280×720 与 390×844 完成管理员用户端入口、新建、媒体扫描、自动保存、确认发布和后继草稿；普通员工可见正式 v1 且没有管理入口，直访管理端 403；手机无横向溢出。本轮仅形成 S04 独立本地 Commit；之后仅可等待负责人单独授权 S05，不得启动 Task 14B 或 Push。

## 2026-12-01：S03 最终升级验收与本地提交

- 起始基线：`fusion/wagtail-poc` / `8f10eb5676df8cc0214362de4261de6c46718527`。S03 仅在当前工作区未提交补丁中实现，未覆盖 S02 成果。
- S02 `seed_demo_data` 不创建 Article 的原因是其早期最小演示职责；S02 快照实际含有 `apps/knowledge/services.py:create_article` 与正式 KB 编号原子创建 Service。本次历史样本通过该正式 Service、受控上传、真实 ClamAV、提交审核和独立批准创建。
- 历史升级演练：新建合成 `opsai_s02_upgrade_data_01` 后迁移 S02，再复制到 `opsai_s03_upgrade_data_01` 并应用 S03 迁移；私有图片与附件按明确路径复制到隔离媒体目录。未使用真实 `.env`、真实员工、持久 PostgreSQL 或其他任务资源。
- 升级完整性：历史 KB、Article/Version 指针、ReviewRecord、媒体 SHA-256/扫描、受众/角色、Audit/Outbox 均保留；没有回填或伪造自主发布记录。随后新自主发布关联一条 `SelfPublishRecord`、一条审计和一条 Outbox，且不创建 ReviewRecord。
- 发现并修复重新发布时先校验新 `PUBLISHED` 造成条件唯一约束冲突的问题；现先将旧正式版本转为 `SUPERSEDED`。SQLite 受影响回归 `33 passed, 3 skipped`，隔离 PostgreSQL 自主发布专项 `7 passed`，Django check 与迁移一致性通过。
- `selectors.py` 的临时证据表读取门槛已主动回退且最终与 HEAD 一致；它不属于同步遗漏。Reader 继续按账号、文章状态、当前 `PUBLISHED` 指针和拒绝优先受众读取；独立审核/自主发布事实分别由 `ReviewRecord`/`SelfPublishRecord` 保存。
- 业务实现 Commit：`27a48a2993fa4ac9d73e92728497b0d59f0e1ecb`。下一步仅可由负责人另行授权 S04。不得自动启动 S04、Task 14B、Push 或操作真实环境；Gitee TLS 继续为 `UNKNOWN`。

## 2026-11-30：S02 最终升级验证与交接边界

- 当前 HEAD 的 S02 实现 Commit：`ea09b48562be90286a1495ab0a9c5ae31bdffa72`；S01 完整基线：`c870d6a7845b27739e11f99486414df35f0397c2`。S01 为 S02 的祖先，S02 Commit 仅含模型、0011 迁移、授权 Service 与专项测试四个文件。
- 仓库外专用快照和 Docker PostgreSQL 17.11 合成实例完成旧库升级。旧快照真实迁移至 knowledge.0010，通过正式 Service 建立合成发布链后，S02 快照实际应用 knowledge.0011；未连接真实数据库、未读取 `.env`、未操作其他 Worktree。
- 升级保持用户/Group/旧直接权限/ReviewerScope/Article 指针/版本/ReviewRecord/Audit/Outbox；新 Scope 表含两个业务索引及 manager+space 唯一约束，新 Permission 已生成而未自动赋予任何 Group 或旧用户。
- 当前证据允许将 S02 记为完成；整个双端化专项保持 `IN_PROGRESS`。下一 Agent 不得直接实施 S03；如获授权，S03 应复用现有审核发布事务并在自主发布操作中保留独立、可审计的事实，不得伪造审核记录。Gitee TLS 为 `UNKNOWN`，不 Push。

## 1. 当前交接状态

当前没有真实的 Agent 切换事件。本轮完成 Task 13 正式验收证据收口；未修改数据库、容器、真实 `.env` 或其他工作区。多格式导入最终验收报告位于 `docs/KB-MULTI-FORMAT-IMPORT-01_最终验收报告.md`；实现提交为 `4589dbd71885b27309e9be9ec51000d5981135a2`。Task 13 六个既有实现提交和历史失败/修复证据均保留，主任务已完成。

| 项目 | 当前值 |
| --- | --- |
| 当前已登记任务 | `OPSAI-TWO-PORTAL-SIMPLIFICATION-01`；`IN_PROGRESS / codex` |
| 最近完成任务 | Task 13；`DONE`（正式验收证据收口，2026-11-29） |
| 后续待授权事项 | Task 14B，依赖本专项；不得自动启动 |
| 本轮开工基线 | `894483ab1fd60ce72e8225d08a58a54586d9a80e` |
| 远端实时状态 | GitHub 与 Gitee 的 `fusion/wagtail-poc` 均为 `894483ab1fd60ce72e8225d08a58a54586d9a80e`；Task 14A 本轮不 Push |
| 本轮验证 | 只读核验确认 `4589dbd` 为当前正式分支祖先；最终验收报告记录 Firefox、P1、历史自动化与隔离环境证据，未在本轮重跑 |
| Task 12 | `DONE`；Django V1 范围、P1 修复、OAT-R3 与负责人最终验收均已完成 |
| Task 13 | `DONE`；正式入口、隔离 PostgreSQL、Web E2E 与本轮增量回归证据已收口 |
| 当前等待动作 | 完成 Task 14A 规划后，等待负责人基于当时完整 HEAD 单独授权 Task 14B；不得自动启动 |
| 当前禁止动作 | 不自动开展 Task 12、Task 13、Task 14 或钉钉真实接入；不操作原持久数据库或真实 `.env`，不 Push、Merge 或部署 |
| Agent 切换状态 | 未发生 |

DATA-01 的事实边界：实现 Commit 只新增独立 Compose、演示配置样例、正式 Service 编排命令、10 项安全测试和 SOP。演示环境完成创建、保存、提交、独立审核、批准发布、员工搜索/详情、未登录与无权隔离、幂等和备份恢复验证，外部通知发送次数为 0。审核 Web 只接线既有 Reader/Service；后续 `TASK13-REVIEW-WEB-E2E-01` 已在另一套独立资源完成浏览器与 PostgreSQL 验收，仍不得描述为生产上线。

Task 12 V1 的正式内容权威为 `Article + ArticleVersion`，Task 12B～12D 已完成模型、原子创建与版本链实现，Task 12E 已完成正式管理端创建、编辑、保存、历史、恢复和草稿预览入口。autosave 使用 `expected_lock_version` 乐观 CAS，过期 token 不会 last-write-wins；manual save 执行 `DRAFT(n) → SAVED(n) + 新 DRAFT`，后续版本号在 Article 行锁下按最大值加一；`SAVED` 历史不可由正式 Writer / Admin 修改；restore 创建带 `restored_from_version` 血缘的新 `DRAFT`，不修改来源历史。`current_published_version` 保持不变，员工仍只读取正式 `PUBLISHED` 版本。

Task 12 当前阶段：

| 阶段 | 基线 / 内容 | 状态 |
| --- | --- | --- |
| 12A | ADR-0003 正式写入契约与融合范围冻结 | `DONE / SYNCED` |
| 12B | 最小 Model / Migration 增量 | `DONE / SYNCED` |
| 12C | KB 编号服务与原子 Article 创建 | `DONE / SYNCED` |
| 12D | manual save / autosave / 乐观锁 / 历史恢复 | `DONE / SYNCED` |
| 12D-00 | SAVED full_clean 前置修复 | `DONE / SYNCED` |
| 12D-01 | 版本写入状态机 / 乐观锁 / 历史恢复设计审计 | `DESIGN PASS` |
| 12D-02～12D-06 | autosave、manual save、restore、SQLite 收口及 PostgreSQL 并发补证 | `DONE / SYNCED` |
| 12E | 正式编辑页面 / 草稿预览 / 浏览器验收 | `DONE / ACCEPTED` |
| 12E-02～12E-08 | 管理列表、Create、Draft 编辑、Autosave、Manual Save、History/Restore、Draft Preview | `DONE / SYNCED` |
| 12E-09A | 真实 Chromium 完整管理链与视觉验收 | `PASS_WITH_VISUAL_FINDINGS` |
| 12E-09B | 验收与治理收口 Commit `411535b32db4a40991e3c64228d018e9cebb17ed` | `DONE` |

Task 12E 的累计自动化证据为 `717 passed`、`9 skipped`、`571 subtests`、`0 failed`；Django check、迁移一致性、Ruff、Format、`git diff --check` 与 `node --check` 均 PASS。Task 12E-09A 使用仓库外独立 SQLite 与真实 Chromium 完成 Manage → Create → Edit → Autosave → Manual Save → History → Restore → Preview、Employee Published-only 隔离及双标签 CAS 冲突验证；P0/P1/P2 为 0，P3 为 2。

两项非阻塞遗留为 Create 表单视觉一致性与 Edit 页“预览草稿”/“保存版本并继续编辑”的视觉层级；均进入管理端 UI 统一精修 Backlog。窄屏验收为 `NOT_EXECUTED_BROWSER_CAPABILITY`，正式持久 PostgreSQL 与 Task 13 均未在本次浏览器验收中执行。详细证据见 `docs/06-Process/Task12E-管理端知识编辑链验收.md`。

Task 12 主任务的上述封板前置已全部满足；负责人于 2026-11-29 确认最终验收 PASS，故当前状态为 `DONE`。此前 `PAUSED / IN_PROGRESS HISTORY PRESERVED` 与 `VERIFY / OWNER ACCEPTANCE PENDING` 是历史阶段记录，不应覆盖当前结论。

### 1.1 2026-11-29：Task 13 正式验收证据收口

- Task 13 的原始四项验收条件已按现有任务定义逐项复核：审核身份与权限、批准发布与版本隔离、状态/审核/审计/Outbox 事务一致性，以及幂等/冲突/PostgreSQL 并发。
- 当前分支包含六个 Task 13 实现提交、13-08 修复和 PG07 归档；`TASK13-REVIEW-WEB-E2E-01` 的隔离 PostgreSQL 定向回归为 `114` 项通过，并有 1280×720 与 390×844 浏览器证据。该证据不等同真实生产或持久数据库验收。
- 本轮在 18013 合成 SQLite 隔离快照实际执行 Django check 与增量回归，结果为 `104 passed, 134 subtests passed`；任务代码快照与当前 HEAD 的相关 Task 13 文件一致。Task 12 P1 提交仅涉及管理端保存和富文本媒体交接，不影响审核 Service、Reader、路由、模型或 PostgreSQL 并发测试。
- Task 13-07 `6 PASS / 7 FAIL / 1 ERROR` 的 `FAILED / BLOCKED` 结论为历史事实，保持不变；13-08 修复和 `14 PASS` 后继证据不追溯改写该记录。
- Task 13 现为 `DONE`。上述 Task 14 未获授权的描述是 Task 13 收口当时的边界；反馈、下架与复审仍留在 Task 14，Outbox Worker/通知可靠投递仍留在 Task 16，8J 继续 `BLOCKED`。

### 1.1A 2026-11-29：Task 14A 开工与范围

- 负责人已授权启动 Task 14；主任务为 `IN_PROGRESS / codex`，当前唯一阶段为 Task 14A，基线 `894483ab1fd60ce72e8225d08a58a54586d9a80e`。
- 14A 只进行能力映射、生命周期契约和 14B 白名单规划。员工反馈 MVP、服务跳转、受众过滤和私有媒体保护为既有能力，不重复开发。
- 14B 的真实缺口是紧急下架与归档事务、权限、幂等、审计/Outbox、管理端最小入口及员工/媒体隔离回归；风险自动下架策略和生命周期记录模型方案均等待负责人裁决。

### 1.2 Task 13 既有实现与验收缺口（历史记录）

| Commit | 已有实现 | 历史测试证据 | 尚缺 |
| --- | --- | --- | --- |
| `031a4fca26cebcaf5b67091142ac6b3b82c9cbaa` | Reviewer Scope、动作权限及审核唯一约束 | `735 passed`、`9 skipped`、`582 subtests` | 持久 PostgreSQL 迁移前置检查、独立验收 |
| `95af9ca7c06eced103a7a034482959c97df04852` | AuditEvent、Outbox、幂等基础 | `761 passed`、`9 skipped`、`585 subtests` | 持久 PostgreSQL、Worker/通知、独立验收 |
| `6d6bb9808ef68b87de63cf1d1762105aa9f8485a` | 提交审核 Service | `785 passed`、`9 skipped`、`624 subtests` | HTTP/UI、PostgreSQL 并发、独立验收 |
| `e88bf8e065807343a5b78a0a49c29d0824980b67` | 驳回 Service 与后继 Draft | `800 passed`、`9 skipped`、`657 subtests` | Approve-vs-Reject 竞争、独立验收 |
| `e422b16ba0826064a629604a217b93978101d5f7` | 原子批准发布/重新发布 | `818 passed`、`9 skipped`、`697 subtests` | 双 Reviewer、锁等待、事务隔离、独立验收 |
| `5bf0632af3dd19163b7ac0fe0f6d126b6a19b19e` | 五类审核 Reader | `827 passed`、`9 skipped`、`712 subtests` | HTTP/UI、独立验收 |

ADR-0004 只证明负责人选择 Reviewer Scope 方案 B；本段记录的是 Task 13 收口前的历史证据边界。六项提交按负责人决定保留；后续正式验收收口已将 Task 13 更新为 `DONE`。

Task 13-08 核心 Commit `1050b8fbf1fc384a79a90fcc86ae9320e5afb67e` 已从 Submit/Reject 的 Article 加锁查询移除可空 `current_published_version` 联表，只保留 `space`。提交记录 RED 2 项、GREEN 2 项，及 199 项唯一回归通过。Task 13-08-001 使用原始 PG07 副本得到 PostgreSQL 13 PASS、1 FAIL；Task 13-08-002 使用修正夹具得到 14 PASS、0 FAIL。

归档前正式仓库原始 `apps/workflow/tests/test_pg_concurrency.py` 的 SHA-256 为 `08E6DAE26FFD8959592C47FB77BA5604B69A2543308F36CDB855C08D7E143E23`；Task 13-08-002 已验证修正副本的 SHA-256 为 `4C994737B880CDFE1E75391B99C601F94D702F149B4EFBBEB6AC9C500260854A`。两个摘要对应不同版本。修正版本已由 Commit `a066b8e158d53770b2f9dab5e2c7e70c87817975` 作为唯一文件正式纳入 Git，Git 提交统计为新增 993 行；原始版本已在独立 Evidence 目录备份。本次归档没有重新执行 PostgreSQL，14/14 PASS 仍是 Task 13-08-002 的历史验证证据。

Task 11 V1 已正式封板。员工链继续只读取 `current_published_version`，Task 12 的草稿、`SAVED` 历史和管理预览不得进入员工搜索或正式详情。Task 12D 的 SQLite 整链验证已通过；PostgreSQL 17.11 临时隔离验证使用端口 15432 与 tmpfs，六类真实竞争和 Lock wait 均 PASS，资源已完全清理。该证据不代表真实持久环境获准使用或 8J 已完成，8J 保持 `BLOCKED / unassigned`。

Task 11 实施与验收证据：

| 阶段 | Commit | 标题 | 状态 |
| --- | --- | --- | --- |
| 11A | `6240147054f909c9f88c14d67e99f7c55ccc83d1` | `feat(search): add secure employee article search reader` | `DONE / SYNCED` |
| 11B | `7ac5cd894db052dc3c7eb7e2721dbcc4f34d7ea6` | `feat(search): add employee search results page` | `DONE / SYNCED` |
| VERIFY 归档 | `56364d2dbde10d707df8f86aad463e9b1dd3d51c` | `docs(ai-handoff): move OpsAI task 11 to verify` | `DONE / SYNCED` |

Task 11A 专项为 `13 passed / 16 subtests`，Task 11B 专项为 `13 passed / 11 subtests`，knowledge 回归为 `310 passed / 59 subtests`，正式工程回归为 `486 passed / 102 subtests`。Reader 在 3 条和 23 条结果时均为 1 query，搜索页面在 3 条和 23 条结果时均为 4 queries，无 N+1。

项目负责人视觉验收 PASS：网络搜索 21 条并按 20+1 分页，打印机搜索 1 条，不存在关键词和 Draft-only 关键词均为 0 条，隐藏知识未泄露，KB-910001 正式详情链路及桌面、手机页面均通过。PostgreSQL 17.11 隔离专项同样 PASS：Migration 与 11A/11B 专项测试通过，中文 substring、特殊字符、DENY、Draft、状态边界、稳定排序、`NULLS LAST`、count 和 pagination 与 SQLite 契约一致；1,000 篇合成数据性能无明显异常，临时资源已全部清理。当前 V1 不要求改为 PostgreSQL FTS。

上一任务 Task 10 的内部阶段和双端同步证据如下：

| 阶段 | Commit | 标题 | 状态 |
| --- | --- | --- | --- |
| 10A | `cf8bf1ff1692dedd69e5fbf97f0632a460d66c0b` | `feat(knowledge): add formal employee knowledge readers` | `DONE / SYNCED` |
| 10B | `9721e2817135a4e6002d9a2d39e151fdc480b8f7` | `feat(knowledge): add secure employee knowledge home` | `DONE / SYNCED` |
| 10C | `8435b4255e459ede018bee2dc6771caf89b6c76e` | `feat(knowledge): add audience-filtered category pages` | `DONE / SYNCED` |
| 10D | `5fb5c1f9cedd6a347e1f240cb41d404b84125dec` | `feat(knowledge): add secure published article detail page` | `DONE / SYNCED` |
| 10E | `807028ef3d5c2092fa679c811128acd3c07a30fc` | `test(knowledge): harden employee page final regression` | `DONE / SYNCED` |

Task 10 最终验证为页面专项 `30 passed`、knowledge `310 passed`、正式工程回归 `460 passed`；Django check、迁移一致性检查、Ruff、format 和 diff 检查通过。Desktop `1440 × 900` 与 Mobile `390 × 844` 浏览器验收通过，无异常 N+1。Task 10 V1 正式前端为 Django Templates + 项目自有 `static/css/opsai.css`，Bootstrap / HTMX 为 `NOT REQUIRED FOR TASK 10 V1`。

项目负责人最终人工视觉验收为 PASS：首页、分类页、知识详情、返回链路、无权限 404、隐藏知识隔离和 Draft 隔离均通过；员工首页、“电脑故障”分类、KB-900001 正式详情和 Published A 均正常，Draft B、隐藏分类及 KB-900003 无权限内容未泄露，KB-900003 返回统一员工侧 404。临时 8765 服务、`visual.sqlite3` 与验收目录已清理，8000 服务未受影响，正式数据库未操作。

因此，当前不存在真实的“上一执行 Agent → 下一建议 Agent”业务交接记录。本节不填写不存在的上一执行 Agent、交接时间或接管现场，也不把 DONE 状态同步伪装成新的 Agent 交接事件。

## 2. 文档职责与边界

`docs/HANDOFF.md` 只回答：正在进行中的任务如果必须中断，下一位 Agent 需要知道哪些现场事实、应如何安全接续。

- `docs/PROJECT.md`：说明项目是什么、长期范围和技术路线。
- `docs/PROJECT_STATE.md`：说明项目当前总体做到哪里及已有验证证据。
- `tasks/TASKS.yaml`：登记任务池、依赖和任务状态。
- `tasks/CURRENT_TASK.md`：定义当前唯一允许做什么。
- `docs/HANDOFF.md`：记录当前任务做到哪里，以及如何交给下一位 Agent。

没有真实切换、中断或接管需求时，本文件保持“当前无待处理 AI 交接”，不得为了日常更新制造交接历史。

## 3. 何时建立真实交接记录

出现以下任一情况，并且当前任务尚未完成时，应使用第 4 节模板建立真实交接记录：

- 当前 Agent 额度耗尽或无法继续；
- Codex、Qoder CN、Claude Code 或其他 Agent 之间切换；
- 更换电脑或执行环境；
- 当前任务遇到阻塞，需要其他 Agent 接手；
- 会话即将结束，任务做到一半必须中断；
- 项目负责人要求切换执行端或执行者。

交接记录必须填写真实 Agent 名称、真实时间、完整 Git 哈希、实际 Commit、实际文件现场、已执行的命令和真实结果。不得用“大概”“应该”“可能”“估计”代替可核验事实；未执行的检查必须明确写“未执行”。

## 4. 正式交接模板

复制以下模板建立真实交接记录。所有字段均必须填写；不适用时写“不适用”，没有内容时写“无”，工作区干净时明确写“工作区干净”，不得留空。

### 4.1 基本信息

1. **项目：** `<填写项目名称与实际仓库路径>`
2. **当前任务编号：** `<与 tasks/CURRENT_TASK.md 和 tasks/TASKS.yaml 一致的编号>`
3. **当前任务名称：** `<填写完整任务名称>`
4. **上一执行 Agent：** `<填写真实 Agent 名称，不得虚构>`
5. **下一建议 Agent：** `<填写真实建议对象；尚未确定时明确写“未指定”，不得猜测>`
6. **交接时间：** `<填写含时区的真实时间，例如 YYYY-MM-DD HH:mm:ss +08:00>`
7. **当前状态：** `<填写 READY / IN_PROGRESS / VERIFY / BLOCKED / HANDOFF 等真实状态，并说明依据>`

### 4.2 本轮工作

8. **本轮目标：** `<填写本轮获授权的目标和明确边界>`
9. **已完成：** `<逐项填写已完成工作及可核验证据；没有则写“无”>`
10. **未完成：** `<逐项填写剩余工作；没有则写“无”>`
11. **当前问题：** `<填写阻塞、风险、错误现象和解除条件；没有则写“无”>`

### 4.3 文件现场

12. **修改文件：**
    - 已提交修改：`<列出文件及对应完整 Commit 哈希；没有则写“无”>`
    - 未提交修改：`<列出已跟踪文件及修改性质；工作区干净则写“工作区干净”>`
    - 修改范围说明：`<说明每个文件为什么修改，不得遗漏或混入任务外文件>`
13. **未跟踪文件：** `<逐项列出 git status 中的未跟踪文件；没有则写“无”>`

### 4.4 Git 现场

14. **当前分支：** `<填写完整分支名>`
15. **当前 HEAD：** `<填写 40 位完整 Commit 哈希>`
16. **本轮 Commit：** `<逐项填写完整哈希和完整标题；未创建则写“无”>`
17. **GitHub 推送状态：** `<填写“已同步 / 未同步 / 未验证”；已实时核验时附目标分支和 40 位完整哈希>`
18. **Gitee 推送状态：** `<填写“已同步 / 未同步 / 未验证”；已实时核验时附目标分支和 40 位完整哈希>`

不能只写“已推送”。“已同步”必须有实时远端查询证据；没有查询就写“未验证”。

### 4.5 验证现场

19. **验证命令：** `<按实际执行顺序逐条填写可复现的完整命令和运行目录；未执行则写“未执行”>`
20. **测试结果：** `<逐条对应命令填写真实结果，例如“386 passed”；失败或未执行必须如实记录>`

### 4.6 运行环境与数据风险

21. **Docker/服务状态：**
    - 是否启动：`<是 / 否 / 不适用>`
    - 容器名称：`<逐项列出；没有则写“无”>`
    - 服务状态：`<运行、停止、异常或不适用，并附核验方式>`
    - 数据卷：`<名称和是否由本轮创建；没有则写“无”>`
    - 是否需要停止：`<是 / 否 / 不适用，并说明原因>`
22. **是否涉及 migration：** `<是 / 否>`
    - 若为“是”：填写 migration 文件、是否已应用、应用环境和回滚风险。
23. **是否涉及数据库写入：** `<是 / 否>`
    - 若为“是”：填写写入对象、测试数据库 / 开发数据库 / 其他环境，以及是否可回滚和安全回滚方法。
24. **是否涉及敏感配置：** `<是 / 否>`
    - 只记录变量名、是否必需、是否存在、是否被 Git 跟踪或忽略，以及安全配置方式。
    - 可以写“需要 `.env`”，严禁记录或复制 `.env` 正文、`SECRET_KEY` 实际值、数据库密码、API Key、Token、Cookie、私钥或账号密码。

### 4.7 回滚与下一步

25. **回滚方式：**
    - 代码回退：`<优先填写基于明确 Commit 的 revert 或经确认的具体文件恢复方式>`
    - 工作区恢复：`<逐文件说明如何安全保留或恢复未提交工作>`
    - 数据库回滚：`<说明是否涉及及风险；不涉及则写“不适用”>`
    - Docker 资源：`<说明容器、网络、卷的影响和处理要求；不涉及则写“不适用”>`
    - 不得建议 `git reset --hard`、`git clean -fd`、force push 或其他破坏历史及未知现场的操作。
26. **下一步建议：** `<填写下一项最小、安全、已获授权或需负责人确认的动作>`
27. **下一 Agent 开工必读文件：**
    1. `AGENTS.md`
    2. `docs/PROJECT.md`
    3. `docs/PROJECT_STATE.md`
    4. `docs/HANDOFF.md`
    5. `tasks/TASKS.yaml`
    6. `tasks/CURRENT_TASK.md`
28. **下一 Agent 应首先执行的检查：**

    在实际仓库根目录依次执行：

    ```powershell
    git status --short --untracked-files=all
    git branch --show-current
    git rev-parse HEAD
    git log --oneline -10
    ```

    然后核对实际 HEAD、HANDOFF 记录的 HEAD、`tasks/CURRENT_TASK.md`、`tasks/TASKS.yaml` 和工作区现场。任一项不一致时立即停止，不继续开发，不自行 restore、stash、reset、clean、merge 或 rebase；应保留现场并向项目负责人报告差异。

## 5. 交接证据规则

### 5.1 Git 证据

- 分支必须写完整名称，HEAD 和已核验远端 HEAD 必须写 40 位完整哈希。
- 本轮 Commit 必须同时记录完整哈希和标题；没有 Commit 时明确写“无”。
- GitHub 与 Gitee 分别记录“已同步 / 未同步 / 未验证”。远端推送命令成功但尚未实时查询时，不能写“已同步”。
- 已提交修改、未提交修改和未跟踪文件必须分开记录，并与 `git status --short --untracked-files=all` 一致。

### 5.2 测试与验证证据

- 每项结果必须能对应到实际执行的命令、运行目录和真实输出。
- 不得只写“测试通过”；应写明例如“命令：`...`；结果：`386 passed`”。
- 未运行的测试、Django check、迁移检查或静态检查必须明确写“未执行”及原因，不得引用其他任务的历史结果冒充本轮结果。

### 5.3 Docker、服务与持久数据证据

- 涉及 Docker、PostgreSQL、Web 服务或 Worker 时，必须记录是否启动、容器名称、服务状态、数据卷和是否需要停止。
- 不涉及时明确写“不适用”，不得留空。
- migration 为“是”时，必须记录文件、应用状态、应用环境和回滚风险。
- 数据库写入为“是”时，必须记录写入对象、环境和可回滚性，不得读取或记录真实凭据。

### 5.4 敏感信息保护

交接记录严禁出现真实 `SECRET_KEY`、数据库密码、API Key、Token、Cookie、私钥、账号密码或 `.env` 正文。需要配置时只说明变量名、状态和安全来源，不记录实际值。

### 5.5 安全回滚

回滚说明必须分别覆盖代码、未提交工作区、数据库和 Docker 资源。代码优先基于可核验 Commit 使用安全的 revert，或在明确目标并保留用户改动的前提下逐文件恢复；不得用破坏性命令掩盖未知修改或改写远端历史。

## 6. 下一 Agent 开工流程

1. 按第 4 节第 27 项顺序完整读取六个接力文件。
2. 在仓库根目录执行第 28 项四条 Git 检查命令。
3. 对照真实交接记录核对 HEAD、当前任务、任务登记、工作区、Commit、远端与验证证据。
4. 只有现场一致且项目负责人已经授权当前任务时，才查看相关代码、运行安全验证并继续唯一当前任务。
5. 发现任何不一致、未知修改、状态冲突或权限缺口时，立即停止扩展实施，保留现场并报告；不得自行清理、恢复或改写历史。

## 7. 当前备注

- Task `10` 当前状态为 `DONE`，负责人为 `codex`；10A～10E 已完成并双端同步，项目负责人最终人工视觉验收为 PASS。
- Task 9 保持 `DONE / codex`；Task 10 的直接依赖已经满足。
- Task 10 正式员工首页、分类页、知识详情页及返回链已完成；安全、缓存、自动转义、响应式和性能验收通过。
- 正式员工读取来源为 `current_published_version`；列表 Reader 为 `employee_visible_articles`，详情 Reader 为 `get_employee_article_detail`；V1 正文使用 `body_plaintext → body_text`。
- Task 10 V1 正式前端为 Django Templates + 项目自有 CSS；Bootstrap / HTMX 当前不要求接入。
- Task 11A、11B 已完成并双端同步，项目负责人视觉验收与 PostgreSQL 隔离专项均 PASS；Task 11 当前为 `DONE / codex`，不需要 Task 11C。
- Task 12A～12E 已完成，ADR-0003 为 `Accepted`；Task 12E 为 `DONE / ACCEPTED`，收口 Commit 为 `411535b32db4a40991e3c64228d018e9cebb17ed`。`PAUSED / IN_PROGRESS HISTORY PRESERVED` 是 Task 12 的历史阶段状态，当前已由负责人最终验收更新为 `DONE`。
- LOCAL-DEMO-DATA-01 已由 Commit `d184033ee06630c1b1e23081c8060eb12848f4dd` 完成；只证明隔离本地演示能力。审核 Web 的独立环境浏览器与 PostgreSQL 验收已由 `TASK13-REVIEW-WEB-E2E-01` 完成，但不等同生产验收。
- 当前没有真实 Agent 切换；如后续切换，下一 Agent 必须先核验本轮新 HEAD、DATA-01 Commit/SOP、ADR-0003、ADR-0004 及 Task 13 既有证据，不得自行启动后续审核、Task 12、Task 13 或重做 DATA-01。
- 任务 8J 保持 `BLOCKED / unassigned`；Task 13 保持 `BACKLOG / unassigned`。
- Task 13 六个既有提交已经覆盖 submit、reject、approve/publish 和 Reader 等底层能力；其审核 HTTP/UI、隔离 PostgreSQL 与桌面/手机 E2E 已由 `TASK13-REVIEW-WEB-E2E-01` 完成，但 Worker/通知、持久环境和负责人对完整主任务的独立验收仍缺失，因此 Task 13 未完成。
- `KB-MULTI-FORMAT-IMPORT-01` 已完成：历史 `pytest apps -q` 为 965 passed、23 skipped、737 subtests passed；P1 媒体专项、Django check、迁移一致性、Ruff 与 JS 检查均通过。根目录 pytest 的历史 Wagtail PoC 误收集 16 错误、Windows 未信任 18027 内部 CA、以及 18027 镜像标签不能单独证明字节一致性，均为保留限制而非本轮隐去项。
- 禁止触碰 `AI-OpsAI-IT-wagtail-poc` 的 20 项未提交改动、`AI-OpsAI-IT-mainline` 的 10 项未提交/未跟踪改动，以及 `AI-OpsAI-IT-multi-import` 隔离工作区。HANDOFF 文本不能授予执行权；下一步仅建议 Task 13 正式验收证据收口，须先获单独授权。
## 2026-11-29：Task 12 安全隔离验收结果

- 基线未变：`fusion/wagtail-poc` / `698890beb05c70ed515ec03019f09d27c649cc61`；本轮只使用仓库外 `task12-verification-02` 快照、合成 SQLite、私有媒体和 loopback `127.0.0.1:18012`。
- 已实际通过：Django check、迁移、`757 passed, 23 skipped, 682 subtests passed`、管理/创建/编辑/自动保存/历史/恢复/预览/员工发布版图文阅读的浏览器路径。
- 未通过：手工保存后前端提示版本状态不一致并禁用编辑；服务端实际已创建 SAVED 和后继 DRAFT。作为 P1，Task 12 保持 PAUSED，需独立最小修复授权后复验。
- 详见 `docs/06-Process/Task12-安全隔离测试与最终验收-2026-11-29.md` 与 `docs/06-Process/OpsAI安全隔离测试环境启动与验收SOP.md`。未 Commit/Push；未修改业务代码、Docker、`.env`、持久数据库或其他 Worktree。

## 2026-11-28：Task 12 范围裁决、环境恢复与封板准备

- 基线：`D:\Desktop\OpsAI\AI-OpsAI-IT-fusion-integration-01`，`fusion/wagtail-poc`，`698890beb05c70ed515ec03019f09d27c649cc61`；开始时工作区干净，GitHub 与 Gitee 均核验为相同 HEAD。
- 已完成：负责人方案 B 已写入 ADR-0005；新增 `WAGTAIL-FORMAL-INTEGRATION-01` 为 `BACKLOG / unassigned`，不阻塞 Task 13～20。Task 13→Task 12、Task 14→Task 13、Task 19→8J 依赖均保持不变。
- 环境：在当前工作区创建 `.venv`（Python 3.13.13），按 `pyproject.toml` 完成 editable + dev 安装并通过 `pip check`。`.venv` 受 `.gitignore` 排除；未写入项目依赖声明、Docker、数据库、迁移、`.env` 或业务代码。
- 本轮未执行 Django check/pytest：`config.settings.test` 经 `base.py` 无条件调用 dotenv 读取根 `.env`，不满足本轮安全隔离条件。不得将历史 717 passed 等结果说成本轮重跑。
- 窄屏验收：未获得能证明对应当前 `698890...` 正式代码的安全隔离浏览器环境。18027 对应 `opsai-multi-import-acceptance-01`，不是 Task 12 当前代码验收环境；未进行容器重启、重建或数据写入。
- Task 12 仍暂停，等待：① 经授权的无真实 `.env` 测试设置或明确测试环境授权；② 当前代码的 390×844 浏览器证据；③ 项目负责人最终确认。不得启动 Task 13、Task 14 或 Wagtail 正式融合。

## 2026-11-29：TASK12-MANUAL-SAVE-P1-01 最终补验

- 已完成：手工保存 P1 修复、富文本媒体交接、最终浏览器补验。正式工作区为 `fusion/wagtail-poc` / `698890beb05c70ed515ec03019f09d27c649cc61`；隔离服务 `http://127.0.0.1:18013/` 保持运行，使用合成 SQLite，未读取真实 `.env`。
- 验收：连续三次手工保存、刷新恢复、含图表历史恢复、双标签 CAS、员工正式发布内容与私有草稿媒体隔离，以及 1280×720、390×844 核心交互通过；没有新 P0/P1。截图与操作记录见 `docs/06-Process/Task12-安全隔离测试与最终验收-2026-11-29.md`。
- 本段记录补验结束时的历史状态：Task 12 当时为 `VERIFY / OWNER ACCEPTANCE PENDING`。负责人随后于 2026-11-29 最终验收 PASS，当前为 `DONE`；Task 13、Task 14、`WAGTAIL-FORMAL-INTEGRATION-01` 不启动，状态和依赖不变。
- 保留限制：真实持久 PostgreSQL / 8J 未获授权，根目录 pytest 的历史 Wagtail PoC 误收集仍存在；18027 不属于本轮隔离验收环境。
# V12-03A-R5 补充验收交接（2026-12-06）

## V12-03A-R5-ENV-RECOVERY（2026-12-06，未收口）

- 新建的合成 PostgreSQL 验收资源为 `opsai-v12-03a-r5-final-postgres`，仅绑定 `127.0.0.1:15444`；凭据以仓库外当前 Windows 用户 DPAPI 保护，未读取真实 `.env`、旧容器凭据或持久数据库。
- 已修正可信时间顺序：治理锁、用户/角色及必要空间锁完成后，以独立数据库语句取得 `Now()`。PostgreSQL 双连接 PG11（操作者到期）和 PG13（目标管理员到期）实际锁等待复验通过；授权专项共 `32 passed`。
- 最终候选快照 SQLite `apps` 回归通过：`938 passed, 28 skipped, 737 subtests passed`。PostgreSQL 完整 `apps` 回归为 `953 passed, 16 failed, 726 subtests passed`；失败为范围外的知识历史/媒体数据库连接关闭与文章版本 CAS 并发问题，禁止在 V12-03A 中顺手修复。
- 尚未完成：真实扫描私有媒体通过旧正式业务流程关联至历史版本的升级验证；PG01–PG30 中除已有服务/约束和 PG11/PG13 外的完整并发矩阵；因此不得提交、不得启动 V12-03B。YAML 已实际安全解析：63 项任务、依赖引用完整、无自依赖/循环，`V12-03=IN_PROGRESS`。

### 回归归因更新

- A/B 使用独立 PostgreSQL 数据库执行同一 16 项失败集合，旧基线和候选均为 `16 failed, 4 passed, 5 subtests passed`，确认不是 V12-03A 特有回归。
- 两个 FileResponse 测试夹具在 Django test client 已消费响应后再次调用 `response.close()`；这会在 PostgreSQL TestCase 事务内二次触发 `request_finished`。改为仅关闭资源闭包后，知识历史和媒体专项恢复通过。
- 最终候选 PostgreSQL `apps` 回归为 `965 passed, 1 failed, 737 subtests passed`。唯一余项为 `ArticleVersionPostgreSQLConcurrencyTests.test_two_autosaves_with_same_token_have_one_winner`，A/B 均复现“双请求均 DRAFT_CONFLICT”，需独立知识 CAS 缺陷裁决或修复授权。

- 当前分支/基线：`fusion/wagtail-poc`，开工 HEAD `43c44aa7ade443ee6050eef5f43fdef15e862724`。V12-03 已按负责人补充授权登记为 `IN_PROGRESS`；V12-03A 为内部阶段，不新增 YAML 任务 ID。
- 已完成：以数据库同语句 `Now()` 取得治理锁后的可信时间；通用 User Admin 只读高风险授权字段并禁止硬删除用户；专项测试 `30 passed`，最终源码的排除候选文件应用回归 `938 passed, 26 skipped, 737 subtests passed`，测试 settings 下 `manage.py check` 与 `makemigrations --check --dry-run` 通过。
- 已完成旧库升级：旧 `43c44aa` 业务 Service 实际生成独立 ClamAV `clean` 私有媒体、审核发布和自主再发布事实；候选迁移后 SHA-256、正式媒体关联、正式/工作版本指针、Review/SelfPublish/Outbox/Audit、受众 200/404 拒绝优先均保持，且未自动生成产品角色授予。证据为仓库外 `v12-03a-r5-final-02\media-upgrade-validation-r7.log`。
- 未完成且不得提交：PG01–PG30 实际 PostgreSQL 完整矩阵、最终 YAML 复验与独立 Commit。完整 PostgreSQL `apps` 回归仍有一个已 A/B 证实的旧知识 CAS 并发失败，需负责人独立裁决或修复授权；不得将其降级为通过。隔离 PostgreSQL 容器仍运行，但不得读取真实 `.env`、容器秘密或猜测凭据。
- 保护不变：`apps/accounts/views.py`、`apps/accounts/tests/test_dev_login.py`、`apps/accounts/tests/test_employee_login.py` 及 `.agents/` 未修改、未暂存；不得启动 V12-03B、Push 或触碰其他 Worktree。
