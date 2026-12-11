---
name: opsai-frontend-development
description: OpsAI-IT 前端需求分析、Django Templates 页面规划、交互、响应式、安全与可访问性审查。用于明确授权的员工端/管理端模板、CSS、JavaScript、表单、搜索、详情、编辑和预览任务；不自动修改真实页面、不安装前端依赖、不启动浏览器。
---

# OpsAI 前端开发

本 Skill 面向当前正式 Django Templates 前端。先调查实际模板、CSS、JavaScript、路由和后端权限，再提出最小变更方案；规划不等于实施授权（planning is not implementation authorization）。

## 强制工作流

1. 读取 `AGENTS.md`、当前任务、PRD V1.2、相关 ADR 和架构文档。
2. 核对真实仓库、分支、HEAD、工作区和任务授权；保护既有业务修改。
3. 只读取明确批准的源文件和设计文档，优先复用现有模板、`static/css/opsai.css` 和 `static/js/`。
4. 区分员工端与管理端，明确页面状态、后端接口契约、权限边界、错误处理和回滚。
5. 未授权时只输出规划；禁止自动改模板、CSS、JavaScript、依赖或业务后端。
6. 动态浏览器、真实业务测试和视觉验收没有实际证据时标记 `NOT_TESTED`。

## 安全边界

- 前端显示限制不能替代服务端授权；不依据 URL、隐藏按钮或客户端角色决定权限。
- 不把 Token、AppSecret、数据库连接信息、真实业务数据或敏感日志放入前端。
- 保留 Django HTML 转义和 CSRF；富文本、用户输入、外部链接和附件按安全契约处理。
- 不引入 React/Vue、远程 CDN、未授权 UI 库、Wagtail PoC 代码或新的构建链。
- 不自动启动网站、浏览器、Docker 或真实项目测试。

## 参考文件及读取时机

按任务需要读取以下相对路径，不以目录存在替代实际读取：

- `references/frontend-architecture.md`：映射实际模板、CSS、JavaScript、路由和后端边界时读取。
- `references/ui-and-layout-guidelines.md`：规划页面布局、响应式行为及 loading/empty/error/unauthorized 状态时读取。
- `references/template-and-static-assets-policy.md`：修改模板、静态资源或评估前端依赖前读取。
- `references/forms-and-interaction-policy.md`：涉及表单、CSRF、重复提交、预览、搜索或接口交互时读取。
- `references/frontend-security-and-accessibility.md`：涉及权限显示、HTML 转义、键盘操作、移动端或可访问性时读取。
- `references/frontend-acceptance-checklist.md`：准备验收、变更记录和回滚记录前读取。

如果需求、角色、页面行为或后端/API 契约存在歧义，必须暂停并报告待负责人确认的事项，不得自行补全业务语义。Git Add、Commit、Push、Merge 等操作均需分别获得明确授权。S05、S06、S07、S08 只能复用当前已接受的能力；不得调用已禁用的动态测试、内容扫描、外部证据或数据库能力。

每项实施建议必须记录授权范围、实际变更文件、验收结果和回滚方式；浏览器、动态调用和 Codex 行为没有真实证据时保持 `NOT_TESTED`。
