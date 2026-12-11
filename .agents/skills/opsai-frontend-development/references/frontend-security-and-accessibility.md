# 前端安全与可访问性

不在前端暴露 Token、AppSecret、数据库信息或未脱敏业务数据；不根据客户端参数决定角色、受众或文章存在性。保留 CSRF、Django HTML 转义（HTML escaping）和 server-side authorization；富文本、用户输入、外部链接和错误信息都要审查泄露风险。

页面应有清晰标签和标题、keyboard 操作焦点、可读错误提示、非颜色唯一状态、合理对比度、空状态和失败状态。mobile 适配以实际需求和已授权环境为准；没有真实浏览器证据时标记 `NOT_TESTED`，不编造兼容性通过。
