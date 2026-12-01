"""S04 管理端自主发布确认页必须只接线到 S03 Service。"""

from datetime import timedelta
from uuid import uuid4

from django.contrib.auth.models import Group, Permission
from django.core.management import call_command
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.accounts.roles import (
    ROLE_EDITOR,
    ROLE_KNOWLEDGE_ADMIN,
    ROLE_REVIEWER,
    SYSTEM_ROLE_BY_CODE,
)
from apps.knowledge.models import (
    Article,
    ArticleStatus,
    ArticleType,
    ArticleVersion,
    AudiencePolicy,
    Category,
    KnowledgeManagerSpaceScope,
    KnowledgeSpace,
    VersionStatus,
)
from apps.knowledge.readers import get_employee_article_detail
from apps.workflow.models import SelfPublishRecord, WorkflowOutboxEvent


class SelfPublishWebTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("sync_system_roles", verbosity=0)
        cls.manager_group = Group.objects.get(name=SYSTEM_ROLE_BY_CODE[ROLE_KNOWLEDGE_ADMIN].name)
        cls.editor_group = Group.objects.get(name=SYSTEM_ROLE_BY_CODE[ROLE_EDITOR].name)
        cls.reviewer_group = Group.objects.get(name=SYSTEM_ROLE_BY_CODE[ROLE_REVIEWER].name)
        cls.manager = User.objects.create_user(username="s04-manager")
        cls.manager.groups.add(cls.manager_group)
        cls.manager.user_permissions.add(
            Permission.objects.get(codename="self_publish_articleversion")
        )
        cls.editor = User.objects.create_user(username="s04-editor")
        cls.editor.groups.add(cls.editor_group)
        cls.reviewer = User.objects.create_user(username="s04-reviewer")
        cls.reviewer.groups.add(cls.reviewer_group)
        cls.employee = User.objects.create_user(username="s04-employee")
        cls.space = KnowledgeSpace.objects.create(
            code="s04-space", name="S04 管理空间", space_type="employee", owner=cls.manager
        )
        cls.category = Category.objects.create(space=cls.space, code="s04", name="S04 分类")
        KnowledgeManagerSpaceScope.objects.create(manager=cls.manager, space=cls.space)

    def setUp(self):
        self.article = Article.objects.create(
            kb_no=f"KB-{410000 + Article.objects.count():06d}",
            title="S04 自主发布文章",
            space=self.space,
            category=self.category,
            article_type=ArticleType.GUIDE,
            audience_policy=AudiencePolicy.ALL_EMPLOYEES,
            article_status=ArticleStatus.ACTIVE,
            owner=self.manager,
            created_by=self.manager,
            updated_by=self.manager,
            review_due_at=timezone.now() + timedelta(days=30),
        )
        self.draft = ArticleVersion.objects.create(
            article=self.article,
            version_no=1,
            status=VersionStatus.DRAFT,
            lock_version=3,
            title="S04 待发布草稿",
            summary="S04 草稿摘要",
            applicable_scope={},
            body={"format": "opsai.plaintext/1", "text": "S04 正文"},
            body_plaintext="S04 正文",
            change_summary="S04 确认发布",
            created_by=self.manager,
        )
        Article.objects.filter(pk=self.article.pk).update(latest_working_version=self.draft)
        self.url = reverse("knowledge_manage:self_publish", args=[self.article.kb_no])

    def _payload(self, **overrides):
        payload = {
            "draft_id": str(self.draft.pk),
            "expected_lock_version": str(self.draft.lock_version),
            "idempotency_key": str(uuid4()),
        }
        payload.update(overrides)
        return payload

    def test_authorized_manager_can_confirm_then_publish_through_s03_service(self):
        client = Client()
        client.force_login(self.manager)

        confirm = client.get(self.url)
        self.assertEqual(confirm.status_code, 200)
        self.assertContains(confirm, "确认自主发布")
        self.assertContains(confirm, "仅符合现有受众规则的员工")
        self.assertContains(
            client.get(reverse("knowledge_manage:edit", args=[self.article.kb_no])), "确认发布"
        )

        published = client.post(self.url, self._payload())
        self.assertEqual(published.status_code, 303)
        self.assertEqual(
            published["Location"], reverse("knowledge_manage:edit", args=[self.article.kb_no])
        )
        self.article.refresh_from_db()
        self.draft.refresh_from_db()
        self.assertEqual(self.draft.status, VersionStatus.PUBLISHED)
        self.assertEqual(self.article.current_published_version_id, self.draft.pk)
        self.assertNotEqual(self.article.latest_working_version_id, self.draft.pk)
        self.assertEqual(SelfPublishRecord.objects.filter(article_version=self.draft).count(), 1)
        self.assertEqual(WorkflowOutboxEvent.objects.filter(event_type="self_published").count(), 1)
        self.assertFalse(self.draft.review_records.exists())
        self.assertIsNotNone(get_employee_article_detail(self.employee, self.article.kb_no))

    def test_editor_reviewer_and_superuser_do_not_receive_or_bypass_publish_entry(self):
        superuser = User.objects.create_superuser(username="s04-root", password="not-used")
        for actor in (self.editor, self.reviewer, superuser):
            with self.subTest(actor=actor.username):
                client = Client()
                client.force_login(actor)
                self.assertIn(client.get(self.url).status_code, {403, 404})
                edit = client.get(reverse("knowledge_manage:edit", args=[self.article.kb_no]))
                if edit.status_code == 200:
                    self.assertNotContains(edit, "确认发布")

    def test_get_and_stale_or_forged_posts_never_publish(self):
        client = Client()
        client.force_login(self.manager)
        self.assertEqual(client.get(self.url).status_code, 200)
        self.draft.refresh_from_db()
        self.assertEqual(self.draft.status, VersionStatus.DRAFT)
        self.assertEqual(
            client.post(self.url, self._payload(draft_id=str(uuid4()))).status_code, 409
        )
        self.assertEqual(client.post(self.url, {"draft_id": str(self.draft.pk)}).status_code, 400)
        self.draft.refresh_from_db()
        self.assertEqual(self.draft.status, VersionStatus.DRAFT)
        self.assertFalse(SelfPublishRecord.objects.exists())

    def test_csrf_is_required_and_revoked_scope_is_rejected_at_post(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.manager)
        self.assertEqual(client.post(self.url, self._payload()).status_code, 403)

        scope = KnowledgeManagerSpaceScope.objects.get(manager=self.manager, space=self.space)
        scope.is_active = False
        scope.save(update_fields=["is_active"])
        normal = Client()
        normal.force_login(self.manager)
        self.assertEqual(normal.post(self.url, self._payload()).status_code, 403)
        self.draft.refresh_from_db()
        self.assertEqual(self.draft.status, VersionStatus.DRAFT)

    def test_successful_request_replay_uses_s03_idempotency_result(self):
        client = Client()
        client.force_login(self.manager)
        payload = self._payload()

        first = client.post(self.url, payload)
        self.assertEqual(first.status_code, 303)
        replay = client.post(self.url, payload)

        self.assertEqual(replay.status_code, 303)
        self.assertEqual(
            replay["Location"], reverse("knowledge_manage:edit", args=[self.article.kb_no])
        )
        self.assertEqual(SelfPublishRecord.objects.filter(article_version=self.draft).count(), 1)
        self.assertEqual(WorkflowOutboxEvent.objects.filter(event_type="self_published").count(), 1)

    def test_replay_still_rejects_revoked_or_cross_article_requests(self):
        client = Client()
        client.force_login(self.manager)
        payload = self._payload()
        self.assertEqual(client.post(self.url, payload).status_code, 303)

        scope = KnowledgeManagerSpaceScope.objects.get(manager=self.manager, space=self.space)
        scope.is_active = False
        scope.save(update_fields=["is_active"])
        self.assertEqual(client.post(self.url, payload).status_code, 403)

        other_article = Article.objects.create(
            kb_no=f"KB-{420000 + Article.objects.count():06d}",
            title="S04 另一篇文章",
            space=self.space,
            category=self.category,
            article_type=ArticleType.GUIDE,
            audience_policy=AudiencePolicy.ALL_EMPLOYEES,
            article_status=ArticleStatus.ACTIVE,
            owner=self.manager,
            created_by=self.manager,
            updated_by=self.manager,
            review_due_at=timezone.now() + timedelta(days=30),
        )
        self.assertEqual(
            client.post(
                reverse("knowledge_manage:self_publish", args=[other_article.kb_no]), payload
            ).status_code,
            404,
        )
