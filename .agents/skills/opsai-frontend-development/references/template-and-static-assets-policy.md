# 模板与静态资源政策

使用 Django Templates 继承和 include，保持 HTML 语义、Django 转义和静态资源 `{% static %}` 引用。新增 CSS/JavaScript 前先确认现有选择器、事件绑定、CSRF 和页面数据属性，避免重复公共样式或隐式全局副作用。

不引入 CDN、远程脚本、React/Vue、Bootstrap/HTMX 或新的 npm/构建依赖，除非负责人另行批准并完成来源、版本、供应链和回滚评估。Wagtail PoC 资源不得直接复制到正式页面。
