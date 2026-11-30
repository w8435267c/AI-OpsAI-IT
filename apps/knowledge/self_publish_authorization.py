"""S02 自主发布服务端授权契约；本模块不改变任何文章或版本状态。"""

from django.contrib.auth.models import Permission

from apps.accounts.models import AccountStatus, User
from apps.accounts.roles import ROLE_KNOWLEDGE_ADMIN, SYSTEM_ROLE_BY_CODE

from .models import KnowledgeManagerSpaceScope

SELF_PUBLISH_PERMISSION = "knowledge.self_publish_articleversion"
SELF_PUBLISH_FORBIDDEN = "SELF_PUBLISH_FORBIDDEN"
SELF_PUBLISH_IDENTITY_DENIED = "SELF_PUBLISH_IDENTITY_DENIED"

_ADMIN_ROLE_NAME = SYSTEM_ROLE_BY_CODE[ROLE_KNOWLEDGE_ADMIN].name


class SelfPublishAuthorizationError(Exception):
    def __init__(self, code: str, message: str):
        self.code = code
        self.public_message = message
        super().__init__(message)


def require_self_publish_authorization(*, actor, space_id) -> User:
    """以可信数据库状态验证角色、直接权限和有效空间范围，默认拒绝。"""
    if not isinstance(actor, User):
        raise SelfPublishAuthorizationError(
            SELF_PUBLISH_IDENTITY_DENIED, "需要有效知识管理员身份。"
        )
    current_actor = User.objects.filter(pk=actor.pk).first()
    if (
        current_actor is None
        or not current_actor.is_active
        or current_actor.account_status != AccountStatus.ACTIVE
    ):
        raise SelfPublishAuthorizationError(
            SELF_PUBLISH_IDENTITY_DENIED, "需要有效知识管理员身份。"
        )
    if not current_actor.groups.filter(name=_ADMIN_ROLE_NAME).exists():
        raise SelfPublishAuthorizationError(SELF_PUBLISH_FORBIDDEN, "没有自主发布知识的权限。")

    # 该权限必须由受控流程直接授予用户；不接受 Group 或 superuser 的隐式 has_perm 旁路。
    has_direct_permission = Permission.objects.filter(
        user=current_actor,
        content_type__app_label="knowledge",
        content_type__model="articleversion",
        codename="self_publish_articleversion",
    ).exists()
    if not has_direct_permission:
        raise SelfPublishAuthorizationError(SELF_PUBLISH_FORBIDDEN, "没有自主发布知识的权限。")
    if not KnowledgeManagerSpaceScope.objects.filter(
        manager=current_actor, space_id=space_id, is_active=True, space__is_active=True
    ).exists():
        raise SelfPublishAuthorizationError(SELF_PUBLISH_FORBIDDEN, "没有管理该知识空间的权限。")
    return current_actor
