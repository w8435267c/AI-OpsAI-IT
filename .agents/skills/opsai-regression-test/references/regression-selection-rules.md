# 回归范围选择规则

`plan` 只接受显式 changed-file 列表，并先拒绝绝对路径、`..`、命令样式字符和 malformed path；不通过删除前缀字符掩盖越界：

- `apps/<app>/...`：文件必须存在，或被 Git 明确记录为删除；否则标记 UNKNOWN/BLOCKED。推荐该 App 的相关正式测试，并提示跨模块影响需人工确认。
- `tests/...`：推荐对应测试文件。
- `experiments/wagtail_*`：只推荐对应 B 类 PoC 测试，不得并入正式业务回归。
- 明确 PostgreSQL 标记或文件名：列为 C 类专项，默认 BLOCKED，等待环境与授权。
- 浏览器测试入口：列为 D 类，默认只推荐，不执行。
- `.agents/skills/...`：列为 E 类 Skill 集成验证，必须保留 `.agents` 前缀，不得被归一化为普通业务路径。
- 空列表：不推荐运行。
- 无法识别的路径：返回 UNKNOWN/BLOCKED，不猜测模块或扩大范围。

计划是候选范围，不是执行授权；execute 仍需独立 preflight 和负责人授权。
