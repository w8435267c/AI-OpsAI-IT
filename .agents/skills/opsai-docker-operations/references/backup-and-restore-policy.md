# 备份与恢复策略

依据 `deploy/backup/pg_backup.ps1`、`deploy/backup/pg_restore.ps1`、`docs/06-Process/PILOT-BACKUP-RESTORE-01-SOP.md`。逻辑备份为 PostgreSQL custom dump，输出必须在仓库外受控目录，清单记录 SHA-256；恢复必须使用新的隔离容器、卷和 `opsai_backup_restore_` 前缀数据库，脚本拒绝覆盖已有库。

数据库逻辑备份不包含 `private_media`；媒体必须单独建立可校验、可恢复的备份链。备份、恢复、业务一致性验证、RPO/RTO 目标均需独立负责人授权和实测证据。本轮不运行脚本、不运行 Docker/SQL、不读取备份和凭据，全部运行态结果为 `NOT_TESTED`。
