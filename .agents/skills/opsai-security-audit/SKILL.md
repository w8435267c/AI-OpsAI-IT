---
name: opsai-security-audit
description: OpsAI 项目只读、Fail-Closed 静态安全审计与安全发布门禁报告。用于审查明确授权的项目文件、变更范围、身份/权限、配置、依赖和发布安全；不执行代码、不联网、不读取凭据、不自动修复。
---

# OpsAI 项目安全审计

## SK-012-R3 content-scan boundary

本版本默认禁用项目文件内容扫描。未提供明确批准的文件清单时返回 `PLANNING_ONLY`；提供清单时仅进行路径、链接、类型、大小和受保护目录校验，并返回 `FEATURE_DISABLED`。不读取文件内容、不计算内容哈希、不生成静态漏洞发现。`diff-review` 仅保留人工审查规划，`release_security_status` 始终为 `NOT_APPROVED`。

## R2 scanning boundary

Without an explicit approved file list, every mode is `PLANNING_ONLY`: no project file content is read and no content hash is calculated. With a file list, only those normalized, non-link, in-bound files are eligible. `.git`, `.venv`, `venv`, `node_modules`, `__pycache__`, secret-bearing names, credentials, `.env`, databases, media, and business data remain excluded. `diff-review` reports static signals only; it never approves a release.

只对明确授权的项目文件做只读、Fail-Closed 静态审计和安全问题报告。不得执行被审计代码，不得启动 Django、pytest、Ruff、Docker、数据库、网络或外部扫描器，不得自动修复，不得修改任务状态或发布审批。

支持 `inspect`、`diff-review`、`permission-check`、`configuration-review`、`dependency-review`、`release-audit`。输入路径必须属于固定可信项目边界；缺少项目身份、路径可信性、文件类型或授权范围时停止并报告 BLOCKED/UNKNOWN。真实 `.env`、凭据、私钥、数据库和业务数据不读取；疑似秘密文件只记录跳过原因。

静态关键词只是 `STATIC_SIGNAL`，不能直接证明漏洞；需要人工或动态证据的结论使用 `REVIEW_REQUIRED` 或 `NOT_VERIFIED`。所有发现包含 finding_id、category、severity、confidence、verification_status、file_path、line_number、rule_id、evidence_summary、affected_scope、remediation_suggestion、authorization_required。`release-audit` 缺少动态安全证据时不得批准生产发布。

详细规则见 `references/`；执行入口为 `scripts/security_audit.py`。仅输出脱敏结构化结果，不输出原始敏感片段。
