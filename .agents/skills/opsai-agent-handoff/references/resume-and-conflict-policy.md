# 恢复与冲突策略

发现路径、分支、HEAD、任务、文件、授权或测试证据不一致时，保留现场并报告冲突双方、影响和证据。禁止自行 stash、restore、reset、clean、merge、rebase、删除或覆盖。

只有负责人确认且当前任务授权仍有效时，才能继续；未知修改、多个当前任务、历史状态与现场冲突、缺少安全前置条件均应 BLOCKED 或 WAITING_FOR_USER。
