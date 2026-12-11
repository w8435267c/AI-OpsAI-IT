# 测试隔离策略

R3：preflight 只做静态检查，不探测解释器或 pytest，不创建运行目录；仅授权的合成 execute 可创建全新运行目录并验证解释器及 pytest 来源。

执行前必须确认：

1. 程序在固定验证根目录下创建本轮唯一的新运行目录；已有目录、已有测试文件、已有 evidence 文件和链接/重解析点一律拒绝。
2. 不继承真实项目 `pytest.ini`、`pyproject.toml`、`conftest.py`、Django settings 或环境变量；运行目录使用固定 pytest.ini、固定测试源和 `--noconftest`。
3. 设置 `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`，清理 `PYTEST_ADDOPTS`、`PYTHONPATH`、Django/数据库业务变量；解释器必须在固定白名单且实际导入 pytest 成功。
4. 解释器只运行固定 argv，使用 `-B`、有限超时和 JUnit XML；不允许真实项目测试。
5. 不访问 Docker、数据库、网络业务服务、真实媒体、日志或缓存；这些环境变量和 pytest 参数不能宣称为 OS 级沙箱。
6. 负责人授权和安全前置条件分别验证；`--owner-authorized` 只是声明，历史结果不构成授权。

无法证明隔离时返回 BLOCKED/NOT_TESTED。超时必须停止子进程并报告 TIMEOUT，不能自动重试或改判通过。
