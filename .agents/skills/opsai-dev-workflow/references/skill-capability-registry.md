# S01-S11 能力注册表

| 编号 | Skill | 安装/指导能力 | 已验证执行能力 | 禁用/限制 | 授权与依赖 |
|---|---|---|---|---|---|
| S01 | opsai-project-doctor | 人工监督只读健康检查 | 静态/合成证据 | Git状态识别遗留限制 | S02前置；只读 |
| S02 | opsai-task-planner | 人工监督任务规划 | 静态规划 | 不授予实施权、历史证据有时效 | 依赖S01 |
| S03 | opsai-django-development | Django后端指导 | 动态开发未完整验证 | 不替代授权 | 依赖S01/S02 |
| S04 | opsai-frontend-development | 前端指导 | 浏览器/动态开发未验证 | 不自动改页面 | 依赖S01/S02 |
| S05 | opsai-regression-test | 测试规划/静态前置 | 合成能力受固定HEAD和环境限制 | 真实业务pytest、外部证据禁用 | 需独立测试授权 |
| S06 | opsai-e2e-test | E2E规划 | 动态浏览器未验证 | 真实浏览器、外部证据禁用 | 需独立浏览器授权 |
| S07 | opsai-security-audit | 安全规划/元数据边界 | 静态审计 | 自动内容扫描禁用 | 不批准生产 |
| S08 | opsai-postgresql-test | DB测试规划 | 静态/合成规划 | 真实DB、迁移、外部证据禁用 | 需独立DB授权 |
| S09 | opsai-docker-operations | 运维指导 | 静态文档 | 当前L0；真实Docker禁用 | 需L1-L5独立授权 |
| S10 | opsai-agent-handoff | 交接/恢复指导 | 模板/静态 | 不继承授权、不迁移 | 与S01/S02协作 |
| S11 | opsai-release-acceptance | 发布验收指导 | 静态门禁 | 不自动批准/发布 | 与S09协作 |

来源：各正式 `.agents/skills/opsai-*/SKILL.md`、对应 references、阶段验收记录；动态状态不足时采用更保守范围。安装不等于全部能力验收通过。
