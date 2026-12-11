# 发现报告契约

顶层必须包含 `schema_version`、`project_root`、`git_head`、`mode`、`audit_scope`、`scanned_files`、`skipped_files`、`findings`、`blocking_issues`、`limitations`、`audit_status`、`release_security_status`、`next_actions`。发现只输出脱敏摘要和位置，不输出原始代码或敏感值。

SK-012-R3：内容扫描已禁用。无文件清单时使用 `PLANNING_ONLY`；有文件清单时仅记录受保护范围校验结果并使用 `FEATURE_DISABLED`，`scanned_files` 和内容哈希必须为空，不得输出静态发现或发布批准。

R2：未提供明确批准的文件清单时，`audit_status=PLANNING_ONLY`，不得读取文件内容或计算内容哈希。提供清单后，`scanned_files` 必须逐项对应实际读取轨迹；静态命中使用 `STATIC_SIGNAL`，不能解释为已确认漏洞或发布批准。
