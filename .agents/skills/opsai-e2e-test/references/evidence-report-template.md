# 证据报告契约

报告必须包含 `schema_version`、`provenance`、`execution_status`、`case_id`、`observed`、`expected`、`evidence`、`blocking_issues` 和 `next_actions`。`provenance=SYNTHETIC` 不能声明真实执行 PASS；未执行使用 `NOT_TESTED`，缺前置使用 `BLOCKED`，矛盾输入拒绝。

SK-012-R2：`--synthetic-report` 外部文件输入已禁用。提供该参数必须在打开文件前返回 `BLOCKED`，不得读取、解析、回显或依据外部 JSON 生成 PASS。固定合成案例仍可用于静态契约验证；真实浏览器和业务 E2E 保持 `NOT_TESTED`。
