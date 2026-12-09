"""V1.2 双端入口的服务端角色分流与安全跳转规则。"""

from urllib.parse import urlsplit

from django.urls import Resolver404, resolve

from .authorization import has_management_portal_access
from .models import AccountStatus


def can_use_management_portal(*, user) -> bool:
    """只以有效 ProductRoleGrant 判断产品管理端准入。"""
    return bool(
        getattr(user, "is_authenticated", False)
        and user.is_active
        and getattr(user, "account_status", None) == AccountStatus.ACTIVE
        and has_management_portal_access(user=user)
    )


def default_portal_url(*, user) -> str:
    """返回登录后的默认产品端；不会由旧 Group 或技术标志影响。"""
    return "/manage/" if can_use_management_portal(user=user) else "/"


def authorized_next_url(*, request, candidate: str) -> str:
    """仅接受本站绝对路径，且必须是当前用户实际可进入的产品端路由。"""
    if not candidate:
        return ""
    parsed = urlsplit(candidate)
    if (
        parsed.scheme
        or parsed.netloc
        or not parsed.path.startswith("/")
        or candidate.startswith("//")
    ):
        return ""
    try:
        match = resolve(parsed.path)
    except Resolver404:
        return ""
    # 登录/登出入口不是有效目标，避免认证循环和无意义跳转。
    if match.url_name in {"employee-login", "employee-logout", "dev-login", "dev-logout"}:
        return ""

    # 管理端 next 不能只按 URL 前缀放行。登录完成后仅允许已经通过
    # 当前列表操作合同的知识管理入口；其他管理目标可能还包含文章、版本
    # 或审核对象，缺少对象上下文时一律拒绝，由用户从已授权入口继续操作。
    if match.url_name == "management-portal":
        if not can_use_management_portal(user=request.user):
            return ""
    elif match.namespace == "knowledge_manage":
        if match.url_name != "list":
            return ""
        from apps.knowledge.manage_readers import can_access_manage_article_list

        if not can_access_manage_article_list(actor=request.user):
            return ""
    elif match.namespace == "workflow":
        # 审核路由均依赖待审版本或历史记录。没有对象上下文的 next 只允许
        # 审核队列，并在此复用实际 Reader 的操作级权限判断。
        if match.url_name != "queue":
            return ""
        from apps.workflow.readers import can_access_review_queue

        if not can_access_review_queue(actor=request.user):
            return ""
    return candidate
