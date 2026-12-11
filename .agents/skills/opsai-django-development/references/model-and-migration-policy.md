# 模型与迁移政策（现场来源）

运行时模型主要位于 `apps/accounts/models.py`、`apps/knowledge/models.py`、`apps/workflow/models.py` 和 `apps/audit/models.py`；迁移位于各 App 的 `migrations/`。评估字段语义、主键、外键、唯一约束、CHECK、索引、生命周期、既有数据兼容、迁移顺序、锁风险、回滚和数据保护。

验收必须区分：迁移需求分析、迁移文件生成、静态迁移检查、实际数据库迁移、数据恢复/回滚。没有负责人明确授权时只提供计划，不运行 `makemigrations`、`migrate`、SQL 或真实 PostgreSQL；不读取 `.env`。SQLite 结果不能替代 PostgreSQL 证据。

正式知识和业务数据不得硬删除；必须保留 `ArticleVersion`、`ReviewRecord` 及历史审计链，除非新的正式决策明确批准迁移和回滚方案。
