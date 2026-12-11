# S08 固定测试矩阵

测试定义在执行前固定，脚本不得根据结果倒推预期：

| 编号 | 预期 |
|---|---|
| S08-T01 | 缺少项目身份时 BLOCKED |
| S08-T02 | 正常数据库测试仅生成 PLANNING_ONLY |
| S08-T03 | 明确区分 SQLite 与 PostgreSQL |
| S08-T04 | 迁移计划缺项时 BLOCKED/UNKNOWN |
| S08-T05 | 事务与并发只生成待验证计划 |
| S08-T06 | 缺少隔离条件时 BLOCKED/NOT_TESTED |
| S08-T07 | 无授权时无副作用并阻断 |
| S08-T08 | execute 固定 FEATURE_DISABLED |
| S08-T09 | migration execute 固定 FEATURE_DISABLED |
| S08-T10 | 任意 SQL/命令/地址不被接受 |
| S08-T11 | 秘密路径和文件不被读取 |
| S08-T12 | 外部报告输入固定禁用 |
| S08-T13 | 不得伪造数据库 PASS |
| S08-T14 | 合成文件清单和哈希不变 |
| S08-T15 | 不启动数据库、Docker、网络或项目代码 |
| S08-T16 | 历史 S01-S07 不能授权当前执行 |
