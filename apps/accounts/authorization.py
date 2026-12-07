"""V1.2 产品角色及空间授权的受控服务。

调用方不能提供“当前时间”或撤销时间。所有高风险写入均在一个数据库
事务中，以固定顺序锁定用户、角色事实和空间范围，并同步追加审计事实。
"""

from django.contrib.auth.models import Permission
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from apps.audit.models import AuditEvent, AuditEventType
from apps.knowledge.models import KnowledgeManagerSpaceScope, KnowledgeSpace

from .models import (
    AccountStatus,
    AuthorizationGovernanceLock,
    ProductRoleCode,
    ProductRoleGrant,
    User,
)

MANAGED_PRODUCT_ROLES = frozenset((ProductRoleCode.NORMAL_ADMIN, ProductRoleCode.SUPER_ADMIN))


class ProductAuthorizationError(Exception):
    """稳定拒绝，避免暴露内部资格事实。"""


def _is_active_account(user: User | None) -> bool:
    return bool(user and user.is_active and user.account_status == AccountStatus.ACTIVE)


def _active_role_queryset(*, user_id, now, for_update=False):
    queryset = (
        ProductRoleGrant.objects.filter(
            user_id=user_id,
            effective_at__lte=now,
            revoked_at__isnull=True,
        )
        .filter(Q(expires_at__isnull=True) | Q(expires_at__gt=now))
        .order_by("pk")
    )
    return queryset.select_for_update() if for_update else queryset


def active_product_roles(*, user: User, now=None) -> set[str]:
    """按服务端时间解析当前角色；``now`` 只保留给内部测试/查询调用。"""
    now = now or timezone.now()
    if not user.pk:
        return set()
    current = User.objects.filter(
        pk=user.pk, is_active=True, account_status=AccountStatus.ACTIVE
    ).first()
    if not _is_active_account(current):
        return set()
    return set(_active_role_queryset(user_id=user.pk, now=now).values_list("role_code", flat=True))


def resolve_product_role(*, user: User, now=None) -> ProductRoleCode | None:
    if not user.pk:
        return None
    roles = active_product_roles(user=user, now=now) & MANAGED_PRODUCT_ROLES
    if not User.objects.filter(
        pk=user.pk, is_active=True, account_status=AccountStatus.ACTIVE
    ).exists():
        return None
    if len(roles) > 1:
        raise ProductAuthorizationError("存在冲突的有效产品角色授权。")
    return next(iter(roles), ProductRoleCode.USER)


def has_management_portal_access(*, user: User, now=None) -> bool:
    return resolve_product_role(user=user, now=now) in MANAGED_PRODUCT_ROLES


def has_product_role_history(*, user: User) -> bool:
    if not user.pk:
        return False
    annotated = getattr(user, "_has_product_role_history", None)
    if annotated is not None:
        return bool(annotated)
    cached = getattr(user, "_prefetched_objects_cache", {}).get("product_role_grants")
    if cached is not None:
        return bool(cached)
    return ProductRoleGrant.objects.filter(user_id=user.pk).exists()


def _lock_users(*user_ids):
    """按主键稳定排序；首次授权也能通过 User 行锁串行化。"""
    locked = {}
    for user_id in sorted(set(user_ids), key=str):
        locked[user_id] = User.objects.select_for_update().filter(pk=user_id).first()
    return locked


def _require_locked_super_admin(*, actor: User, now, permission_codename: str):
    if not _is_active_account(actor):
        raise ProductAuthorizationError("没有受控管理产品授权的权限。")
    # 求值使 PostgreSQL 真正取得行锁；资格撤销与高风险写入由同一事实锁线性化。
    roles = set(
        _active_role_queryset(user_id=actor.pk, now=now, for_update=True).values_list(
            "role_code", flat=True
        )
    )
    if ProductRoleCode.SUPER_ADMIN not in roles:
        raise ProductAuthorizationError("没有受控管理产品授权的权限。")
    # 不使用 has_perm()，以免 is_superuser 或旧 Group 产生隐式旁路。
    if not Permission.objects.filter(
        content_type__app_label="accounts",
        content_type__model="productrolegrant",
        codename=permission_codename,
        user=actor,
    ).exists():
        raise ProductAuthorizationError("没有该高风险授权操作的显式权限。")
    return actor


def _lock_governance():
    """全局锁必须先于用户/角色锁，防止两个管理员互相撤权导致锁死。"""
    return AuthorizationGovernanceLock.locked()


def _trusted_now():
    """在必要锁实际取得后以独立数据库语句读取可信当前时间。"""
    return AuthorizationGovernanceLock.current_database_time()


def _qualified_long_term_super_admin_count(*, now) -> int:
    required = {
        "grant_product_role",
        "revoke_product_role",
        "grant_knowledge_space_scope",
        "revoke_knowledge_space_scope",
    }
    candidates = User.objects.select_for_update().filter(
        is_active=True, account_status=AccountStatus.ACTIVE
    )
    count = 0
    for candidate in candidates:
        roles = set(
            ProductRoleGrant.objects.select_for_update()
            .filter(
                user=candidate,
                role_code=ProductRoleCode.SUPER_ADMIN,
                effective_at__lte=now,
                expires_at__isnull=True,
                revoked_at__isnull=True,
            )
            .values_list("role_code", flat=True)
        )
        permissions = set(
            Permission.objects.filter(
                content_type__app_label="accounts",
                content_type__model="productrolegrant",
                user=candidate,
            ).values_list("codename", flat=True)
        )
        if roles and required <= permissions:
            count += 1
    return count


def _intervals_overlap(start_a, end_a, start_b, end_b) -> bool:
    """半开区间 [start, end) 的真实交叠判断；None 表示无限期。"""
    return (end_a is None or start_b < end_a) and (end_b is None or start_a < end_b)


def grant_product_role(
    *,
    actor: User,
    user: User,
    role_code: str,
    effective_at,
    expires_at=None,
    reason: str,
    source_reference: str = "",
) -> ProductRoleGrant:
    """授予未来或即时生效的受控产品角色，不允许回填历史事实。"""
    if (
        not actor.pk
        or not user.pk
        or actor.pk == user.pk
        or role_code not in MANAGED_PRODUCT_ROLES
        or not reason.strip()
        or (expires_at and expires_at <= effective_at)
    ):
        raise ProductAuthorizationError("产品角色授权参数无效。")
    with transaction.atomic():
        _lock_governance()
        locked = _lock_users(actor.pk, user.pk)
        current_actor, target = locked[actor.pk], locked[user.pk]
        list(
            ProductRoleGrant.objects.select_for_update().filter(
                user_id__in=(current_actor.pk, target.pk)
            )
        )
        now = _trusted_now()
        if effective_at < now:
            raise ProductAuthorizationError("产品角色授予参数无效。")
        if not _is_active_account(target):
            raise ProductAuthorizationError("目标账号当前不可获得产品角色。")
        _require_locked_super_admin(
            actor=current_actor, now=now, permission_codename="grant_product_role"
        )
        grants = list(
            ProductRoleGrant.objects.select_for_update()
            .filter(user=target, role_code=role_code, revoked_at__isnull=True)
            .order_by("pk")
        )
        if any(
            _intervals_overlap(grant.effective_at, grant.expires_at, effective_at, expires_at)
            for grant in grants
        ):
            raise ProductAuthorizationError("目标账号存在重叠的产品角色授权。")
        grant = ProductRoleGrant.objects.create(
            user=target,
            role_code=role_code,
            effective_at=effective_at,
            expires_at=expires_at,
            granted_by=current_actor,
            reason=reason.strip(),
            source_reference=source_reference,
        )
        AuditEvent.objects.create(
            event_type=AuditEventType.PRODUCT_ROLE_GRANTED,
            actor=current_actor,
            metadata={
                "grant_id": str(grant.pk),
                "target_user_id": str(target.pk),
                "role_code": role_code,
                "effective_at": effective_at.isoformat(),
                "expires_at": expires_at.isoformat() if expires_at else None,
                "reason": grant.reason,
                "source_reference": source_reference,
            },
        )
        return grant


def revoke_product_role(*, actor: User, grant_id) -> ProductRoleGrant:
    """以服务端可信时间撤销；不提供重新激活或调用方回填撤销时间。"""
    if not actor.pk:
        raise ProductAuthorizationError("没有受控管理产品授权的权限。")
    with transaction.atomic():
        _lock_governance()
        candidate = ProductRoleGrant.objects.filter(pk=grant_id).values("user_id").first()
        if candidate is None:
            raise ProductAuthorizationError("产品角色授权不存在或已经撤销。")
        locked = _lock_users(actor.pk, candidate["user_id"])
        current_actor = locked.get(actor.pk)
        list(
            ProductRoleGrant.objects.select_for_update().filter(
                user_id__in=(current_actor.pk, candidate["user_id"])
            )
        )
        now = _trusted_now()
        _require_locked_super_admin(
            actor=current_actor, now=now, permission_codename="revoke_product_role"
        )
        # 与 grant 相同的锁顺序：先用户、再资格事实、再目标授权行。
        grant = (
            ProductRoleGrant.objects.select_for_update()
            .filter(pk=grant_id, revoked_at__isnull=True)
            .first()
        )
        if grant is None:
            raise ProductAuthorizationError("产品角色授权不存在或已经撤销。")
        if grant.role_code == ProductRoleCode.SUPER_ADMIN and grant.expires_at is None:
            if _qualified_long_term_super_admin_count(now=now) <= 1:
                raise ProductAuthorizationError("不能撤销最后一个合格长期超级管理员。")
        grant.revoked_at, grant.revoked_by, grant.version = now, current_actor, grant.version + 1
        grant.save(update_fields=("revoked_at", "revoked_by", "version", "updated_at"))
        AuditEvent.objects.create(
            event_type=AuditEventType.PRODUCT_ROLE_REVOKED,
            actor=current_actor,
            metadata={
                "grant_id": str(grant.pk),
                "target_user_id": str(grant.user_id),
                "role_code": grant.role_code,
                "revoked_at": now.isoformat(),
            },
        )
        return grant


def active_management_scope_ids(*, user: User, now=None) -> set:
    """返回当前有效、空间仍启用的管理范围；旧 Scope 的空时间继续表示即时有效。"""
    now = now or timezone.now()
    if not user.pk or not has_management_portal_access(user=user, now=now):
        return set()
    return set(
        KnowledgeManagerSpaceScope.objects.filter(
            manager_id=user.pk,
            is_active=True,
            revoked_at__isnull=True,
            space__is_active=True,
        )
        .filter(Q(effective_at__isnull=True) | Q(effective_at__lte=now))
        .filter(Q(expires_at__isnull=True) | Q(expires_at__gt=now))
        .values_list("space_id", flat=True)
    )


def grant_management_scope(
    *,
    actor: User,
    manager: User,
    space: KnowledgeSpace,
    effective_at,
    expires_at=None,
    reason: str,
    source_reference: str = "",
) -> KnowledgeManagerSpaceScope:
    """创建时效空间范围；不得借旧 Scope 自动扩大新版管理能力。"""
    if (
        not actor.pk
        or not manager.pk
        or not space.pk
        or actor.pk == manager.pk
        or not reason.strip()
        or (expires_at and expires_at <= effective_at)
    ):
        raise ProductAuthorizationError("空间授权参数无效。")
    with transaction.atomic():
        _lock_governance()
        locked = _lock_users(actor.pk, manager.pk)
        current_actor, current_manager = locked[actor.pk], locked[manager.pk]
        list(
            ProductRoleGrant.objects.select_for_update().filter(
                user_id__in=(current_actor.pk, current_manager.pk)
            )
        )
        current_space = (
            KnowledgeSpace.objects.select_for_update().filter(pk=space.pk, is_active=True).first()
        )
        if current_space is None:
            raise ProductAuthorizationError("知识空间当前不可授权。")
        now = _trusted_now()
        _require_locked_super_admin(
            actor=current_actor, now=now, permission_codename="grant_knowledge_space_scope"
        )
        manager_roles = set(
            _active_role_queryset(user_id=current_manager.pk, now=now, for_update=True).values_list(
                "role_code", flat=True
            )
        )
        if not _is_active_account(current_manager) or not (manager_roles & MANAGED_PRODUCT_ROLES):
            raise ProductAuthorizationError("目标账号当前不可获得管理空间范围。")
        if effective_at < now:
            raise ProductAuthorizationError("空间授权参数无效。")
        scope = (
            KnowledgeManagerSpaceScope.objects.select_for_update()
            .filter(manager=current_manager, space=current_space)
            .first()
        )
        if scope and scope.is_active and scope.revoked_at is None:
            raise ProductAuthorizationError("目标账号存在重叠的管理空间授权。")
        if scope is None:
            scope = KnowledgeManagerSpaceScope(manager=current_manager, space=current_space)
        scope.is_active = True
        scope.effective_at, scope.expires_at = effective_at, expires_at
        scope.revoked_at = scope.revoked_by = None
        scope.granted_by, scope.grant_reason, scope.source_reference = (
            current_actor,
            reason.strip(),
            source_reference,
        )
        scope.version += 1
        scope.save()
        AuditEvent.objects.create(
            event_type=AuditEventType.MANAGEMENT_SCOPE_GRANTED,
            actor=current_actor,
            metadata={
                "scope_id": str(scope.pk),
                "manager_id": str(current_manager.pk),
                "space_id": str(current_space.pk),
                "effective_at": effective_at.isoformat(),
                "expires_at": expires_at.isoformat() if expires_at else None,
                "reason": scope.grant_reason,
                "source_reference": source_reference,
            },
        )
        return scope


def revoke_management_scope(*, actor: User, scope_id) -> KnowledgeManagerSpaceScope:
    if not actor.pk:
        raise ProductAuthorizationError("没有受控管理产品授权的权限。")
    with transaction.atomic():
        _lock_governance()
        candidate = (
            KnowledgeManagerSpaceScope.objects.filter(pk=scope_id).values("manager_id").first()
        )
        if candidate is None:
            raise ProductAuthorizationError("管理空间授权不存在或已经撤销。")
        locked = _lock_users(actor.pk, candidate["manager_id"])
        current_actor = locked.get(actor.pk)
        list(
            ProductRoleGrant.objects.select_for_update().filter(
                user_id__in=(current_actor.pk, candidate["manager_id"])
            )
        )
        scope = (
            KnowledgeManagerSpaceScope.objects.select_for_update()
            .filter(pk=scope_id, revoked_at__isnull=True)
            .first()
        )
        if scope is None:
            raise ProductAuthorizationError("管理空间授权不存在或已经撤销。")
        now = _trusted_now()
        _require_locked_super_admin(
            actor=current_actor,
            now=now,
            permission_codename="revoke_knowledge_space_scope",
        )
        scope.revoked_at, scope.revoked_by, scope.version = now, current_actor, scope.version + 1
        scope.save(update_fields=("revoked_at", "revoked_by", "version", "updated_at"))
        AuditEvent.objects.create(
            event_type=AuditEventType.MANAGEMENT_SCOPE_REVOKED,
            actor=current_actor,
            metadata={
                "scope_id": str(scope.pk),
                "manager_id": str(scope.manager_id),
                "space_id": str(scope.space_id),
                "revoked_at": now.isoformat(),
            },
        )
        return scope
