# Service 与事务政策

View 只负责 HTTP 边界；Service 负责状态变更、事务、幂等、权限前置和审计/Outbox 一致性；Selector 负责复杂读取。发布、审核、授权和多表写入必须明确事务边界、重复请求处理、并发冲突和失败恢复。

核心流程不得依赖 Signal。没有真实并发或 PostgreSQL 证据时，标记 `NOT_TESTED`，不要把 `atomic()` 单独描述为并发安全。
