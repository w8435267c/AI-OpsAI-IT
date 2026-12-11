---
name: opsai-docker-operations
description: OpsAI Docker 部署与运维的只读规划、故障排查、回滚和数据保护门禁；用于审查 compose、Dockerfile、卷、备份及生命周期，不自动执行 Docker 或真实服务操作。
---

# OpsAI Docker 部署与运维

本 Skill 是项目专属的指导能力，不是自动化运行器。依据实际部署源文件进行静态规划；当前仅允许 L0。

## 强制边界

- L0：读取规则、compose、Dockerfile、示例配置和 SOP，输出计划与门禁。
- L1：只读运行态诊断，须另行明确授权。
- L2：服务启动、停止、重启，须另行授权。
- L3：构建、更新、迁移和发布，须另行授权。
- L4：数据库、备份、恢复、卷和数据操作，须另行授权。
- L5：删除卷、清理资源、覆盖数据库、生产变更等高风险操作默认禁止。

本轮 Skill 建设只执行仓库外静态构建和验证；不得运行 `docker`、`docker compose`、Django、SQL、迁移、容器或生产服务。不得读取真实 `.env`、凭据、数据库备份或运行时状态。命令只作为带前置条件、影响、授权级别、预期结果、停止条件和回滚的模板。真实数据库迁移属于独立 L4 授权，不能由普通镜像更新授权覆盖。

## 工作流

1. 读取 `AGENTS.md`、项目状态与当前任务，核对路径、分支、HEAD、工作区和授权。
2. 只读检查 `deploy/compose.yaml`、`deploy/compose.pilot.yaml`、`deploy/Dockerfile`、`deploy/Dockerfile.production`、`deploy/Caddyfile`、`.env.example`、`deploy/pilot.env.example`、`deploy/backup/` 和部署 SOP。
3. 区分本地开发与内网试点：本地为 `opsai-it` 的 `db/web`；试点为 `opsai-pilot`，含 `db/media-init/static-init/web/caddy`，Wagtail PoC 不属于正式部署链。
4. 先输出静态风险和待授权动作，再提供生命周期、故障、镜像、卷及备份恢复方案；本地 `deploy/compose.yaml` 的 `opsai-it` 启停和状态检查只作为命令模板。
5. 变更记录必须包含实际文件、授权级别、验收证据与回滚；不把模板命令或历史报告写成已执行事实。

## 参考文件

按需读取：`references/deployment-architecture.md`、`service-lifecycle-sop.md`、`container-troubleshooting.md`、`image-update-and-rollback.md`、`volume-and-data-protection.md`、`backup-and-restore-policy.md`、`operations-acceptance-checklist.md`。

如果项目身份、Compose 文件、环境来源、数据卷归属、当前任务或变更授权无法确认，Fail-Closed 停止并报告；不得自行选择项目、容器、卷或数据库。
