# 服务生命周期 SOP（命令模板，不代表已执行）

每个动作均需负责人明确授权和可信 Docker Context。前置检查失败、项目名不符、环境文件来源不明或数据卷归属不明时停止。

## 本地开发环境（opsai-it）

以下模板依据 `deploy/compose.yaml`，仅适用于经确认的本地开发 Context。均不在本轮执行。

启动：`docker compose --env-file .env --project-name opsai-it --file deploy/compose.yaml up -d db web`

停止：`docker compose --env-file .env --project-name opsai-it --file deploy/compose.yaml stop`

重启：`docker compose --env-file .env --project-name opsai-it --file deploy/compose.yaml restart <approved-service>`

状态检查：`docker compose --env-file .env --project-name opsai-it --file deploy/compose.yaml ps`

这些模板的场景是本地服务控制，前置条件是项目名、Context 和未跟踪 `.env` 来源已核验；影响是 web/数据库可用性变化；授权级别为 L2。预期是只影响指定 Compose 项目；发现项目、Context、卷或环境不匹配立即停止。回滚为保持现场并按独立授权重新启动，不删除卷。

`restart` 只重启已有容器，不等于重建容器，也不保证应用新的 Compose 配置；配置或镜像变化必须另行评估 `up`/重建授权。

## 预启动

场景：只读校验配置；前置：已批准仓库提交、仓库外受控 env、目标项目名；影响：不启动服务；授权：L1；预期：配置校验成功；停止：变量缺失或秘密暴露；回滚：无。

模板：`docker compose --env-file <controlled-env> --project-name opsai-pilot --file deploy/compose.pilot.yaml config --quiet`

## 正常启动

场景：批准的试点启动；前置：镜像、证书、卷和 Context 已核验；影响：创建/启动服务；授权：L2/L3；预期：按依赖顺序启动；停止：健康检查或安全检查失败；回滚：停止新增服务但不删除卷。

模板：`docker compose --env-file <controlled-env> --project-name opsai-pilot --file deploy/compose.pilot.yaml up -d db media-init static-init web caddy`

## 正常停止

场景：维护窗口停止；前置：确认影响和备份状态；影响：入口不可用；授权：L2；预期：服务有序停止；停止：发现非目标项目或卷；回滚：授权后重新启动。

模板：`docker compose --env-file <controlled-env> --project-name opsai-pilot --file deploy/compose.pilot.yaml stop`

## 服务重启

场景：单服务配置或故障恢复；前置：确认依赖、日志和影响；影响：目标服务短暂中断；授权：L2；预期：仅目标服务重建/重启；停止：依赖未健康；回滚：停止变更服务并保留现场。

模板：`docker compose --env-file <controlled-env> --project-name opsai-pilot --file deploy/compose.pilot.yaml restart <approved-service>`

## 启动失败

场景：失败调查；前置：保留日志、禁止清理；影响：不扩大写入；授权：L1；预期：记录阻断原因；停止：不得反复重试或删除卷；回滚：恢复到已批准镜像/配置需另行授权。
