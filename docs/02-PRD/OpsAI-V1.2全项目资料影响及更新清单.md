# OpsAI V1.2 全项目资料影响及更新清单

扫描范围：当前仓库中的 `docs/`、`tasks/`、`README.md`、`AGENTS.md`、`CHANGELOG.md` 及 `experiments/` 说明文件；排除 `.git`、`.venv`、缓存、数据库、敏感配置和第三方源码。扫描日期：2026-12-05。

| 文件路径 | 资料类型 | 当前处理 | 依据/结果 |
| --- | --- | --- | --- |
| `docs/02-PRD/产品需求文档PRD-V1.2-双端简化版.md` | PRD | 新建 | 当前有效基线，覆盖 CR-001-01～09 |
| `docs/02-PRD/产品需求文档PRD-V1.1A-钉钉集成核心试点版-优化稿.md` | 历史 PRD | 保留原件 | 不覆盖，作为历史参考 |
| `docs/02-PRD/产品需求文档PRD-V1.1B-双端精简版.md` | 过渡 PRD | 保留原件 | 记录 V1.1B 历史实现与自主发布证据 |
| `docs/04-Architecture/系统架构与API接口清单.md` | 架构/API | 增加 V1.2 目标附录 | 区分当前接口与目标接口 |
| `docs/04-Architecture/Django项目模块目录结构.md` | 架构 | 待同步检查 | 模块边界不变，角色语义由 V1.2 附录约束 |
| `docs/05-Database/knowledge_models_reference.py` | 数据库参考 | 不变 | 代码样参考，不是本轮迁移依据 |
| `docs/07-ADR/0004-Task13审核发布与Reviewer空间权限架构决策.md` | 历史 ADR | 保留原件 | 旧审核实现决策，不代表 V1.2 当前必经流程 |
| `docs/07-ADR/0006-双端化与知识自主发布策略.md` | ADR | 保留原件 | V1.1B 历史决策，V1.2 由 ADR-0007 替代当前语义 |
| `docs/07-ADR/0007-V1.2双端三角色与直接发布适配.md` | ADR | 新建 | 说明替代关系、历史保留和后续适配边界 |
| `docs/PROJECT.md` | 长期说明 | 更新 | V1.2 基线、角色和现状口径 |
| `docs/PROJECT_STATE.md` | 状态 | 更新 | 明确代码仍是旧实现，新增需求未实现 |
| `docs/HANDOFF.md` | 接力 | 更新 | 冷启动必须读取 V1.2 和当前差异 |
| `tasks/TASKS.yaml` | 任务池 | 更新 | 新增 OPS-CR-001 及后续适配任务，不清空历史 DONE |
| `tasks/CURRENT_TASK.md` | 当前任务 | 更新 | 登记本轮资料同步，禁止自动启动代码改造 |
| `README.md` | 项目入口 | 更新 | 指向 V1.2 并声明代码适配未完成 |
| `AGENTS.md` | Agent 规则 | 更新 | V1.2 唯一有效基线、三角色和直接发布边界 |
| `docs/06-Process/OpsAI-IT-Codex分阶段开发指令.md` | 开发流程 | 保留并由 V1.2 约束 | 不伪造历史实施指令，后续任务以 V1.2 为准 |
| `docs/06-Process/OpsAI-V1.1B-双端化负责人验收手册.md` | 历史验收 | 保留原件 | 仅证明 V1.1B 隔离验收，不作为 V1.2 通过证据 |
| `experiments/wagtail_f04`～`f08` | PoC | 不变 | 历史隔离实验，不标记为正式 V1.2 能力 |

历史验收、旧 PRD、旧 ADR 和代码中的旧术语允许保留；其旁边必须有当前基线或差异说明，不能把历史证据冒充 V1.2 验收。


## 157 项当前扫描对象逐项处置记录

统计口径：当前 `docs/` 与 `experiments/` 主处置表实际包含 157 项。扫描排除 `.git`、虚拟环境、缓存、数据库文件和 pyc；仓库根目录、`tasks/` 和本清单之外的项目入口另列于“补充范围”，不计入 157 项主表。每一项均有明确处置状态。

| 文件路径 | 处理状态 | 处理结果 |
| --- | --- | --- |
| `docs/01-Research/15个核心问题.txt` | 历史保留 | 历史研究、旧版本、PoC/验收或流程证据，原件不覆盖 |
| `docs/01-Research/20个核心问题的回答.txt` | 历史保留 | 历史研究、旧版本、PoC/验收或流程证据，原件不覆盖 |
| `docs/01-Research/deep seek回答.docx` | 历史保留 | 历史研究、旧版本、PoC/验收或流程证据，原件不覆盖 |
| `docs/01-Research/产品需求文档PDR - 副本.docx` | 历史保留 | 历史研究、旧版本、PoC/验收或流程证据，原件不覆盖 |
| `docs/01-Research/产品需求文档PDR.docx` | 历史保留 | 历史研究、旧版本、PoC/验收或流程证据，原件不覆盖 |
| `docs/01-Research/新建 文本文档.txt` | 历史保留 | 历史研究、旧版本、PoC/验收或流程证据，原件不覆盖 |
| `docs/01-Research/运维AI故障知识库平台 - 项目名称及需求分析文档.docx` | 历史保留 | 历史研究、旧版本、PoC/验收或流程证据，原件不覆盖 |
| `docs/01-Research/重要信息.docx` | 历史保留 | 历史研究、旧版本、PoC/验收或流程证据，原件不覆盖 |
| `docs/02-PRD/OpsAI-V1.2待完成代码改造任务清单.md` | 已生成新版 | 本轮 OPS-CR-001-FIX 产物或修订文档 |
| `docs/02-PRD/OpsAI-V1.2全项目资料影响及更新清单.md` | 已生成新版 | 本轮 OPS-CR-001-FIX 产物或修订文档 |
| `docs/02-PRD/OpsAI-V1.2新旧需求逐条追溯表.md` | 已生成新版 | 本轮 OPS-CR-001-FIX 产物或修订文档 |
| `docs/02-PRD/OpsAI-V1.2需求变更记录.md` | 已生成新版 | 本轮 OPS-CR-001-FIX 产物或修订文档 |
| `docs/02-PRD/OpsAI-V1.2资料一致性验收报告.md` | 已生成新版 | 本轮 OPS-CR-001-FIX 产物或修订文档 |
| `docs/02-PRD/OpsAI项目资料版本索引.md` | 已生成新版 | 本轮 OPS-CR-001-FIX 产物或修订文档 |
| `docs/02-PRD/产品需求文档PRD-V1.1A-钉钉集成核心试点版-优化稿.md` | 历史保留 | 历史研究、旧版本、PoC/验收或流程证据，原件不覆盖 |
| `docs/02-PRD/产品需求文档PRD-V1.1B-双端精简版.md` | 历史保留 | 历史研究、旧版本、PoC/验收或流程证据，原件不覆盖 |
| `docs/02-PRD/产品需求文档PRD-V1.1-钉钉集成版.md` | 历史保留 | 历史研究、旧版本、PoC/验收或流程证据，原件不覆盖 |
| `docs/02-PRD/产品需求文档PRD-V1.2-双端简化版.md` | 已生成新版 | 本轮 OPS-CR-001-FIX 产物或修订文档 |
| `docs/04-Architecture/Django项目模块目录结构.md` | 无须修改 | 模块职责边界未因九项决策改变，V1.2 角色语义由 PRD/ADR 约束 |
| `docs/04-Architecture/系统架构与API接口清单.md` | 已更新 | 补充 V1.2 基线、现状边界或接力约束 |
| `docs/05-Database/knowledge_models_reference.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `docs/06-Process/LOCAL-DEMO-DATA-01-SOP.md` | 历史保留 | 历史研究、旧版本、PoC/验收或流程证据，原件不覆盖 |
| `docs/06-Process/OpsAI-IT-Codex分阶段开发指令.md` | 已更新 | 补充 V1.2 基线、现状边界或接力约束 |
| `docs/06-Process/OPSAI-TWO-PORTAL-SIMPLIFICATION-01-实施影响矩阵.md` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `docs/06-Process/OpsAI-V1.1B-双端化负责人验收手册.md` | 历史保留 | 历史研究、旧版本、PoC/验收或流程证据，原件不覆盖 |
| `docs/06-Process/OpsAI安全隔离测试环境启动与验收SOP.md` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `docs/06-Process/PILOT-BACKUP-RESTORE-01-SOP.md` | 历史保留 | 历史研究、旧版本、PoC/验收或流程证据，原件不覆盖 |
| `docs/06-Process/PILOT-PRODUCTION-DEPLOYMENT-BASELINE-01-SOP.md` | 历史保留 | 历史研究、旧版本、PoC/验收或流程证据，原件不覆盖 |
| `docs/06-Process/Task12E-管理端知识编辑链验收.md` | 历史保留 | 历史研究、旧版本、PoC/验收或流程证据，原件不覆盖 |
| `docs/06-Process/Task12-安全隔离测试与最终验收-2026-11-29.md` | 历史保留 | 历史研究、旧版本、PoC/验收或流程证据，原件不覆盖 |
| `docs/06-Process/Task12-范围裁决与封板验收-2026-11-28.md` | 历史保留 | 历史研究、旧版本、PoC/验收或流程证据，原件不覆盖 |
| `docs/06-Process/Task13-正式验收收口-2026-11-29.md` | 历史保留 | 历史研究、旧版本、PoC/验收或流程证据，原件不覆盖 |
| `docs/06-Process/Task14A-现有能力映射与生命周期契约.md` | 历史保留 | 历史研究、旧版本、PoC/验收或流程证据，原件不覆盖 |
| `docs/07-ADR/0001-内容受众选择器权限语义.md` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `docs/07-ADR/0002-Wagtail融合基线与最小设计.md` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `docs/07-ADR/0003-Task12正式文章写入与版本链架构决策.md` | 历史保留 | 历史研究、旧版本、PoC/验收或流程证据，原件不覆盖 |
| `docs/07-ADR/0004-Task13审核发布与Reviewer空间权限架构决策.md` | 历史保留 | 历史研究、旧版本、PoC/验收或流程证据，原件不覆盖 |
| `docs/07-ADR/0005-Task12范围裁决与Wagtail正式融合拆分.md` | 历史保留 | 历史研究、旧版本、PoC/验收或流程证据，原件不覆盖 |
| `docs/07-ADR/0006-双端化与知识自主发布策略.md` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `docs/07-ADR/0007-V1.2双端三角色与直接发布适配.md` | 已生成新版 | 本轮 OPS-CR-001-FIX 产物或修订文档 |
| `docs/Archive/运维AI故障知识库平台 - 项目名称及需求分析文档.docx` | 历史保留 | 历史研究、旧版本、PoC/验收或流程证据，原件不覆盖 |
| `docs/HANDOFF.md` | 已更新 | 补充 V1.2 基线、现状边界或接力约束 |
| `docs/KB-MULTI-FORMAT-IMPORT-01_最终验收报告.md` | 历史保留 | 历史研究、旧版本、PoC/验收或流程证据，原件不覆盖 |
| `docs/PROJECT.md` | 已更新 | 补充 V1.2 基线、现状边界或接力约束 |
| `docs/PROJECT_STATE.md` | 已更新 | 补充 V1.2 基线、现状边界或接力约束 |
| `experiments/wagtail_f02/f02_settings.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f02/f02_urls.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f02/README.md` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f02/requirements.resolved.txt` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f02/requirements.txt` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f02/verify.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f03a/auth.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f03a/README.md` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f03a/run.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f03a/settings.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f03a/test_access.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f03a/urls.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f03b/default_settings.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f03b/default_urls.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f03b/README.md` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f03b/run.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f03b/settings.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f03b/test_access.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f03b/test_default.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f03b/test_profiles.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f04a/__init__.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f04a/apps.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f04a/migrations/__init__.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f04a/migrations/0001_initial.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f04a/migrations/0002_alter_knowledgecontent_options.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f04a/models.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f04a/README.md` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f04a/run.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f04a/settings.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f04a/tests.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f04a/versions.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f04b/__init__.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f04b/apps.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f04b/README.md` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f04b/run.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f04b/settings.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f04b/tests.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f04b/urls.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f04b/views.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f04b/wagtail_hooks.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05a/__init__.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05a/apps.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05a/body_rules.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05a/migrations/__init__.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05a/migrations/0001_initial.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05a/migrations/0002_tasksubmission.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05a/models.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05a/policy.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05a/README.md` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05a/run.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05a/services.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05a/settings.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05a/templates/wagtail_f05a/review.html` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05a/tests.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05a/urls.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05a/views.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05a/wagtail_hooks.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05b/__init__.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05b/apps.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05b/eligibility.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05b/finish.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05b/README.md` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05b/run.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05b/services.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05b/settings.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05b/templates/wagtail_f05b/review.html` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05b/test_compat.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05b/test_http.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05b/test_services.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05b/tests.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05b/views.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f05b/wagtail_hooks.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f06/middleware.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f06/readers.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f06/README.md` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f06/run_audience.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f06/run_detail.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f06/run_http.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f06/settings.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f06/test_http.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f06/test_readers.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f06/urls.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f06/views.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f07/__init__.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f07/apps.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f07/conversion.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f07/import_service.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f07/migrations/__init__.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f07/migrations/0001_initial.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f07/models.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f07/README.md` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f07/run_conversion.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f07/run_import.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f07/settings.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f07/source_codec.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f07/test_conversion.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f07/test_import.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f07/test_integration.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f08/body_text.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f08/middleware.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f08/preview_page.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f08/README.md` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f08/run_integration.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f08/run_page.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f08/run_plaintext.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f08/settings.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f08/templates/wagtail_f08/article_detail.html` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f08/test_body_text.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f08/test_integration.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f08/test_page.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f08/urls.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |
| `experiments/wagtail_f08/views.py` | 无须修改 | 已核对；不承载本轮 V1.2 当前需求基线，保留现状 |

## 补充范围与缺失项

| 对象 | 处理状态 | 处理结果 |
| --- | --- | --- |
| `AGENTS.md`、`README.md` | 已更新 | 已补充 V1.2 基线、当前实现与目标需求边界。 |
| `tasks/TASKS.yaml`、`tasks/CURRENT_TASK.md` | 已更新 | 已登记本轮资料整改任务及 V12-01～V12-12 规划，未启动业务改造。 |
| `C:\Users\Administrator\Downloads\第一阶段实施任务书_OpsAI项目.md` | 原件已核验 | 原件存在，SHA-256 为 `F39FCCFE86709218A17579CCC3EF9A02EF0566274BA87D7BC54794D238CC2090`；未修改原件。 |
| `docs/06-Process/第一阶段实施任务书_OpsAI项目V1.1适配PRDV1.2.md` | 已生成新版 | 完整保留原 H01～H10 与 AI 接力目标，仅增加 V1.2 基线、三角色、直接发布、冷启动和任务池补充。 |
| `docs/02-PRD/OpsAI-V1.2资料整改验收报告.md` | 已生成新版 | 记录本轮残留语义整改、YAML 实际解析、保护验证和封板结论。 |
| `docs/05-Database/` 数据库模型参考资料 | 无须修改 | 本轮未改模型、迁移或数据库；参考文件继续保留。 |
| `docs/07-ADR/0001`、`0002`、`0004`、`0006` | 历史保留 | 原 ADR 不覆盖；V1.2 当前语义由新增 ADR-0007 衔接，冲突项列 TBD。 |
