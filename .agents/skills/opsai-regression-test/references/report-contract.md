# 报告契约

SK-012-R3：外部 `--result-file` 输入为 `FEATURE_DISABLED`，文件打开前停止。外部 JSON 不得成为当前 JUnit/JSON 证据，不得生成 PASS。

R3：解释器、pytest 来源或隔离前置条件无法确认时必须 `BLOCKED`；未运行的统计使用 `NOT_OBTAINED`/`NOT_EXECUTED`，不得以退出码或模型推断替代 JUnit 原始证据。

JSON 根对象必须包含：

`schema_version`, `project_root`, `git_head`, `mode`, `test_scope`, `environment_status`, `authorization_required`, `execution_status`, `executed_commands`, `collected_count`, `passed_count`, `failed_count`, `skipped_count`, `error_count`, `blocking_issues`, `warnings`, `evidence`, `next_actions`。

推荐状态：`PASS`, `FAIL`, `BLOCKED`, `UNKNOWN`, `NOT_TESTED`, `TIMEOUT`, `ERROR`。未执行时数量使用 `NOT_OBTAINED` 或 `NOT_EXECUTED`，不使用零来伪装未运行。

execute 的实际统计必须来自当前运行生成的 JUnit XML。允许的补充状态包括 `NO_TESTS` 和 `COLLECTION_ERROR`；收集错误不是已执行测试失败。数量必须为非负整数或 `NOT_OBTAINED`/`NOT_EXECUTED`，且通过、失败、跳过、错误之和不得超过 collected_count。

`evidence_provenance=actual_junit` 才能支持当前 execute 报告的 PASS。evidence 模式读取外部 JSON 时必须标记为 `validated_external_report`，不能把其声称的 PASS 变成已验证 PASS。

退出码：0 仅表示该模式完成且没有阻断；2 表示安全或授权阻断；3 表示测试失败；4 表示超时；5 表示输入/契约错误；6 表示工具错误。

执行记录必须含固定命令、实际退出码、断言、脚本 SHA256 和证据路径。不得仅根据退出码 0 声称测试通过。
