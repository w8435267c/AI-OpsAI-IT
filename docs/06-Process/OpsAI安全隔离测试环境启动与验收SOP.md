# OpsAI 安全隔离测试环境启动与验收 SOP

## 适用边界

仅用于仓库外、当前 Git HEAD 的合成数据验收。不得复制正式工作区的 `.env`、数据库、私有媒体、证书、私钥或认证信息；不得连接现有 Docker、持久 PostgreSQL、18027 或 18180。

## 建立快照

在正式工作区执行（将目录号替换为未占用的新目录）：

```powershell
$root = 'D:\Desktop\OpsAI\AI-OpsAI-IT-fusion-integration-01'
$iso = 'D:\Desktop\OpsAI\isolated-test-environments\task12-verification-XX'
New-Item -ItemType Directory -Path $iso
git -C $root archive --format=zip --output "$iso-source.zip" HEAD
Expand-Archive -LiteralPath "$iso-source.zip" -DestinationPath $iso
```

确认快照没有 `.env`，并记录 `git rev-parse HEAD` 与关键文件 SHA-256。只允许从快照目录运行 Python；用 `manage.py shell` 输出 `apps.__file__`、数据库引擎、数据库路径与快照 `.env` 是否存在，证明导入目标、数据库和媒体均在快照内。

## 隔离配置与数据

在快照的 `config/settings/task12_isolated.py` 建立本地专用 settings：SQLite 位于 `.task12_isolated/task12.sqlite3`，媒体位于 `.task12_isolated/private_media`，缓存为 `LocMemCache`，邮件为内存后端，ClamAV 主机为空、服务台 URL 为空、钉钉不开启，`DEBUG=True` 且仅允许 `127.0.0.1`/`localhost`。该配置不得进入正式仓库。

```powershell
D:\Software\Python313\python.exe -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe manage.py check --settings=config.settings.task12_isolated
.\.venv\Scripts\python.exe manage.py migrate --noinput --settings=config.settings.task12_isolated
.\.venv\Scripts\python.exe manage.py create_dev_users --settings=config.settings.task12_isolated
.\.venv\Scripts\python.exe manage.py seed_demo_data --settings=config.settings.task12_isolated
```

仅建立合成编辑员、审核员、普通员工、空间范围、文章、版本和媒体。创建文章、保存、提交、批准及发布必须调用既有 Service；不要用数据库直接改业务状态。

## 自动化和浏览器验收

```powershell
.\.venv\Scripts\python.exe -m pytest apps/knowledge/tests apps/workflow/tests --tb=short -q
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run --settings=config.settings.task12_isolated
.\.venv\Scripts\ruff.exe check apps/knowledge apps/workflow
```

服务仅绑定本机：

```powershell
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:18012 --settings=config.settings.task12_isolated --noreload
```

用合成编辑员检查管理列表、新建、编辑、自动保存、手工保存、版本历史、恢复和预览；用普通员工检查仅发布版本。分别以 `390x844` 和 `1280x720` 验收并保存截图。任何核心动作出现错误状态、不可编辑或保存失败，记录问题并保持 Task 12 未完成；SQLite 不替代 PostgreSQL 并发证据。

## 停止与清理

停止仅本轮 `runserver` 进程；确认 18012 不再监听。删除前必须先核对绝对路径仅在 `isolated-test-environments\task12-verification-XX` 内；如安全策略阻止清理，保留目录并在报告中记录。不得清理其他工作树、Docker 容器/卷或 `D:\Temp\opsai-yaml-task12-20261128`。
