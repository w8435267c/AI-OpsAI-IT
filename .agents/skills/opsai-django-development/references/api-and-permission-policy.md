# API 与权限政策（现场来源）

服务端权限来源为 `AGENTS.md` 第 4、6、11 节，`docs/07-ADR/0001-内容受众语义与权限边界.md`，以及实际实现 `apps/accounts/authorization.py`、`apps/accounts/portal.py`、`apps/accounts/roles.py`、`apps/knowledge/readers.py`、`apps/knowledge/manage_readers.py`、`apps/search/readers.py` 和 `apps/workflow/services.py`。

系统操作角色以实际 V1.2 规则为准：普通用户、普通管理员、超级管理员；内容受众仍由 `UserGroup` 和文章受众策略控制，不能把 Django `Group`、`is_staff` 或前端入口当作内容授权。员工端与管理端路由分别见 `config/urls.py`、`apps/knowledge/urls.py`、`apps/knowledge/manage_urls.py` 和 `apps/workflow/urls.py`。

权限采用拒绝优先。直接 URL、草稿/未发布内容、附件、错误响应和敏感日志都需要服务端检查；按钮隐藏不能替代权限校验。发现 V1.2 与历史角色/审核实现冲突时标记 `CONFLICT` 或 `UNKNOWN`，不得静默沿用旧语义。
