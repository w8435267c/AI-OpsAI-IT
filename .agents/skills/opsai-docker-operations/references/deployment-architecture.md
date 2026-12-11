# 部署架构基线

依据：`deploy/compose.yaml`、`deploy/compose.pilot.yaml`、`deploy/Dockerfile`、`deploy/Dockerfile.production`、`deploy/Caddyfile`、`deploy/pilot.env.example`。

- 本地 Compose 项目名为 `opsai-it`，服务为 `db` 和 `web`；PostgreSQL 使用命名卷 `postgres_data`，web 通过 `db:5432` 连接，源码 bind mount 到 `/app`，仅供本地开发。
- 试点 Compose 项目名为 `opsai-pilot`，服务为 `db`、`media-init`、`static-init`、`web`、`caddy`；backend 网络标为 internal，外部入口由 Caddy HTTPS 提供。数据库和 Gunicorn 不发布宿主端口。
- 试点卷为 `pilot_postgres_data`、`pilot_private_media`、`pilot_staticfiles`、`pilot_caddy_data`、`pilot_caddy_config`；web 只挂私有媒体，Caddy 只读挂静态文件、Caddyfile 和 TLS 目录。
- 本地镜像用 `deploy/Dockerfile`；试点镜像用 `deploy/Dockerfile.production`，依赖受控 wheelhouse，不把真实 secret 或证书放入仓库。
- `deploy/Caddyfile` 明确包含 HTTPS、私有媒体拒绝、静态文件和 `web:8000` 反向代理；实际域名和证书仅以受控环境文件提供。
- Wagtail 仅为隔离 PoC/依赖边界，不能据此声称已进入正式 Compose、路由或生产部署。

任何运行态状态、Docker Context、容器、卷内容和镜像标签均须现场另行授权核验；本 Skill 不执行核验命令。
