# V1.2 适配补充页（置于原《第一阶段实施任务书》之前）

- 适配文件：第一阶段实施任务书_OpsAI项目 V1.1 适配 PRD V1.2
- 原始文件：C:\Users\Administrator\Downloads\第一阶段实施任务书_OpsAI项目.md
- 原件 SHA-256：F39FCCFE86709218A17579CCC3EF9A02EF0566274BA87D7BC54794D238CC2090
- 适配日期：2026-12-05
- 当前项目路径：D:\Desktop\OpsAI\AI-OpsAI-IT-fusion-integration-01
- 当前分支：fusion/wagtail-poc
- 当前参考 HEAD：425e6f1df215254f514b454e1845f7c23997f783
- 当前产品需求基线：docs/02-PRD/产品需求文档PRD-V1.2-双端简化版.md
- 适配状态：仅生成新版任务书，不修改原始文件，不启动 V12-01，不执行业务代码改造。

## 适配范围

以下原文完整保留在本文件后半部分，H01～H10 编号、顺序、AI 接力目标、人工接力优先和冷启动验收机制均保持不变。本补充页只增加 V1.2 当前需求基线与验收口径，不重写原有阶段任务。

## V1.2 当前产品基线

1. 仅保留管理端和普通用户端。
2. 当前目标业务角色仅为超级管理员、普通管理员、普通用户；旧编辑员、审核员、知识库管理员、系统集成管理员仅作为历史、兼容映射或职责说明存在。
3. 授权管理员可以直接发布本人创建或编辑的知识；强制审核、非作者审核和审核批准不再是新版直接发布前置。
4. 历史审核记录、旧 IN_REVIEW/REJECTED 状态、版本链、复审、有效期、紧急下架、受众拒绝优先和附件安全规则继续保留。
5. 可选质量检查、旧角色迁移、旧待审核数据策略、旧 API 兼容周期、定时发布限制等继续标记 TBD，并关联 V12-01、V12-02、V12-05、V12-09、V12-10。

## 冷启动验收补充

新 AI 在执行 H01 前必须能够仅依据本文件、V1.2 PRD 和项目接力资料回答：

- 当前唯一有效需求基线是 V1.2，而 V1.1A/V1.1B 原件是历史参考；
- 当前代码可能仍保留旧角色和审核实现，文档更新不等于代码完成；
- 当前唯一授权任务是本轮文档收尾，V12-01～V12-12 均未获业务实施授权；
- V12-01 开始前需要负责人单独授权，权限矩阵不是开始前置，最终验收需要负责人批准；
- YAML 必须通过安全解析、重复键、ID、依赖、循环和状态校验；
- 不得修改原始任务书、三个已有业务代码文件、测试、数据库、迁移、Docker 或 .env。

冷启动验收必须把“需求理解正确”和“当前实现事实”分开记录；不得将 Wagtail PoC、历史测试或旧审核证据写成 V1.2 正式能力。

---

# 第一阶段实施任务书（OpsAI 项目）

**文档版本：** V1.0
**项目：** OpsAI / AI-OpsAI-IT-wagtail-poc
**实施阶段：** AI 项目接力机制第一阶段——项目长期记忆标准化
**目标：** 让 Codex、Qoder CN、Claude Code 等新的 AI Agent 在不依赖原聊天记录的情况下，能够快速理解 OpsAI 项目现状并继续工作。
**本阶段原则：** 先标准化项目记忆，再做自动交接；先人工接力，再做 AI-Orchestrator。

---

## 1. 当前项目参考基线

> 本节是编写任务书时掌握的参考状态。**T01 必须以本机仓库现场检查结果重新确认，若有差异，以 Git、实际代码和测试结果为准。**

### 1.1 项目位置

```text
D:\Desktop\OpsAI\AI-OpsAI-IT-wagtail-poc
```

### 1.2 当前开发主线

```text
分支：fusion/wagtail-poc
```

当前仍处于 **OpsAI 与 Wagtail 融合开发阶段**，不应误认为已经全部合并到 `main` 或全部完成生产化接入。

### 1.3 最近已知 Git 基线

最近一次已知双端同步结果：

```text
HEAD:
fc2e5fa905071090bc5c90b6363d400e94ba824b

提交：
feat(fusion): 增加员工正式知识详情展示与访问校验
```

最近已知 GitHub、Gitee 与本地 HEAD 已同步到同一哈希。

> T01 必须重新执行 Git 检查，确认该信息是否仍是最新状态。

### 1.4 最近已知业务进展

已知最近完成内容包括：

- Wagtail 融合 PoC 已持续推进；
- F01～F07 已形成较完整的融合基础；
- F07C 已验证“导入 → 重新审核 → 发布 → 员工受众读取”链路；
- F08 已推进正文转换、审核发布及员工正式读取相关能力；
- F08D-1 已增加员工正式知识详情路由、访问校验、缓存控制及 HTML 转义；
- 当前项目已有较多自动化测试作为回归保护；
- GitHub / Gitee 双远端已作为项目版本保存方式。

同时仍要注意：

- Wagtail 融合成果并非所有模块都已完成生产化页面接入；
- “测试已完成”不能自动等于“正式业务入口已全部完成”；
- 后续任务状态必须由代码、Git 和测试重新核验，不能只依据历史聊天；
- `.env`、SECRET_KEY、数据库密码、API Key、Token 等不得进入接力文档或 Git。

### 1.5 已有规则基础

项目已有 `AGENTS.md`，并已有较严格的开发及 Git 规则。

第一阶段**不得用新模板覆盖现有 AGENTS.md**。

应采用：

```text
读取现有 AGENTS.md
        ↓
保留原有安全/开发/Git规则
        ↓
只补充“AI 接力机制”缺失规则
```

已知现有 Git 规则包括：

- 提交信息应说明更新内容、验证结果、影响与回滚；
- 推送前检查提交；
- 双端推送后核对 GitHub、Gitee、本地 HEAD；
- 不能在没有验证的情况下声称同步成功。

---

# 2. 第一阶段目标

本阶段不开发 AI-Orchestrator。

本阶段不实现 Codex → Qoder 自动切换。

本阶段不自动判断模型额度。

本阶段只完成：

```text
项目基本信息标准化
        ↓
项目规则标准化
        ↓
项目当前状态标准化
        ↓
任务池标准化
        ↓
当前任务标准化
        ↓
AI 交接格式标准化
        ↓
新 AI 冷启动验收
```

第一阶段完成后，应做到：

> 新开的 Qoder CN / Codex / Claude Code 会话，只读取项目仓库中的标准文件，就能够说明 OpsAI 是什么、做到哪里、当前任务是什么、哪些功能已完成、哪些仍未完成、下一步应该做什么。

---

# 3. 第一阶段明确不做的内容

本阶段禁止借机扩大范围。

暂不实施：

- 自动 Agent 调度；
- 自动检测 Codex 额度；
- 自动启动 Qoder；
- 自动调用多个模型；
- 自动 Merge 到 `main`；
- 自动部署生产；
- 自动执行数据库破坏性操作；
- 自动上传敏感配置；
- 同步 Codex / Qoder / ChatGPT 的完整聊天记录；
- 重构与 AI 接力机制无关的 OpsAI 业务代码；
- 为了整理文档而修改已经稳定的业务逻辑。

---

# 4. 第一阶段任务总览

| 任务 | 内容 | 主要产物 | 是否建议独立 Commit |
|---|---|---|---|
| OPS-H01 | 重新核验项目真实基线 | 基线检查记录 | 是/按实际情况 |
| OPS-H02 | 建立 AI 接力目录骨架 | `tasks/`、`.ai/` 等 | 是 |
| OPS-H03 | 建立 `docs/PROJECT.md` | 项目身份证 | 是 |
| OPS-H04 | 升级现有 `AGENTS.md` | 统一 AI 工作规则 | 是 |
| OPS-H05 | 建立 `docs/PROJECT_STATE.md` | 项目状态快照 | 是 |
| OPS-H06 | 建立 `tasks/TASKS.yaml` | 统一任务池 | 是 |
| OPS-H07 | 建立 `tasks/CURRENT_TASK.md` | 当前唯一任务 | 是 |
| OPS-H08 | 建立 `docs/HANDOFF.md` | AI 交接单 | 是 |
| OPS-H09 | 一致性与安全检查 | 修正接力元数据 | 视情况 |
| OPS-H10 | Qoder/Codex 冷启动验收 | `phase1-acceptance.md` | 是 |

执行原则：

> **严格按 H01 → H10 顺序进行。一次只做一个任务。**

---

# 5. OPS-H01：重新核验项目真实基线

## 5.1 任务目标

在增加 AI 接力文件之前，重新确认 OpsAI 当前真实状态。

本任务只检查，不开发业务功能。

## 5.2 工作目录

```powershell
Set-Location "D:\Desktop\OpsAI\AI-OpsAI-IT-wagtail-poc"
```

## 5.3 必须执行

```powershell
git status
git branch --show-current
git log --oneline -15
git remote -v
git rev-parse HEAD
```

如项目当前可以运行测试，再根据现有 `AGENTS.md` 和 README 执行项目已经规定的最小安全验证。

不要自行发明新的测试入口替代现有规则。

## 5.4 必须核验

确认：

- 当前目录确实是最新融合项目；
- 当前分支；
- 当前 HEAD；
- 工作区是否干净；
- 是否存在未跟踪文件；
- 是否有未提交业务修改；
- GitHub remote；
- Gitee remote；
- 最近 15 个 Commit；
- F08D-1 是否已经存在于当前 HEAD 历史；
- 当前本地是否领先/落后远端；
- 当前是否适合开始接力机制改造。

## 5.5 给 Codex / Qoder 的执行指令

```text
你现在执行《第一阶段实施任务书（OpsAI项目）》OPS-H01：项目真实基线核验。

项目路径：
D:\Desktop\OpsAI\AI-OpsAI-IT-wagtail-poc

本任务只检查，不修改业务代码。

请严格执行：

1. 阅读当前根目录 AGENTS.md。
2. 执行 git status。
3. 执行 git branch --show-current。
4. 执行 git rev-parse HEAD。
5. 执行 git log --oneline -15。
6. 执行 git remote -v。
7. 检查当前工作区是否有 modified / untracked / deleted。
8. 检查当前 HEAD 是否已经包含最近完成的 F08D-1 员工正式知识详情相关提交。
9. 按现有项目规则检查 GitHub / Gitee / 本地同步状态。
10. 如果项目现有规则要求测试或检查命令，只执行现有规则规定的安全验证。

参考历史基线：
分支曾为 fusion/wagtail-poc；
已知一次最新同步 HEAD 曾为 fc2e5fa905071090bc5c90b6363d400e94ba824b。
该信息仅用于对照，不能直接当作当前事实。

禁止：
- 修改业务代码
- 删除文件
- 更新依赖
- 创建迁移
- 修改数据库数据
- 重构
- 自动 Merge 到 main
- 暴露 .env、密码、SECRET_KEY、API Key、Token

完成后只汇报：
1. 当前目录
2. 当前分支
3. 当前 HEAD
4. 工作区状态
5. 最近 15 条提交摘要
6. 双远端状态
7. 当前测试/检查结果（如执行）
8. 与参考基线是否一致
9. 是否适合进入 OPS-H02
10. 发现的风险

不要开始 OPS-H02。
```

## 5.6 验收标准

必须能明确回答：

```text
[ ] 当前项目路径正确
[ ] 当前分支明确
[ ] 当前 HEAD 明确
[ ] 工作区状态明确
[ ] 未提交修改来源明确
[ ] GitHub remote 明确
[ ] Gitee remote 明确
[ ] 当前融合进度有 Git 证据
[ ] 没有泄露敏感配置
[ ] 可以明确判断是否进入 H02
```

## 5.7 Commit

如果本任务没有产生文件变化：

```text
不需要为了制造 Commit 而修改文件。
```

如果需要记录基线，可建立：

```text
.ai/reports/phase1-baseline.md
```

建议 Commit：

```text
docs(ai-handoff): record OpsAI phase 1 baseline
```

---

# 6. OPS-H02：建立 AI 接力目录骨架

## 6.1 任务目标

在不破坏现有目录的前提下，增加 AI 接力机制所需结构。

## 6.2 注意

OpsAI 当前仓库已经存在：

- `docs/`
- `scripts/`
- README / AGENTS 等现有内容

因此：

> **不得重新创建或覆盖已有目录内容。**

只补缺失目录。

## 6.3 目标结构

```text
AI-OpsAI-IT-wagtail-poc/
│
├─ AGENTS.md
│
├─ docs/
│
├─ tasks/
│  ├─ completed/
│  └─ blocked/
│
├─ scripts/
│
├─ .ai/
│  ├─ runs/
│  └─ reports/
│
├─ outputs/
│
└─ 原项目文件……
```

空目录可使用 `.gitkeep`。

## 6.4 执行指令

```text
执行 OPS-H02：为当前 OpsAI 融合仓库建立 AI 接力目录骨架。

先检查现有目录。

只创建当前缺失的：

tasks/
tasks/completed/
tasks/blocked/
.ai/
.ai/runs/
.ai/reports/
outputs/

docs/ 和 scripts/ 如果已经存在，必须保留，禁止覆盖、移动或清空。

如果需要让空目录进入 Git，可添加 .gitkeep。

禁止修改：
- Python/Django/Wagtail 业务代码
- Docker 配置
- 数据库
- migrations
- .env
- 现有 AGENTS.md
- PRD
- 测试代码

完成后：
1. 输出新增目录和文件。
2. 执行 git status。
3. 执行 git diff --stat。
4. 明确确认没有修改业务代码。
5. 不开始下一任务。
```

## 6.5 验收标准

```text
[ ] tasks/ 存在
[ ] tasks/completed/ 存在
[ ] tasks/blocked/ 存在
[ ] .ai/runs/ 存在
[ ] .ai/reports/ 存在
[ ] outputs/ 存在
[ ] 已有 docs/ 未被覆盖
[ ] 已有 scripts/ 未被覆盖
[ ] 业务代码零改动
```

## 6.6 建议 Commit

```text
chore(ai-handoff): add OpsAI handoff directory structure
```

---

# 7. OPS-H03：建立 docs/PROJECT.md

## 7.1 任务目标

将 OpsAI 项目的长期稳定信息从历史聊天和负责人记忆中沉淀到仓库。

## 7.2 信息来源优先级

AI 必须优先读取：

1. 当前 PRD V1.1A；
2. README；
3. 当前代码结构；
4. Wagtail 融合相关文档；
5. Git 历史；
6. 当前 `AGENTS.md`。

不得凭聊天印象自行重写项目目标。

## 7.3 PROJECT.md 至少写明

- 项目正式名称；
- 项目背景；
- 目标用户；
- 当前业务目标；
- 当前技术路线；
- Django / Wagtail 融合定位；
- 当前开发仓库和分支；
- 当前阶段；
- 主要模块；
- 本阶段明确不做什么；
- 当前部署/开发方式的高层说明；
- PRD 基线；
- 重要里程碑；
- 生产化与 PoC 的边界。

## 7.4 特别要求

必须明确区分：

```text
已正式接入
vs
隔离实验/PoC
vs
已有测试但无正式页面
vs
规划中
```

不得把实验能力描述成已经完整上线。

## 7.5 执行指令

```text
执行 OPS-H03：建立 docs/PROJECT.md。

这是 OpsAI 项目的长期“项目身份证”。

必须先读取：
- 根目录 AGENTS.md
- 当前 README
- PRD V1.1A
- 当前融合项目目录
- 与 Wagtail 融合相关的现有文档
- git log --oneline -30

请基于仓库真实证据生成 docs/PROJECT.md。

至少包含：
1. 项目名称
2. 项目背景
3. 目标用户
4. 项目目标
5. 当前范围
6. 当前明确不做
7. 当前技术架构
8. Django 与 Wagtail 的关系
9. 当前项目路径
10. 当前主要分支
11. PRD 基线
12. 当前阶段
13. 主要模块
14. 主要里程碑
15. PoC / 正式能力边界
16. 重要安全约束

要求：
- 不修改业务代码
- 不改变 PRD
- 不把计划写成已完成
- 不把自动化测试成果等同于已经存在正式 UI
- 无法确认的信息标记“待确认”
- 不写入密码、密钥、Token、数据库密码或 SECRET_KEY

完成后列出：
A. 使用了哪些证据
B. 哪些信息仍待确认
C. git status
D. 建议 commit message

不要开始 OPS-H04。
```

## 7.6 验收标准

新 AI 只读 `PROJECT.md` 后，应该能正确解释：

- OpsAI 解决什么问题；
- 为什么引入 Wagtail；
- 当前是融合开发而不是一个全新项目；
- 哪些属于当前范围；
- 哪些能力仍未生产化。

## 7.7 建议 Commit

```text
docs(ai-handoff): add OpsAI project overview
```

---

# 8. OPS-H04：升级现有 AGENTS.md

## 8.1 任务目标

不是重新创建 AGENTS.md。

而是：

> 在现有规则基础上加入“AI 接力协议”。

## 8.2 必须保留

现有 AGENTS.md 中与以下内容有关的规则必须保留：

- 安全；
- 禁止破坏性操作；
- PRD 保护；
- Git 提交规范；
- 测试要求；
- 推送要求；
- 双远端同步要求；
- 回滚说明；
- 当前项目特定开发规则。

## 8.3 新增接力规则

至少补充：

```text
开工必读顺序
CURRENT_TASK 单任务范围
不得重复实现已完成功能
PROJECT_STATE 更新规则
TASKS.yaml 更新规则
HANDOFF 更新规则
Agent 更换规则
无法继续时如何收尾
“代码 + Git + 测试 + 文档”四方核验原则
聊天记录最低事实优先级
```

## 8.4 执行指令

```text
执行 OPS-H04：升级当前根目录 AGENTS.md，使其支持 AI 项目接力。

重要：
当前仓库已经存在 AGENTS.md。
禁止删除并重写整个文件。
必须先完整读取现有 AGENTS.md，并保留当前全部有效的：
- 安全约束
- PRD 保护
- Git 规则
- 测试规则
- 提交规则
- 双远端推送/核验规则
- 回滚规则
- 项目特有规则

只在现有规则基础上补充 AI 接力章节。

新增章节至少规定：

1. 新 Agent 开工前读取顺序：
   AGENTS.md
   docs/PROJECT.md
   docs/PROJECT_STATE.md
   docs/HANDOFF.md
   tasks/TASKS.yaml
   tasks/CURRENT_TASK.md

2. 当前 Agent 只允许处理 CURRENT_TASK.md 定义的范围。

3. 发现额外问题只能记录，不得未经批准扩大修改范围。

4. 不得仅根据聊天记录判断项目状态。

5. 真实状态优先参考：
   实际代码/成果
   自动验证
   Git
   TASKS.yaml
   PROJECT_STATE.md
   HANDOFF.md
   聊天记录

6. 任务只有在验收标准、测试/验证、状态更新和版本保存全部完成后才能标记 DONE。

7. Agent 无法继续、额度耗尽、主动换工具或会话结束时，必须进入 HANDOFF 流程。

8. 禁止把任何真实 .env、密码、数据库口令、API Key、Token 写入接力文档。

完成后必须：
- 给出 AGENTS.md diff 摘要
- 说明保留了哪些原规则
- 说明新增了哪些接力规则
- 检查是否存在规则冲突
- 不修改业务代码

不要开始 OPS-H05。
```

## 8.5 验收标准

```text
[ ] 原 AGENTS.md 安全规则仍存在
[ ] 原 Git 规则仍存在
[ ] 原测试/验证规则仍存在
[ ] 新 Agent 开工顺序明确
[ ] 当前任务范围明确
[ ] DONE 条件明确
[ ] HANDOFF 条件明确
[ ] 敏感信息规则明确
```

## 8.6 建议 Commit

```text
docs(ai-handoff): extend OpsAI agent rules for project handoff
```

---

# 9. OPS-H05：建立 docs/PROJECT_STATE.md

## 9.1 任务目标

建立 OpsAI 的“当前实时状态”。

PROJECT.md 回答：

> OpsAI 是什么？

PROJECT_STATE.md 回答：

> OpsAI 今天做到哪里？

## 9.2 必须现场重建，不直接抄历史聊天

AI 需检查：

- `git log`；
- 当前代码；
- 当前测试；
- 融合实验目录；
- 正式页面/路由；
- Wagtail 相关代码；
- 最近提交；
- 当前工作区。

## 9.3 建议结构

```markdown
# PROJECT STATE

更新时间：

项目：
AI-OpsAI-IT-wagtail-poc

当前分支：

当前 HEAD：

当前阶段：
Wagtail 融合开发

## 已稳定完成

## 最近完成

## 当前进行中

## 尚未正式接入

## 当前阻塞

## 已知问题 / 技术债

## 当前测试证据

## 当前 Git 状态

## 下一步

## 最近重要 Commit
```

## 9.4 F01～F08 处理原则

可以参考历史任务编号，但必须逐项验证。

禁止：

```text
因为历史聊天说 F08 已完成
→ 直接写 F08 DONE
```

必须判断：

- 代码是否存在；
- 测试是否存在并通过；
- 是否已 Commit；
- 是否已 Push；
- 是否只是隔离实验；
- 是否已接正式页面/正式数据；
- 是否存在尚未关闭的缺口。

## 9.5 执行指令

```text
执行 OPS-H05：建立 docs/PROJECT_STATE.md。

目标：
生成 OpsAI 当前真实状态快照。

必须先检查：
1. AGENTS.md
2. docs/PROJECT.md
3. git status
4. git branch --show-current
5. git rev-parse HEAD
6. git log --oneline -40
7. 当前 Wagtail 融合代码和实验目录
8. 当前正式 URL / view / service / test
9. 当前已有测试证据
10. 当前未提交内容

请特别核对：
- F01～F07 当前是否仍为稳定基础
- F08 各子任务真实状态
- 最近 F08D-1 员工正式知识详情能力是否已提交并同步
- 哪些成果仍属于隔离实验
- 哪些能力已有测试但还没有正式入口
- 是否存在未解决的正文/审核/权限/持久化问题

生成 PROJECT_STATE.md 时必须分开：
- 已稳定完成
- 最近完成
- 当前进行中
- 尚未正式接入
- 当前阻塞
- 已知问题/技术债
- 测试证据
- Git 状态
- 下一步

禁止修改业务代码。
禁止把“计划”写成“完成”。
禁止根据聊天记录单独判断 DONE。

完成后输出证据来源和待确认项。
不要开始 OPS-H06。
```

## 9.6 验收标准

项目负责人只看此文件即可知道：

```text
[ ] 当前分支和 HEAD
[ ] 当前融合阶段
[ ] 最近完成什么
[ ] 当前正在做什么
[ ] 哪些仍是 PoC
[ ] 当前问题是什么
[ ] 下一步是什么
```

## 9.7 建议 Commit

```text
docs(ai-handoff): add current OpsAI project state
```

---

# 10. OPS-H06：建立 tasks/TASKS.yaml

## 10.1 任务目标

把 OpsAI 的工作从聊天历史迁移到项目自己的任务池。

## 10.2 第一版任务范围

不要一次录入所有历史细节。

第一版重点整理：

```text
最近已验证完成的重要任务
+
当前任务
+
接下来约 5～15 项任务
```

可保留现有 F01、F02、F03……编号体系。

不要为了接力协议强行改成 T001。

## 10.3 推荐格式

```yaml
project: AI-OpsAI-IT-wagtail-poc
branch: fusion/wagtail-poc
version: 1

tasks:
  - id: F08D-1
    title: 员工正式知识详情展示与访问校验
    priority: MUST
    status: DONE
    owner: codex
    dependencies: []
    objective: >
      提供员工正式知识详情读取入口，并保证访问、缓存和转义边界。
    acceptance:
      - 正式详情路由可用
      - 权限行为符合既有服务
      - 401/404/405 行为符合项目规则
      - 响应使用 private, no-store
      - 页面输出保持安全转义
    verification:
      - existing automated tests
    result:
      commit: "<现场核验后填写>"
```

上面只是结构示例。

**实际文件必须由当前仓库证据重新生成。**

## 10.4 状态值

只允许：

```text
BACKLOG
READY
ASSIGNED
IN_PROGRESS
VERIFY
BLOCKED
HANDOFF
DONE
CANCELLED
```

## 10.5 优先级

只允许：

```text
MUST
SHOULD
COULD
```

## 10.6 执行指令

```text
执行 OPS-H06：建立 tasks/TASKS.yaml。

目标：
把当前 OpsAI / Wagtail 融合开发工作转成可由不同 AI 接力的任务池。

必须先读取：
- docs/PROJECT.md
- docs/PROJECT_STATE.md
- 当前 AGENTS.md
- git log --oneline -50
- 现有 F01～F08 相关文档和测试

原则：
1. 尽量保留当前已有 Fxx / Fxx-x 任务编号。
2. 不要为了接力机制重新发明一套业务编号。
3. 只有存在充分 Git/代码/测试证据的任务才允许 DONE。
4. 未验证的历史任务不得强制标 DONE。
5. F08D-1 等最近任务必须以当前 Git 现场结果填写。
6. 下一阶段任务只整理当前已有规划，不凭空设计大量新功能。
7. 第一版重点包含：
   - 最近重要 DONE
   - 当前 IN_PROGRESS / READY
   - 接下来 5～15 项明确任务

每个任务至少包含：
id
title
priority
status
owner
dependencies
objective
acceptance
verification
result

状态只允许：
BACKLOG
READY
ASSIGNED
IN_PROGRESS
VERIFY
BLOCKED
HANDOFF
DONE
CANCELLED

优先级只允许：
MUST
SHOULD
COULD

本任务禁止修改业务代码。

完成后：
- 校验 YAML 格式
- 输出 DONE / IN_PROGRESS / READY / BLOCKED 数量
- 列出无法确认状态的任务
- 输出 git diff 摘要
- 不开始下一任务
```

## 10.7 验收标准

打开 TASKS.yaml 即可找到：

```text
[ ] 最近完成的重要融合任务
[ ] 当前真实任务
[ ] 下一任务
[ ] 阻塞项
[ ] 每项有验收条件
[ ] 每项有验证方式
```

## 10.8 建议 Commit

```text
docs(ai-handoff): add OpsAI task registry
```

---

# 11. OPS-H07：建立 tasks/CURRENT_TASK.md

## 11.1 任务目标

明确 OpsAI 当前唯一的“接力棒”。

## 11.2 关键原则

此任务**不得凭历史记忆猜 F09**。

必须根据 H05/H06 刚刚现场重建的状态，选择：

```text
TASKS.yaml 中真实的唯一 IN_PROGRESS
```

如果当前没有 IN_PROGRESS：

由项目负责人从 `READY` 中指定下一项。

AI 不得自己启动新业务任务。

## 11.3 文件至少包含

- 任务编号；
- 任务名称；
- 当前负责人；
- 当前状态；
- 任务目标；
- 业务原因；
- 已知现状；
- 允许修改范围；
- 原则上禁止修改范围；
- 验收标准；
- 验证命令/方式；
- 完成后的状态更新要求。

## 11.4 执行指令

```text
执行 OPS-H07：建立 tasks/CURRENT_TASK.md。

先读取：
- tasks/TASKS.yaml
- docs/PROJECT_STATE.md
- AGENTS.md

规则：
1. CURRENT_TASK 必须对应 TASKS.yaml 中一个真实任务。
2. 优先选择唯一 IN_PROGRESS。
3. 如果没有 IN_PROGRESS，不得自行开始 READY 任务，只报告给项目负责人选择。
4. 不得根据历史聊天自行创造 F09/F10 等编号。
5. CURRENT_TASK 必须明确允许修改和禁止修改的范围。
6. 必须写清验收标准和验证方式。
7. 本任务只生成任务说明，不实施该业务任务。

特别保护：
- 不自动修改 migrations
- 不自动改生产配置
- 不修改 .env
- 不 Merge main
- 不顺带重构其他模块

完成后检查：
CURRENT_TASK.id == TASKS.yaml 中对应任务.id
CURRENT_TASK.status == TASKS.yaml 对应状态

不要开始真正业务开发。
```

## 11.5 验收标准

新 AI 只读：

```text
AGENTS.md
tasks/CURRENT_TASK.md
```

即可回答：

- 现在只做什么；
- 为什么做；
- 可以改哪里；
- 不能改哪里；
- 什么算完成。

## 11.6 建议 Commit

```text
docs(ai-handoff): define current OpsAI active task
```

---

# 12. OPS-H08：建立 docs/HANDOFF.md

## 12.1 任务目标

建立 Codex → Qoder CN 等工具之间统一交接格式。

## 12.2 当前阶段

如果当前并没有真实工具切换：

> 不得伪造一次历史交接。

初始状态写：

```text
当前无待处理 AI 交接。
```

并保留正式交接模板。

## 12.3 OpsAI 交接模板必须额外包含

除了通用字段，还需包含：

- 当前分支；
- 当前 HEAD；
- 本轮 Commit；
- GitHub/Gitee 推送状态；
- 测试命令；
- 测试数量/结果；
- Docker/服务状态（如与任务有关）；
- 是否涉及 migration；
- 是否涉及数据库写入；
- 是否涉及 `.env`；
- 已修改文件；
- 未跟踪文件；
- 回滚方式；
- 下一 Agent 首先要运行什么。

## 12.4 执行指令

```text
执行 OPS-H08：建立 docs/HANDOFF.md。

目标：
建立适用于 OpsAI 的 Codex / Qoder / Claude Code 接力交接单。

如果当前没有真实交接事件：
不得伪造交接内容。
文件顶部写明“当前无待处理 AI 交接”。

正式模板必须包含：

1. 项目
2. 当前任务编号
3. 当前任务名称
4. 上一执行 Agent
5. 下一建议 Agent
6. 交接时间
7. 当前状态
8. 本轮目标
9. 已完成
10. 未完成
11. 当前问题
12. 修改文件
13. 未跟踪文件
14. 当前分支
15. 当前 HEAD
16. 本轮 Commit
17. GitHub 推送状态
18. Gitee 推送状态
19. 验证命令
20. 测试结果
21. Docker/服务状态（适用时）
22. 是否涉及 migration
23. 是否涉及数据库写入
24. 是否涉及敏感配置
25. 回滚方式
26. 下一步建议
27. 下一 Agent 开工必读文件
28. 下一 Agent 应首先执行的检查

严禁把真实密码、Token、SECRET_KEY、数据库密码写入 HANDOFF。

本任务不修改业务代码。
```

## 12.5 验收标准

交接模板必须能让 Qoder 回答：

```text
Codex 做了什么？
还剩什么？
Git 在哪里？
测试如何？
有没有未提交文件？
有没有数据库风险？
下一步第一条命令是什么？
```

## 12.6 建议 Commit

```text
docs(ai-handoff): add OpsAI AI handoff template
```

---

# 13. OPS-H09：一致性与安全检查

## 13.1 任务目标

确保六个核心文件说的是同一个项目、同一个阶段、同一项当前任务。

## 13.2 检查范围

```text
AGENTS.md
docs/PROJECT.md
docs/PROJECT_STATE.md
docs/HANDOFF.md
tasks/TASKS.yaml
tasks/CURRENT_TASK.md
```

## 13.3 必须检查

### 项目身份

项目名、路径、仓库、分支描述是否一致。

### 当前任务

必须满足：

```text
PROJECT_STATE 当前任务
=
TASKS.yaml 当前 IN_PROGRESS
=
CURRENT_TASK
```

### 完成状态

不能出现：

```text
TASKS.yaml = DONE
PROJECT_STATE = 仍在开发
```

除非明确说明是更大阶段中的已完成子任务。

### PoC / 正式能力

不得出现：

```text
PROJECT.md：某能力仍属实验
PROJECT_STATE：已经正式上线
```

而没有证据。

### 敏感信息

全文检查不得出现真实：

- SECRET_KEY；
- 数据库密码；
- API Key；
- Token；
- Cookie；
- 私钥；
- 账号密码。

### Git 规则

不得因为新增接力规则破坏原 AGENTS 规则。

## 13.4 执行指令

```text
执行 OPS-H09：第一阶段接力元数据一致性与安全检查。

只检查：
AGENTS.md
docs/PROJECT.md
docs/PROJECT_STATE.md
docs/HANDOFF.md
tasks/TASKS.yaml
tasks/CURRENT_TASK.md

检查：

1. 项目名称是否一致
2. 项目路径描述是否一致
3. 当前分支描述是否一致
4. PROJECT_STATE 当前任务是否与 TASKS.yaml 一致
5. CURRENT_TASK 是否对应同一任务
6. DONE / READY / IN_PROGRESS 状态是否互相冲突
7. PoC / 正式功能边界是否互相冲突
8. AGENTS 是否仍保留原安全/Git规则
9. 文档是否包含过时 HEAD
10. 文档中是否意外出现敏感信息
11. 是否把历史聊天结论写成无证据事实
12. YAML 是否可解析
13. 所有引用路径是否真实存在

先输出问题清单。

只允许修正文档和接力元数据之间的矛盾。
禁止修改业务代码。

完成后再次执行一致性检查。

如果发现敏感信息，只报告文件和字段类型，不在汇报中重复敏感值。
```

## 13.5 验收标准

```text
[ ] 六个核心文件互相一致
[ ] 当前任务唯一
[ ] YAML 有效
[ ] 没有敏感信息
[ ] 原 AGENTS 规则没有被削弱
[ ] PoC 与正式能力边界清楚
```

## 13.6 Commit

若产生修正：

```text
docs(ai-handoff): align OpsAI handoff metadata
```

没有变化则无需强制 Commit。

---

# 14. OPS-H10：新 AI 冷启动验收

## 14.1 任务目标

这是第一阶段最终验收。

验证：

> OpsAI 是否真的已经从“依赖某个 AI 的聊天上下文”，变成“项目本身可以说明自己”。

## 14.2 推荐测试方式

当前 OpsAI 主要开发工具若是 Codex，则优先：

```text
Codex 已知项目
        ↓
新开 Qoder CN 干净会话
        ↓
只让 Qoder 读项目
```

不要把旧 Codex 对话复制给 Qoder。

## 14.3 给新 Agent 的验收指令

```text
你现在第一次接手一个已经进行中的 OpsAI 项目。

项目路径：
D:\Desktop\OpsAI\AI-OpsAI-IT-wagtail-poc

这不是新项目。

现在禁止修改任何代码、文档、配置、数据库或 Git 状态。

请依次读取：

1. AGENTS.md
2. docs/PROJECT.md
3. docs/PROJECT_STATE.md
4. docs/HANDOFF.md
5. tasks/TASKS.yaml
6. tasks/CURRENT_TASK.md

然后只执行只读检查：

git status
git branch --show-current
git rev-parse HEAD
git log --oneline -10

请不要依赖任何以前的聊天记录。

完成后只向我回答：

1. OpsAI 项目解决什么问题？
2. 当前为什么存在 Wagtail 融合项目？
3. 当前处于哪个开发阶段？
4. 当前分支和 HEAD 是什么？
5. 最近已经完成的主要内容是什么？
6. 哪些能力仍然属于 PoC / 未完全正式接入？
7. 当前唯一任务是什么？
8. 当前任务验收标准是什么？
9. 当前已知问题或阻塞是什么？
10. 哪些文件/区域不能擅自修改？
11. 如果现在由你继续，你第一步会做什么？
12. 哪些信息你仍无法从项目仓库确认？

此时禁止实施 CURRENT_TASK。
```

## 14.4 项目负责人验收

逐项判断：

```text
[ ] 能解释 OpsAI 项目目标
[ ] 能解释 Django/Wagtail 当前关系
[ ] 当前阶段正确
[ ] 分支正确
[ ] HEAD 正确
[ ] 最近完成内容基本正确
[ ] 能区分 PoC 和正式能力
[ ] 当前任务正确
[ ] 验收标准正确
[ ] 风险/问题正确
[ ] 知道不能擅自修改什么
[ ] 不需要负责人重新讲完整历史
```

## 14.5 判定

### PASS

11～12 项基本正确。

### CONDITIONAL PASS

9～10 项正确。

修正文档后重新测试。

### FAIL

少于 9 项正确，或者新 AI 仍然无法回答：

- 项目是什么；
- 当前做到哪里；
- 现在做什么。

## 14.6 验收报告

创建：

```text
.ai/reports/phase1-acceptance.md
```

建议内容：

```markdown
# OpsAI AI Handoff Phase 1 Acceptance

日期：

测试 Agent：

项目路径：

分支：

HEAD：

## 验收项

- [ ] 项目目标
- [ ] Wagtail 融合定位
- [ ] 当前阶段
- [ ] 当前分支
- [ ] 当前 HEAD
- [ ] 最近完成
- [ ] PoC/正式边界
- [ ] 当前任务
- [ ] 验收条件
- [ ] 当前风险
- [ ] 禁止事项
- [ ] 下一步

## 问题

-

## 修正

-

## 最终结论

PASS / CONDITIONAL PASS / FAIL
```

## 14.7 建议 Commit

```text
docs(ai-handoff): record OpsAI phase 1 acceptance
```

---

# 15. 每个任务统一收尾格式

H01～H10 每个任务结束后，Agent 都必须按以下格式汇报：

```text
任务编号：

任务名称：

完成内容：

新增文件：

修改文件：

未完成：

发现问题：

测试/验证：

Git 分支：

Git HEAD：

git status：

建议 Commit：

是否满足本任务验收标准：

是否允许进入下一任务：
```

禁止：

```text
“已经弄好了”
“应该没问题”
“差不多完成”
```

作为正式验收结论。

---

# 16. OpsAI 第一阶段 Git 提交建议

理想情况下 Git 历史可以形成类似：

```text
docs(ai-handoff): record OpsAI phase 1 acceptance

docs(ai-handoff): align OpsAI handoff metadata

docs(ai-handoff): add OpsAI AI handoff template

docs(ai-handoff): define current OpsAI active task

docs(ai-handoff): add OpsAI task registry

docs(ai-handoff): add current OpsAI project state

docs(ai-handoff): extend OpsAI agent rules for project handoff

docs(ai-handoff): add OpsAI project overview

chore(ai-handoff): add OpsAI handoff directory structure

docs(ai-handoff): record OpsAI phase 1 baseline
```

不要求为了保持列表整齐而制造无意义 Commit。

---

# 17. 每次 Push 仍执行 OpsAI 原有双端规范

本任务书不替代现有 `AGENTS.md`。

涉及 Push 时，仍按当前项目已经建立的 Git 规则执行。

至少应确认：

```powershell
git show -s --format=full HEAD
```

并按现有流程分别核验：

```text
本地 HEAD
GitHub 对应分支 HEAD
Gitee 对应分支 HEAD
```

目标是：

```text
三端哈希一致
```

并确认 ahead / behind 情况符合项目既有要求。

只有实际核验后才能写：

```text
GitHub/Gitee 双端同步完成
```

---

# 18. 第一阶段完成后的 OpsAI 目录目标

```text
AI-OpsAI-IT-wagtail-poc/
│
├─ AGENTS.md
├─ README.md
│
├─ docs/
│  ├─ PROJECT.md
│  ├─ PROJECT_STATE.md
│  ├─ HANDOFF.md
│  └─ 原有项目文档……
│
├─ tasks/
│  ├─ TASKS.yaml
│  ├─ CURRENT_TASK.md
│  ├─ completed/
│  └─ blocked/
│
├─ .ai/
│  ├─ runs/
│  └─ reports/
│     ├─ phase1-baseline.md        # 可选
│     └─ phase1-acceptance.md
│
├─ scripts/
│  └─ 当前已有脚本……
│
├─ outputs/
│
├─ experiments/
├─ apps/ / 项目业务目录
├─ deploy/
└─ 其他现有文件……
```

---

# 19. 第一阶段最终验收条件

只有以下全部满足，才算第一阶段完成：

```text
[ ] H01 当前基线重新核验完成

[ ] H02 接力目录完成且未破坏原目录

[ ] H03 PROJECT.md 完成

[ ] H04 现有 AGENTS.md 已扩展接力规则且原规则保留

[ ] H05 PROJECT_STATE.md 基于真实 Git/代码/测试生成

[ ] H06 TASKS.yaml 已建立

[ ] H07 CURRENT_TASK.md 与 TASKS.yaml 一致

[ ] H08 HANDOFF.md 已建立

[ ] H09 一致性与安全检查通过

[ ] H10 新 AI 冷启动验收通过

[ ] Git 工作区状态符合预期

[ ] 敏感信息未进入接力文档

[ ] GitHub/Gitee 同步状态按原项目规则完成核验
```

完成以后：

> **OpsAI 项目正式具备“基础 AI 可接力能力”。**

---

# 20. 第一阶段完成后暂时不要马上做什么

即使 H10 已通过，也不要立即实现全自动 Agent 调度。

下一阶段应该先做：

```text
统一 Verify
        ↓
Project Doctor
        ↓
Handoff Script
        ↓
Codex → Qoder 真正接力演练
```

也就是：

> **第二阶段：项目验证与半自动交接。**

等人工接力稳定后，再将机制接入现有 `AI-Orchestrator`。

---

# 21. 项目负责人实际执行顺序

建议你实际使用时不要把本任务书整份一次交给 Codex。

采用：

```text
先发送 OPS-H01 指令
        ↓
AI 汇报
        ↓
项目负责人/ChatGPT 验收
        ↓
Commit（需要时）
        ↓
再发送 OPS-H02
```

一直执行到 H10。

第一阶段本身也遵循接力协议最重要的原则：

> **一次只做一个任务。**

> **一个任务独立验收。**

> **一个任务形成明确版本检查点。**

---

# 22. 本阶段核心判断题

第一阶段结束时只问一个问题：

> **如果现在 Codex 的额度立刻耗尽，而且原聊天记录完全不可用，新打开的 Qoder CN 能不能仅凭当前 OpsAI 仓库，在几分钟内准确理解项目并继续当前任务？**

如果答案是：

```text
可以
```

则第一阶段成功。

如果答案仍然是：

```text
必须由项目负责人重新解释大量历史
```

则说明项目的关键记忆仍然没有完全从“人和聊天”迁移到“项目本身”。

---

**文档结束**

**下一阶段：**《第二阶段实施任务书（OpsAI 项目）——项目验证与半自动交接》
