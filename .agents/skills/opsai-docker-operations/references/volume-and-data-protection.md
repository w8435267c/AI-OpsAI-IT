# 卷与数据保护

禁止自动执行 `docker compose down -v`、`docker volume rm`、`docker volume prune`、`docker system prune`、Docker Desktop factory reset、删除数据库目录或覆盖已有数据库。容器不存在不代表卷无用。

先确认 Compose 项目、卷名、业务归属、备份状态、恢复目标和负责人授权。试点 PostgreSQL、private media、staticfiles、Caddy data/config 的生命周期不同，不能混用。任何链接、宿主路径、重解析点或未知挂载均需停止核验。

数据操作属于 L4；本 Skill 仅输出保护和回滚计划，不连接数据库、不读取卷内容、不执行清理。
