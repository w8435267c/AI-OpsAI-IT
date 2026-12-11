# 测试资产盘点契约

盘点必须静态读取文件名、配置和文本中的入口，不启动 Django，不收集真实项目测试。

分类：

- A：正式业务测试：`tests/` 与 `apps/*/tests/`，但 PostgreSQL 专项另列 C。
- B：Wagtail PoC：`experiments/wagtail_*`，不等同正式业务能力。
- C：PostgreSQL 专项：文件名、标记或配置明确依赖 PostgreSQL 的测试。
- D：浏览器 E2E：Playwright、Selenium 或浏览器入口；未发现时明确记录未发现。
- E：Skill 集成：`.agents/skills/**` 及仓库外 Skill 验证资产。

每次盘点记录根目录、分支/HEAD（若可安全读取）、配置入口、分类、数量、隔离风险和证据路径。历史报告中的数量不能替代现场盘点。
