# 页面与布局规范（loading/empty/error/unauthorized）

优先复用 `templates/base.html`、`templates/knowledge/manage/base.html` 和 `static/css/opsai.css` 的布局、导航、颜色、间距与焦点样式。员工端和管理端应有清晰的入口、标题层级、返回路径和当前状态。

规划页面时分别描述 loading、empty、success、error、unauthorized、未登录、下架/未发布和重复提交状态。响应式布局必须覆盖桌面、窄屏和 mobile；不得只以“隐藏按钮”表达权限。
