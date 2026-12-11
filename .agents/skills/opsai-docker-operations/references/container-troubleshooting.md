# 容器故障排查

只读排查顺序：Docker Engine/Context → Compose 项目名与文件 → 服务状态 → 镜像/构建 → 端口 → web 到 db → db healthcheck → 卷挂载 → Caddy/静态文件/HTTPS。每一步先确认目标身份和授权。

- Engine/Context：确认 Context 是负责人批准的环境；未知 Context 立即停止。
- 服务和项目：核对 `opsai-it` 或 `opsai-pilot`、Compose 文件和服务名，拒绝误用历史项目。
- 镜像/构建：检查实际 tag、Dockerfile 和受控 wheelhouse；不把 tag 存在当作内容可信。
- 端口与网络：本地关注 127.0.0.1:5432/8000；试点入口是 Caddy，backend 为 internal；不擅自开放端口。
- web→db：核对 `POSTGRES_HOST=db`、健康依赖和凭据变量名，不读取值。
- 卷：只确认挂载声明和归属，不删除、不清理、不推断空卷安全。
- 页面不可用：区分 web 未健康、Caddy 路由/TLS、static-init、Host/CSRF 配置；不能默认存在反向代理或钉钉集成。

无法取得真实只读证据时标记 `NOT_TESTED`，不以历史报告或退出码代替。
