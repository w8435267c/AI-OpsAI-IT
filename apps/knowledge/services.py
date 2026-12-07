"""知识文章的正式业务写入入口。"""

from __future__ import annotations

import json
from copy import deepcopy
from datetime import datetime

from django.contrib.auth.models import Permission
from django.core.exceptions import ValidationError
from django.db import DatabaseError, IntegrityError, transaction
from django.db.models import F, Max, Q
from django.utils import timezone

from apps.accounts.authorization import (
    active_management_scope_ids,
    has_management_portal_access,
    has_product_role_history,
)
from apps.accounts.models import AccountStatus, User
from apps.accounts.roles import ROLE_EDITOR, ROLE_KNOWLEDGE_ADMIN, SYSTEM_ROLE_BY_CODE

from .content import (
    build_body_content,
    remap_richtext_media_links,
    richtext_media_link_ids,
)
from .models import (
    Article,
    ArticleStatus,
    ArticleType,
    ArticleVersion,
    ArticleVersionMedia,
    AudiencePolicy,
    Category,
    FeedbackOutcome,
    FeedbackRecord,
    KnowledgeNumberCounter,
    KnowledgeSpace,
    MediaKind,
    MediaScanStatus,
    VersionStatus,
)

ARTICLE_CREATE_PERMISSION_DENIED = "ARTICLE_CREATE_PERMISSION_DENIED"
ARTICLE_CREATE_INVALID_INPUT = "ARTICLE_CREATE_INVALID_INPUT"
SPACE_CATEGORY_MISMATCH = "SPACE_CATEGORY_MISMATCH"
KNOWLEDGE_NUMBER_COUNTER_MISSING = "KNOWLEDGE_NUMBER_COUNTER_MISSING"
KB_NUMBER_EXHAUSTED = "KB_NUMBER_EXHAUSTED"
COUNTER_OUT_OF_SYNC = "COUNTER_OUT_OF_SYNC"
MODEL_CONSISTENCY_FAILED = "MODEL_CONSISTENCY_FAILED"
DATABASE_WRITE_FAILED = "DATABASE_WRITE_FAILED"
ARTICLE_VERSION_WRITE_PERMISSION_DENIED = "ARTICLE_VERSION_WRITE_PERMISSION_DENIED"
ARTICLE_VERSION_WRITE_INVALID_INPUT = "ARTICLE_VERSION_WRITE_INVALID_INPUT"
DRAFT_NOT_FOUND_OR_INACCESSIBLE = "DRAFT_NOT_FOUND_OR_INACCESSIBLE"
DRAFT_CONFLICT = "DRAFT_CONFLICT"
DRAFT_NOT_CURRENT = "DRAFT_NOT_CURRENT"
INVALID_DRAFT_STATE = "INVALID_DRAFT_STATE"
VERSION_NUMBER_CONFLICT = "VERSION_NUMBER_CONFLICT"
RESTORE_SOURCE_INVALID = "RESTORE_SOURCE_INVALID"
RESTORE_SOURCE_WRONG_ARTICLE = "RESTORE_SOURCE_WRONG_ARTICLE"
FEEDBACK_INVALID_INPUT = "FEEDBACK_INVALID_INPUT"
FEEDBACK_ARTICLE_NOT_READABLE = "FEEDBACK_ARTICLE_NOT_READABLE"

_MAX_KB_NUMBER = 999_999
_REQUIRED_PERMISSIONS = (
    "knowledge.view_knowledgespace",
    "knowledge.view_category",
    "knowledge.add_article",
    "knowledge.change_article",
    "knowledge.view_article",
    "knowledge.add_articleversion",
    "knowledge.change_articleversion",
    "knowledge.view_articleversion",
)
_EDITOR_ROLE_NAME = SYSTEM_ROLE_BY_CODE[ROLE_EDITOR].name
_ADMIN_ROLE_NAME = SYSTEM_ROLE_BY_CODE[ROLE_KNOWLEDGE_ADMIN].name
_VERSION_WRITE_REQUIRED_PERMISSIONS = (
    "knowledge.view_article",
    "knowledge.change_article",
    "knowledge.view_articleversion",
    "knowledge.change_articleversion",
)
_MANUAL_SAVE_REQUIRED_PERMISSIONS = (
    *_VERSION_WRITE_REQUIRED_PERMISSIONS,
    "knowledge.add_articleversion",
)
_RESTORE_SOURCE_STATUSES = (
    VersionStatus.SAVED,
    VersionStatus.IN_REVIEW,
    VersionStatus.REJECTED,
    VersionStatus.PUBLISHED,
    VersionStatus.SUPERSEDED,
)


class KnowledgeServiceError(Exception):
    """知识写入失败的公共业务异常；公开消息不得包含数据库内部信息。"""

    def __init__(self, code: str, message: str):
        self.code = code
        self.public_message = message
        super().__init__(message)


class ArticleCreationError(KnowledgeServiceError):
    """创建失败的稳定业务异常；保持 Task 12C 接口兼容。"""


class ArticleVersionWriteError(KnowledgeServiceError):
    """版本写入失败的稳定业务异常。"""


class EmployeeFeedbackError(KnowledgeServiceError):
    """员工知识反馈被安全拒绝时使用的稳定业务异常。"""


def submit_employee_feedback(*, user, kb_no: str, outcome: str) -> tuple[FeedbackRecord, bool]:
    """为有权员工写入当前已发布版本的幂等反馈。"""
    if outcome not in FeedbackOutcome.values:
        raise EmployeeFeedbackError(FEEDBACK_INVALID_INPUT, "反馈结果无效。")

    from apps.knowledge.readers import employee_visible_articles

    with transaction.atomic():
        article = (
            employee_visible_articles(user, base=Article.objects.filter(kb_no=kb_no))
            .select_for_update()
            .first()
        )
        if article is None or article.current_published_version_id is None:
            raise EmployeeFeedbackError(FEEDBACK_ARTICLE_NOT_READABLE, "未找到可查看的知识。")
        return FeedbackRecord.objects.get_or_create(
            article=article,
            article_version=article.current_published_version,
            user=user,
            outcome=outcome,
        )


def _raise_invalid(message: str) -> None:
    raise ArticleCreationError(ARTICLE_CREATE_INVALID_INPUT, message)


def _raise_version_write_invalid(message: str) -> None:
    raise ArticleVersionWriteError(ARTICLE_VERSION_WRITE_INVALID_INPUT, message)


def _validate_editable_version_fields(
    *,
    title,
    summary,
    applicable_scope,
    change_summary,
    raise_invalid,
) -> None:
    for value, field_name, max_length in (
        (title, "标题", 60),
        (summary, "摘要", 500),
        (change_summary, "版本说明", 500),
    ):
        if not isinstance(value, str) or not value.strip():
            raise_invalid(f"{field_name}不能为空。")
        if len(value) > max_length:
            raise_invalid(f"{field_name}超过最大长度。")

    if not isinstance(applicable_scope, dict):
        raise_invalid("适用范围必须是对象。")
    try:
        json.dumps(applicable_scope)
    except (TypeError, ValueError) as exc:
        try:
            raise_invalid("适用范围不是有效的 JSON 对象。")
        except KnowledgeServiceError as error:
            raise error from exc


def _build_validated_body(
    *,
    body_text,
    structured_content,
    allowed_media_link_ids,
    raise_invalid,
) -> tuple[dict, str]:
    try:
        body, body_plaintext = build_body_content(
            body_text=body_text,
            structured_content=structured_content,
        )
        referenced_ids = richtext_media_link_ids(body)
        if allowed_media_link_ids is not None and not referenced_ids.issubset(
            allowed_media_link_ids
        ):
            raise ValueError("富文本图片必须属于当前草稿版本且已通过扫描。")
        return body, body_plaintext
    except ValueError as exc:
        try:
            raise_invalid(str(exc))
        except KnowledgeServiceError as error:
            raise error from exc


def _validate_scalar_inputs(
    *,
    article_type: str,
    title: str,
    summary: str,
    applicable_scope: dict[str, object],
    body_text: str,
    structured_content: dict | None,
    allowed_media_link_ids: set,
    change_summary: str,
    review_due_at: datetime,
    audience_policy: str | None,
    effective_at: datetime | None,
) -> tuple[dict[str, str], str]:
    if article_type not in ArticleType.values:
        _raise_invalid("文章类型无效。")
    if audience_policy is not None and audience_policy not in AudiencePolicy.values:
        _raise_invalid("内容受众策略无效。")

    _validate_editable_version_fields(
        title=title,
        summary=summary,
        applicable_scope=applicable_scope,
        change_summary=change_summary,
        raise_invalid=_raise_invalid,
    )

    if not isinstance(review_due_at, datetime) or not timezone.is_aware(review_due_at):
        _raise_invalid("复审截止时间必须是带时区的日期时间。")
    if effective_at is not None and (
        not isinstance(effective_at, datetime) or not timezone.is_aware(effective_at)
    ):
        _raise_invalid("生效时间必须是带时区的日期时间。")

    return _build_validated_body(
        body_text=body_text,
        structured_content=structured_content,
        allowed_media_link_ids=allowed_media_link_ids,
        raise_invalid=_raise_invalid,
    )


def _saved_instance(value, model) -> bool:
    return isinstance(value, model) and value.pk is not None and not value._state.adding


def _resolve_writer_actor(
    *,
    actor,
    user_query,
    required_permissions,
    error_type,
    error_code,
    public_message,
) -> tuple[User, bool, bool]:
    if not _saved_instance(actor, User) or not actor.is_authenticated:
        raise error_type(error_code, public_message)

    try:
        current_actor = user_query.get(pk=actor.pk)
    except User.DoesNotExist as exc:
        raise error_type(error_code, public_message) from exc

    if not current_actor.is_active or current_actor.account_status != AccountStatus.ACTIVE:
        raise error_type(error_code, public_message)

    if has_product_role_history(user=current_actor):
        if not has_management_portal_access(user=current_actor):
            raise error_type(error_code, public_message)
        # 不调用 User.has_perms()：Django 技术超级用户会由该 API 隐式放行，
        # 而 V1.2 产品端要求真实、可撤销的操作 Permission。
        required = set(required_permissions)
        actual = {
            ".".join(permission)
            for permission in Permission.objects.filter(
                Q(user=current_actor) | Q(group__user=current_actor)
            ).values_list("content_type__app_label", "codename")
        }
        if not required.issubset(actual):
            raise error_type(error_code, public_message)
        # 新产品资格不携带旧对象范围旁路；后续由活动 Scope 过滤。
        return current_actor, False, True

    # V12-10 真实迁移前，未进入新授权体系的既有编辑/审核兼容账号继续
    # 按原合同工作；它们永远不能据此被识别为 V1.2 产品管理员。
    role_names = set(
        current_actor.groups.filter(name__in=(_EDITOR_ROLE_NAME, _ADMIN_ROLE_NAME)).values_list(
            "name", flat=True
        )
    )
    is_admin = _ADMIN_ROLE_NAME in role_names
    is_editor = _EDITOR_ROLE_NAME in role_names
    if not (is_admin or is_editor) or not current_actor.has_perms(required_permissions):
        raise error_type(error_code, public_message)
    return current_actor, is_admin, is_editor


def _resolve_creation_context(
    *,
    actor,
    space,
    category,
    owner,
    audience_policy,
    lock: bool,
) -> tuple[User, KnowledgeSpace, Category, User, str]:
    # 保持 Task 12C 的失败优先级：无效 actor 必须先于对象输入被拒绝。
    if not _saved_instance(actor, User) or not actor.is_authenticated:
        raise ArticleCreationError(
            ARTICLE_CREATE_PERMISSION_DENIED,
            "没有创建文章的权限。",
        )
    if not _saved_instance(space, KnowledgeSpace) or not _saved_instance(category, Category):
        _raise_invalid("知识空间或分类无效。")

    user_query = User.objects
    space_query = KnowledgeSpace.objects
    category_query = Category.objects
    if lock:
        user_query = user_query.select_for_update()
        space_query = space_query.select_for_update()
        category_query = category_query.select_for_update()

    current_actor, is_admin, _is_editor = _resolve_writer_actor(
        actor=actor,
        user_query=user_query,
        required_permissions=_REQUIRED_PERMISSIONS,
        error_type=ArticleCreationError,
        error_code=ARTICLE_CREATE_PERMISSION_DENIED,
        public_message="没有创建文章的权限。",
    )

    try:
        current_space = space_query.get(pk=space.pk)
        current_category = category_query.get(pk=category.pk)
    except (KnowledgeSpace.DoesNotExist, Category.DoesNotExist) as exc:
        raise ArticleCreationError(
            ARTICLE_CREATE_INVALID_INPUT,
            "知识空间或分类无效。",
        ) from exc

    if not current_space.is_active:
        _raise_invalid("知识空间未启用。")
    if has_product_role_history(
        user=current_actor
    ) and current_space.pk not in active_management_scope_ids(user=current_actor):
        raise ArticleCreationError(
            ARTICLE_CREATE_PERMISSION_DENIED,
            "没有创建文章的权限。",
        )
    if current_category.space_id != current_space.pk:
        raise ArticleCreationError(
            SPACE_CATEGORY_MISMATCH,
            "业务分类不属于所选知识空间。",
        )
    if not current_category.is_active:
        _raise_invalid("业务分类未启用。")

    # V1.2 产品管理员的创建范围已由有效 Space Scope 在上方收窄，不能再以
    # 旧“空间负责人”合同阻止其在获授空间创建知识。产品端也不提供任意指定
    # 负责人的旁路：未显式指定时只能由当前管理员成为负责人。
    product_managed_actor = has_product_role_history(user=current_actor)
    if is_admin or product_managed_actor:
        requested_owner = current_actor if owner is None else owner
        if not _saved_instance(requested_owner, User):
            _raise_invalid("知识负责人无效。")
        if product_managed_actor and requested_owner.pk != current_actor.pk:
            raise ArticleCreationError(
                ARTICLE_CREATE_PERMISSION_DENIED,
                "产品管理员不能指定其他知识负责人。",
            )
        try:
            current_owner = user_query.get(pk=requested_owner.pk)
        except User.DoesNotExist as exc:
            raise ArticleCreationError(
                ARTICLE_CREATE_INVALID_INPUT,
                "知识负责人无效。",
            ) from exc
        if not current_owner.is_active or current_owner.account_status != AccountStatus.ACTIVE:
            _raise_invalid("知识负责人不是有效账号。")
    else:
        if current_space.owner_id != current_actor.pk:
            raise ArticleCreationError(
                ARTICLE_CREATE_PERMISSION_DENIED,
                "没有在该知识空间创建文章的权限。",
            )
        current_owner = current_actor

    resolved_policy = audience_policy or current_space.default_audience_policy
    if resolved_policy not in AudiencePolicy.values:
        _raise_invalid("内容受众策略无效。")
    return current_actor, current_space, current_category, current_owner, resolved_policy


def _create_in_transaction(
    *,
    actor,
    space,
    category,
    article_type,
    title,
    summary,
    applicable_scope,
    body,
    body_plaintext,
    change_summary,
    review_due_at,
    owner,
    audience_policy,
    effective_at,
) -> tuple[Article, ArticleVersion]:
    with transaction.atomic():
        try:
            counter = KnowledgeNumberCounter.objects.select_for_update().get(pk=1)
        except KnowledgeNumberCounter.DoesNotExist as exc:
            raise ArticleCreationError(
                KNOWLEDGE_NUMBER_COUNTER_MISSING,
                "知识编号计数器缺失，已拒绝创建文章。",
            ) from exc

        current_actor, current_space, current_category, current_owner, resolved_policy = (
            _resolve_creation_context(
                actor=actor,
                space=space,
                category=category,
                owner=owner,
                audience_policy=audience_policy,
                lock=True,
            )
        )

        number = counter.next_value
        if not isinstance(number, int) or isinstance(number, bool) or number < 1:
            raise ArticleCreationError(
                COUNTER_OUT_OF_SYNC,
                "知识编号计数器状态异常，已拒绝创建文章。",
            )
        if number > _MAX_KB_NUMBER:
            raise ArticleCreationError(
                KB_NUMBER_EXHAUSTED,
                "六位知识编号已耗尽，已拒绝创建文章。",
            )

        kb_no = f"KB-{number:06d}"
        if Article.objects.filter(kb_no=kb_no).exists():
            raise ArticleCreationError(
                COUNTER_OUT_OF_SYNC,
                "知识编号计数器与现有文章不一致，已拒绝创建文章。",
            )

        article = Article(
            kb_no=kb_no,
            title=title,
            space=current_space,
            category=current_category,
            article_type=article_type,
            audience_policy=resolved_policy,
            owner=current_owner,
            article_status=ArticleStatus.ACTIVE,
            effective_at=effective_at,
            review_due_at=review_due_at,
            current_published_version=None,
            latest_working_version=None,
            created_by=current_actor,
            updated_by=current_actor,
        )
        article.full_clean()
        article.save(force_insert=True)

        draft = ArticleVersion(
            article=article,
            version_no=1,
            status=VersionStatus.DRAFT,
            lock_version=1,
            title=title,
            summary=summary,
            applicable_scope=applicable_scope,
            body=body,
            body_plaintext=body_plaintext,
            change_summary=change_summary,
            restored_from_version=None,
            created_by=current_actor,
            submitted_by=None,
            submitted_at=None,
            published_at=None,
        )
        draft.full_clean()
        draft.save(force_insert=True)

        article.latest_working_version = draft
        article.full_clean()
        if (
            article.latest_working_version.article_id != article.pk
            or article.latest_working_version.status != VersionStatus.DRAFT
            or article.current_published_version_id is not None
        ):
            raise ArticleCreationError(
                MODEL_CONSISTENCY_FAILED,
                "文章工作版本未通过一致性校验。",
            )
        article.save(update_fields=("latest_working_version", "updated_at"))

        counter.next_value = number + 1
        counter.save(update_fields=("next_value", "updated_at"))
        return article, draft


def create_article(
    *,
    actor,
    space,
    category,
    article_type,
    title,
    summary,
    applicable_scope,
    body_text,
    change_summary,
    review_due_at,
    owner=None,
    audience_policy=None,
    effective_at=None,
    structured_content=None,
) -> tuple[Article, ArticleVersion]:
    """原子创建 Article、首个 DRAFT、工作指针并推进全局 KB 编号。"""
    body, body_plaintext = _validate_scalar_inputs(
        article_type=article_type,
        title=title,
        summary=summary,
        applicable_scope=applicable_scope,
        body_text=body_text,
        structured_content=structured_content,
        allowed_media_link_ids=set(),
        change_summary=change_summary,
        review_due_at=review_due_at,
        audience_policy=audience_policy,
        effective_at=effective_at,
    )
    try:
        _resolve_creation_context(
            actor=actor,
            space=space,
            category=category,
            owner=owner,
            audience_policy=audience_policy,
            lock=False,
        )
        return _create_in_transaction(
            actor=actor,
            space=space,
            category=category,
            article_type=article_type,
            title=title,
            summary=summary,
            applicable_scope=applicable_scope,
            body=body,
            body_plaintext=body_plaintext,
            change_summary=change_summary,
            review_due_at=review_due_at,
            owner=owner,
            audience_policy=audience_policy,
            effective_at=effective_at,
        )
    except ArticleCreationError:
        raise
    except ValidationError as exc:
        raise ArticleCreationError(
            MODEL_CONSISTENCY_FAILED,
            "文章数据未通过一致性校验。",
        ) from exc
    except DatabaseError as exc:
        raise ArticleCreationError(
            DATABASE_WRITE_FAILED,
            "文章创建失败，请稍后重试。",
        ) from exc


def _validate_article_version_write_access(
    *,
    actor: User,
    article: Article,
    is_admin: bool,
) -> None:
    if not article.space.is_active:
        _raise_version_write_invalid("文章所属知识空间未启用。")
    if not _has_article_version_object_access(
        actor=actor,
        article=article,
        is_admin=is_admin,
    ):
        raise ArticleVersionWriteError(
            DRAFT_NOT_FOUND_OR_INACCESSIBLE,
            "草稿不存在或不可访问。",
        )


def _has_article_version_object_access(*, actor: User, article: Article, is_admin: bool) -> bool:
    if has_product_role_history(user=actor):
        # V1.2 产品端不保留作者、空间负责人或旧管理员组的隐式对象旁路。
        return article.space_id in active_management_scope_ids(user=actor)
    return is_admin or article.owner_id == actor.pk or article.space.owner_id == actor.pk


def _resolve_article_version_write_context(
    *,
    actor,
    article,
    required_permissions=_VERSION_WRITE_REQUIRED_PERMISSIONS,
) -> tuple[User, Article, bool]:
    current_actor, is_admin, _is_editor = _resolve_writer_actor(
        actor=actor,
        user_query=User.objects,
        required_permissions=required_permissions,
        error_type=ArticleVersionWriteError,
        error_code=ARTICLE_VERSION_WRITE_PERMISSION_DENIED,
        public_message="没有保存文章草稿的权限。",
    )
    if not _saved_instance(article, Article):
        raise ArticleVersionWriteError(
            DRAFT_NOT_FOUND_OR_INACCESSIBLE,
            "草稿不存在或不可访问。",
        )

    try:
        current_article = Article.objects.select_related("space").get(pk=article.pk)
    except Article.DoesNotExist as exc:
        raise ArticleVersionWriteError(
            DRAFT_NOT_FOUND_OR_INACCESSIBLE,
            "草稿不存在或不可访问。",
        ) from exc

    _validate_article_version_write_access(
        actor=current_actor,
        article=current_article,
        is_admin=is_admin,
    )
    return current_actor, current_article, is_admin


def _normalize_draft_id(draft_id):
    try:
        return ArticleVersion._meta.pk.to_python(draft_id)
    except (TypeError, ValueError, ValidationError) as exc:
        raise ArticleVersionWriteError(
            DRAFT_NOT_FOUND_OR_INACCESSIBLE,
            "草稿不存在或不可访问。",
        ) from exc


def _normalize_restore_source_id(source_version_id):
    try:
        return ArticleVersion._meta.pk.to_python(source_version_id)
    except (TypeError, ValueError, ValidationError) as exc:
        raise ArticleVersionWriteError(
            RESTORE_SOURCE_INVALID,
            "历史版本不存在或不可恢复。",
        ) from exc


def _validate_version_write_inputs(
    *,
    draft_id,
    expected_lock_version,
    title,
    summary,
    applicable_scope,
    body_text,
    structured_content,
    allowed_media_link_ids,
    change_summary,
):
    if (
        not isinstance(expected_lock_version, int)
        or isinstance(expected_lock_version, bool)
        or expected_lock_version < 1
    ):
        _raise_version_write_invalid("草稿锁版本必须是正整数。")
    _validate_editable_version_fields(
        title=title,
        summary=summary,
        applicable_scope=applicable_scope,
        change_summary=change_summary,
        raise_invalid=_raise_version_write_invalid,
    )
    body, body_plaintext = _build_validated_body(
        body_text=body_text,
        structured_content=structured_content,
        allowed_media_link_ids=allowed_media_link_ids,
        raise_invalid=_raise_version_write_invalid,
    )
    return _normalize_draft_id(draft_id), body, body_plaintext


def _active_clean_image_link_ids(*, draft_id) -> set:
    """Only current-version, scanned-clean image links may be referenced by rich JSON."""

    return set(
        ArticleVersionMedia.objects.filter(
            article_version_id=draft_id,
            is_active=True,
            asset__kind=MediaKind.IMAGE,
            asset__scan_status=MediaScanStatus.CLEAN,
        ).values_list("pk", flat=True)
    )


def _lock_article_for_version_write(
    *,
    current_article: Article,
    current_actor: User,
    is_admin: bool,
) -> Article:
    try:
        locked_article = (
            Article.objects.select_for_update().select_related("space").get(pk=current_article.pk)
        )
    except Article.DoesNotExist as exc:
        raise ArticleVersionWriteError(
            DRAFT_NOT_FOUND_OR_INACCESSIBLE,
            "草稿不存在或不可访问。",
        ) from exc

    _validate_article_version_write_access(
        actor=current_actor,
        article=locked_article,
        is_admin=is_admin,
    )
    return locked_article


def _lock_current_draft(
    *,
    locked_article: Article,
    draft_id,
    expected_lock_version: int,
) -> ArticleVersion:
    if locked_article.latest_working_version_id != draft_id:
        if ArticleVersion.objects.filter(
            pk=draft_id,
            article_id=locked_article.pk,
        ).exists():
            raise ArticleVersionWriteError(
                DRAFT_NOT_CURRENT,
                "该版本已不是当前工作草稿。",
            )
        raise ArticleVersionWriteError(
            DRAFT_NOT_FOUND_OR_INACCESSIBLE,
            "草稿不存在或不可访问。",
        )

    try:
        draft = ArticleVersion.objects.select_for_update().get(
            pk=draft_id,
            article_id=locked_article.pk,
        )
    except ArticleVersion.DoesNotExist as exc:
        raise ArticleVersionWriteError(
            DRAFT_NOT_FOUND_OR_INACCESSIBLE,
            "草稿不存在或不可访问。",
        ) from exc

    if draft.status != VersionStatus.DRAFT:
        raise ArticleVersionWriteError(
            INVALID_DRAFT_STATE,
            "该版本不是可编辑草稿。",
        )
    if draft.lock_version != expected_lock_version:
        raise ArticleVersionWriteError(
            DRAFT_CONFLICT,
            "草稿已被其他操作更新，请刷新后重试。",
        )
    return draft


def _freeze_current_draft(
    *,
    draft: ArticleVersion,
    title: str,
    summary: str,
    applicable_scope: dict,
    body: dict,
    body_plaintext: str,
    change_summary: str,
    proposed_category: Category | None,
) -> ArticleVersion:
    draft.title = title
    draft.summary = summary
    draft.applicable_scope = applicable_scope
    draft.body = body
    draft.body_plaintext = body_plaintext
    draft.change_summary = change_summary
    draft.proposed_category = proposed_category
    draft.lock_version += 1
    draft.status = VersionStatus.SAVED
    draft.submitted_by = None
    draft.submitted_at = None
    draft.published_at = None
    draft.full_clean()
    draft.save(
        update_fields=(
            "title",
            "summary",
            "applicable_scope",
            "body",
            "body_plaintext",
            "change_summary",
            "proposed_category",
            "lock_version",
            "status",
            "submitted_by",
            "submitted_at",
            "published_at",
            "updated_at",
        )
    )
    return draft


def _next_article_version_no(*, locked_article: Article) -> int:
    max_version_no = locked_article.versions.aggregate(max_no=Max("version_no"))["max_no"]
    if not isinstance(max_version_no, int) or isinstance(max_version_no, bool):
        raise ArticleVersionWriteError(
            MODEL_CONSISTENCY_FAILED,
            "文章版本号未通过一致性校验。",
        )
    return max_version_no + 1


def _insert_new_draft(*, new_draft: ArticleVersion) -> ArticleVersion:
    new_draft.full_clean(validate_unique=False, validate_constraints=False)
    try:
        new_draft.save(force_insert=True)
    except IntegrityError as exc:
        raise ArticleVersionWriteError(
            VERSION_NUMBER_CONFLICT,
            "文章版本号冲突，已拒绝保存。",
        ) from exc
    return new_draft


def _switch_latest_working_version(
    *,
    locked_article: Article,
    new_draft: ArticleVersion,
    current_actor: User,
    published_version_id,
) -> None:
    locked_article.latest_working_version = new_draft
    locked_article.updated_by = current_actor
    locked_article.full_clean()
    current_published_version_id = (
        Article.objects.filter(pk=locked_article.pk)
        .values_list(
            "current_published_version_id",
            flat=True,
        )
        .get()
    )
    if current_published_version_id != published_version_id:
        raise ArticleVersionWriteError(
            MODEL_CONSISTENCY_FAILED,
            "文章发布版本指针未通过一致性校验。",
        )
    locked_article.save(
        update_fields=(
            "latest_working_version",
            "updated_by",
            "updated_at",
        )
    )


def _raise_cas_zero_result(*, article: Article, draft_id, expected_lock_version: int) -> None:
    snapshot = (
        ArticleVersion.objects.filter(pk=draft_id, article_id=article.pk)
        .annotate(current_draft_id=F("article__latest_working_version_id"))
        .values("status", "lock_version", "current_draft_id")
        .first()
    )
    if snapshot is None:
        raise ArticleVersionWriteError(
            DRAFT_NOT_FOUND_OR_INACCESSIBLE,
            "草稿不存在或不可访问。",
        )
    if snapshot["current_draft_id"] != draft_id:
        raise ArticleVersionWriteError(
            DRAFT_NOT_CURRENT,
            "该版本已不是当前工作草稿。",
        )
    if snapshot["status"] != VersionStatus.DRAFT:
        raise ArticleVersionWriteError(
            INVALID_DRAFT_STATE,
            "该版本不是可编辑草稿。",
        )
    if snapshot["lock_version"] != expected_lock_version:
        raise ArticleVersionWriteError(
            DRAFT_CONFLICT,
            "草稿已被其他操作更新，请刷新后重试。",
        )
    raise ArticleVersionWriteError(
        DRAFT_CONFLICT,
        "草稿状态已发生变化，请刷新后重试。",
    )


def _autosave_draft(
    *,
    actor,
    article,
    draft_id,
    expected_lock_version,
    title,
    summary,
    applicable_scope,
    body_text,
    change_summary,
    proposed_category=None,
    structured_content=None,
) -> ArticleVersion:
    _current_actor, current_article, _is_admin = _resolve_article_version_write_context(
        actor=actor,
        article=article,
    )
    normalized_draft_id, body, body_plaintext = _validate_version_write_inputs(
        draft_id=draft_id,
        expected_lock_version=expected_lock_version,
        title=title,
        summary=summary,
        applicable_scope=applicable_scope,
        body_text=body_text,
        structured_content=structured_content,
        allowed_media_link_ids=_active_clean_image_link_ids(draft_id=draft_id),
        change_summary=change_summary,
    )
    with transaction.atomic():
        # PostgreSQL compiles a related-field condition in QuerySet.update() as
        # a subquery. Under a concurrent write, that subquery can select the
        # draft before it waits for the row lock, so it cannot guard the
        # Article pointer and draft lock version together as a CAS operation.
        locked_article = _lock_article_for_version_write(
            current_article=current_article,
            current_actor=_current_actor,
            is_admin=_is_admin,
        )
        draft = _lock_current_draft(
            locked_article=locked_article,
            draft_id=normalized_draft_id,
            expected_lock_version=expected_lock_version,
        )
        if proposed_category is not None and (
            not isinstance(proposed_category, Category)
            or proposed_category.pk is None
            or proposed_category.space_id != locked_article.space_id
            or not proposed_category.is_active
        ):
            _raise_version_write_invalid("拟变更分类必须是当前知识空间内的有效分类。")

        draft.title = title
        draft.summary = summary
        draft.applicable_scope = applicable_scope
        draft.body = body
        draft.body_plaintext = body_plaintext
        draft.change_summary = change_summary
        draft.proposed_category_id = (
            proposed_category.pk
            if proposed_category is not None and proposed_category.pk != locked_article.category_id
            else None
        )
        draft.lock_version += 1
        draft.full_clean()
        draft.save(
            update_fields=(
                "title",
                "summary",
                "applicable_scope",
                "body",
                "body_plaintext",
                "change_summary",
                "proposed_category",
                "lock_version",
                "updated_at",
            )
        )
        return draft


def autosave_draft(
    *,
    actor,
    article,
    draft_id,
    expected_lock_version,
    title,
    summary,
    applicable_scope,
    body_text,
    change_summary,
    proposed_category=None,
    structured_content=None,
) -> ArticleVersion:
    """使用乐观锁原地更新当前 DRAFT；不创建版本或写入 Article。"""
    try:
        return _autosave_draft(
            actor=actor,
            article=article,
            draft_id=draft_id,
            expected_lock_version=expected_lock_version,
            title=title,
            summary=summary,
            applicable_scope=applicable_scope,
            body_text=body_text,
            structured_content=structured_content,
            change_summary=change_summary,
            proposed_category=proposed_category,
        )
    except ArticleVersionWriteError:
        raise
    except ValidationError as exc:
        raise ArticleVersionWriteError(
            MODEL_CONSISTENCY_FAILED,
            "草稿数据未通过一致性校验。",
        ) from exc
    except DatabaseError as exc:
        raise ArticleVersionWriteError(
            DATABASE_WRITE_FAILED,
            "草稿保存失败，请稍后重试。",
        ) from exc


def _manual_save_draft(
    *,
    actor,
    article,
    draft_id,
    expected_lock_version,
    title,
    summary,
    applicable_scope,
    body_text,
    change_summary,
    proposed_category=None,
    structured_content=None,
) -> tuple[ArticleVersion, ArticleVersion]:
    current_actor, current_article, is_admin = _resolve_article_version_write_context(
        actor=actor,
        article=article,
        required_permissions=_MANUAL_SAVE_REQUIRED_PERMISSIONS,
    )
    normalized_draft_id, body, body_plaintext = _validate_version_write_inputs(
        draft_id=draft_id,
        expected_lock_version=expected_lock_version,
        title=title,
        summary=summary,
        applicable_scope=applicable_scope,
        body_text=body_text,
        structured_content=structured_content,
        allowed_media_link_ids=_active_clean_image_link_ids(draft_id=draft_id),
        change_summary=change_summary,
    )

    with transaction.atomic():
        locked_article = _lock_article_for_version_write(
            current_article=current_article,
            current_actor=current_actor,
            is_admin=is_admin,
        )
        published_version_id = locked_article.current_published_version_id
        saved_version = _lock_current_draft(
            locked_article=locked_article,
            draft_id=normalized_draft_id,
            expected_lock_version=expected_lock_version,
        )
        if proposed_category is not None and (
            not isinstance(proposed_category, Category)
            or proposed_category.pk is None
            or proposed_category.space_id != locked_article.space_id
            or not proposed_category.is_active
        ):
            _raise_version_write_invalid("拟变更分类必须是当前知识空间内的有效分类。")
        _freeze_current_draft(
            draft=saved_version,
            title=title,
            summary=summary,
            applicable_scope=applicable_scope,
            body=body,
            body_plaintext=body_plaintext,
            change_summary=change_summary,
            proposed_category=(
                None
                if proposed_category is None or proposed_category.pk == locked_article.category_id
                else proposed_category
            ),
        )

        new_draft = ArticleVersion(
            article=locked_article,
            version_no=_next_article_version_no(locked_article=locked_article),
            status=VersionStatus.DRAFT,
            lock_version=1,
            title=saved_version.title,
            summary=saved_version.summary,
            applicable_scope=deepcopy(saved_version.applicable_scope),
            body=deepcopy(saved_version.body),
            body_plaintext=saved_version.body_plaintext,
            change_summary=f"基于已保存版本 v{saved_version.version_no} 继续编辑",
            proposed_category=saved_version.proposed_category,
            restored_from_version=None,
            created_by=current_actor,
            submitted_by=None,
            submitted_at=None,
            published_at=None,
        )
        _insert_new_draft(new_draft=new_draft)
        from apps.knowledge.media_services import copy_active_media_links

        link_id_map = copy_active_media_links(source=saved_version, destination=new_draft)
        referenced_media = richtext_media_link_ids(saved_version.body)
        if not referenced_media.issubset(link_id_map):
            raise ArticleVersionWriteError(
                MODEL_CONSISTENCY_FAILED,
                "保存版本的图片关联不完整，未创建后续草稿。",
            )
        new_draft.body = remap_richtext_media_links(saved_version.body, link_id_map)
        new_draft.save(update_fields=("body", "updated_at"))
        _switch_latest_working_version(
            locked_article=locked_article,
            new_draft=new_draft,
            current_actor=current_actor,
            published_version_id=published_version_id,
        )
        return saved_version, new_draft


def manual_save_draft(
    *,
    actor,
    article,
    draft_id,
    expected_lock_version,
    title,
    summary,
    applicable_scope,
    body_text,
    change_summary,
    proposed_category=None,
    structured_content=None,
) -> tuple[ArticleVersion, ArticleVersion]:
    """冻结当前 DRAFT 为 SAVED，并在同一事务创建下一工作 DRAFT。"""
    try:
        return _manual_save_draft(
            actor=actor,
            article=article,
            draft_id=draft_id,
            expected_lock_version=expected_lock_version,
            title=title,
            summary=summary,
            applicable_scope=applicable_scope,
            body_text=body_text,
            structured_content=structured_content,
            change_summary=change_summary,
            proposed_category=proposed_category,
        )
    except ArticleVersionWriteError:
        raise
    except ValidationError as exc:
        raise ArticleVersionWriteError(
            MODEL_CONSISTENCY_FAILED,
            "草稿数据未通过一致性校验。",
        ) from exc
    except DatabaseError as exc:
        raise ArticleVersionWriteError(
            DATABASE_WRITE_FAILED,
            "草稿保存失败，请稍后重试。",
        ) from exc


def _restore_article_version(
    *,
    actor,
    article,
    source_version_id,
    draft_id,
    expected_lock_version,
    current_title,
    current_summary,
    current_applicable_scope,
    current_body_text,
    current_change_summary,
) -> ArticleVersion:
    normalized_draft_id, current_body, current_body_plaintext = _validate_version_write_inputs(
        draft_id=draft_id,
        expected_lock_version=expected_lock_version,
        title=current_title,
        summary=current_summary,
        applicable_scope=current_applicable_scope,
        body_text=current_body_text,
        structured_content=None,
        allowed_media_link_ids=set(),
        change_summary=current_change_summary,
    )
    normalized_source_id = _normalize_restore_source_id(source_version_id)
    current_actor, current_article, is_admin = _resolve_article_version_write_context(
        actor=actor,
        article=article,
        required_permissions=_MANUAL_SAVE_REQUIRED_PERMISSIONS,
    )

    with transaction.atomic():
        locked_article = _lock_article_for_version_write(
            current_article=current_article,
            current_actor=current_actor,
            is_admin=is_admin,
        )
        published_version_id = locked_article.current_published_version_id
        current_draft = _lock_current_draft(
            locked_article=locked_article,
            draft_id=normalized_draft_id,
            expected_lock_version=expected_lock_version,
        )

        try:
            source_version = ArticleVersion.objects.get(pk=normalized_source_id)
        except ArticleVersion.DoesNotExist as exc:
            raise ArticleVersionWriteError(
                RESTORE_SOURCE_INVALID,
                "历史版本不存在或不可恢复。",
            ) from exc
        if source_version.article_id != locked_article.pk:
            raise ArticleVersionWriteError(
                RESTORE_SOURCE_WRONG_ARTICLE,
                "历史版本不存在或不可恢复。",
            )
        if source_version.status not in _RESTORE_SOURCE_STATUSES:
            raise ArticleVersionWriteError(
                RESTORE_SOURCE_INVALID,
                "历史版本不存在或不可恢复。",
            )

        _freeze_current_draft(
            draft=current_draft,
            title=current_title,
            summary=current_summary,
            applicable_scope=current_applicable_scope,
            body=current_body,
            body_plaintext=current_body_plaintext,
            change_summary=current_change_summary,
            proposed_category=current_draft.proposed_category,
        )
        new_draft = ArticleVersion(
            article=locked_article,
            version_no=_next_article_version_no(locked_article=locked_article),
            status=VersionStatus.DRAFT,
            lock_version=1,
            title=source_version.title,
            summary=source_version.summary,
            applicable_scope=deepcopy(source_version.applicable_scope),
            body=deepcopy(source_version.body),
            body_plaintext=source_version.body_plaintext,
            change_summary=f"从版本 v{source_version.version_no} 恢复",
            proposed_category=source_version.proposed_category,
            restored_from_version=source_version,
            created_by=current_actor,
            submitted_by=None,
            submitted_at=None,
            published_at=None,
        )
        _insert_new_draft(new_draft=new_draft)
        from apps.knowledge.media_services import copy_active_media_links

        link_id_map = copy_active_media_links(source=source_version, destination=new_draft)
        referenced_media = richtext_media_link_ids(source_version.body)
        if not referenced_media.issubset(link_id_map):
            raise ArticleVersionWriteError(
                MODEL_CONSISTENCY_FAILED,
                "恢复版本的图片关联不完整，未创建后续草稿。",
            )
        new_draft.body = remap_richtext_media_links(source_version.body, link_id_map)
        new_draft.save(update_fields=("body", "updated_at"))
        _switch_latest_working_version(
            locked_article=locked_article,
            new_draft=new_draft,
            current_actor=current_actor,
            published_version_id=published_version_id,
        )
        return new_draft


def restore_article_version(
    *,
    actor,
    article,
    source_version_id,
    draft_id,
    expected_lock_version,
    current_title,
    current_summary,
    current_applicable_scope,
    current_body_text,
    current_change_summary,
) -> ArticleVersion:
    """冻结当前完整 DRAFT，并从指定不可变历史版本创建全新工作 DRAFT。"""
    try:
        return _restore_article_version(
            actor=actor,
            article=article,
            source_version_id=source_version_id,
            draft_id=draft_id,
            expected_lock_version=expected_lock_version,
            current_title=current_title,
            current_summary=current_summary,
            current_applicable_scope=current_applicable_scope,
            current_body_text=current_body_text,
            current_change_summary=current_change_summary,
        )
    except ArticleVersionWriteError:
        raise
    except ValidationError as exc:
        raise ArticleVersionWriteError(
            MODEL_CONSISTENCY_FAILED,
            "版本恢复数据未通过一致性校验。",
        ) from exc
    except DatabaseError as exc:
        raise ArticleVersionWriteError(
            DATABASE_WRITE_FAILED,
            "版本恢复失败，请稍后重试。",
        ) from exc
