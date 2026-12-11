# 项目架构来源与适用范围

来源优先级：根目录 `AGENTS.md` 第 2～7 节；当前有效 PRD `docs/02-PRD/产品需求文档PRD-V1.2-双端简化版.md`；架构说明 `docs/04-Architecture/Django项目模块目录结构.md` 和 `docs/04-Architecture/系统架构与API接口清单.md`；运行时实现位于 `config/`、`apps/`、`templates/` 和 `static/`。若这些来源冲突，停止相关实施并报告。

正式项目采用 Python 3.13、Django 5.2 LTS、PostgreSQL、Django Templates 和 Docker Compose 的模块化单体。当前正式前端资产由 `templates/`、`static/css/opsai.css` 和 `static/js/` 构成；Bootstrap/HTMX 是否使用以当前有效 AGENTS.md 和实际文件为准，不凭历史架构文档推断已接入。

职责边界以 `AGENTS.md` 第 4 节为准：`accounts` 身份与组织，`knowledge` 知识与版本审核，`search` 服务端检索，`workflow` 状态事务与 Outbox，`dingtalk` 集成，`service_desk` 服务入口，`audit` 敏感操作审计。正式 Wagtail 接入尚未确认；`experiments/wagtail_*` 及历史 SQLite/URL 证据不能当作正式能力。
