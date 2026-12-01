"""S03 知识管理员自主发布 Service。"""

from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from unittest import skipUnless

from django.contrib.auth.models import Group, Permission
from django.core.management import call_command
from django.db import close_old_connections, connection
from django.test import TestCase, TransactionTestCase
from django.utils import timezone

from apps.accounts.models import User
from apps.accounts.roles import ROLE_EDITOR, ROLE_KNOWLEDGE_ADMIN, SYSTEM_ROLE_BY_CODE
from apps.audit.models import AuditEvent, AuditEventType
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
from apps.knowledge.services import ArticleVersionWriteError, autosave_draft
from apps.workflow.models import SelfPublishRecord, WorkflowOutboxEvent
from apps.workflow.services import (
    SELF_PUBLISH_DRAFT_CONFLICT,
    SELF_PUBLISH_FORBIDDEN,
    SelfPublishArticleVersionError,
    self_publish_article_version,
)


class SelfPublishServiceTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("sync_system_roles", verbosity=0)
        cls.owner = User.objects.create_user(username="s03-owner")
        cls.employee = User.objects.create_user(username="s03-employee")
        cls.manager = User.objects.create_user(username="s03-manager")
        cls.manager.groups.add(
            Group.objects.get(name=SYSTEM_ROLE_BY_CODE[ROLE_KNOWLEDGE_ADMIN].name)
        )
        cls.manager.user_permissions.add(
            Permission.objects.get(codename="self_publish_articleversion")
        )
        cls.space = KnowledgeSpace.objects.create(
            code="s03", name="S03", space_type="employee", owner=cls.owner
        )
        cls.category = Category.objects.create(space=cls.space, code="s03", name="S03")
        KnowledgeManagerSpaceScope.objects.create(manager=cls.manager, space=cls.space)

    def make_draft(self, *, status=ArticleStatus.ACTIVE):
        article = Article.objects.create(
            kb_no=f"KB-{200000 + Article.objects.count():06d}",
            title="S03 草稿",
            space=self.space,
            category=self.category,
            article_type=ArticleType.GUIDE,
            audience_policy=AudiencePolicy.ALL_EMPLOYEES,
            article_status=status,
            owner=self.manager,
            created_by=self.manager,
            updated_by=self.manager,
            review_due_at=timezone.now() + timedelta(days=1),
        )
        draft = ArticleVersion.objects.create(
            article=article,
            version_no=1,
            status=VersionStatus.DRAFT,
            lock_version=1,
            title="S03 正式知识",
            summary="S03 摘要",
            applicable_scope={},
            body={"format": "opsai.plaintext/1", "text": "S03KEY 正文"},
            body_plaintext="S03KEY 正文",
            change_summary="S03 自主发布",
            created_by=self.manager,
        )
        article.latest_working_version = draft
        article.save(update_fields=("latest_working_version", "updated_at"))
        return article, draft

    def publish(self, draft, **overrides):
        kwargs = {
            "actor": self.manager,
            "version_id": draft.pk,
            "expected_lock_version": 1,
            "idempotency_key": f"s03-{draft.pk}",
        }
        kwargs.update(overrides)
        return self_publish_article_version(**kwargs)

    def test_authorized_manager_publishes_with_real_self_publish_evidence(self):
        article, draft = self.make_draft()
        result = self.publish(draft)
        draft.refresh_from_db()
        article.refresh_from_db()
        evidence = SelfPublishRecord.objects.get(article_version=draft)
        self.assertEqual(draft.status, VersionStatus.PUBLISHED)
        self.assertEqual(draft.submitted_by_id, self.manager.pk)
        self.assertEqual(evidence.publisher_id, self.manager.pk)
        self.assertFalse(draft.review_records.exists())
        self.assertEqual(article.current_published_version_id, draft.pk)
        self.assertIsNotNone(get_employee_article_detail(self.employee, article.kb_no))
        self.assertTrue(
            AuditEvent.objects.filter(
                event_type=AuditEventType.SELF_PUBLISHED, article=article
            ).exists()
        )
        self.assertTrue(
            WorkflowOutboxEvent.objects.filter(dedupe_key=f"self_published:{draft.pk}").exists()
        )
        self.assertEqual(result.published_version_id, draft.pk)

    def test_replay_has_no_duplicate_evidence_and_stale_draft_is_rejected(self):
        _article, draft = self.make_draft()
        first = self.publish(draft)
        replay = self.publish(draft)
        self.assertEqual(replay, first)
        self.assertEqual(SelfPublishRecord.objects.count(), 1)
        with self.assertRaises(SelfPublishArticleVersionError) as ctx:
            self.publish(draft, expected_lock_version=2, idempotency_key="different")
        self.assertEqual(ctx.exception.code, SELF_PUBLISH_DRAFT_CONFLICT)

    def test_republish_supersedes_existing_published_version_before_new_publish(self):
        article, initial_draft = self.make_draft()
        first = self.publish(initial_draft)
        successor = ArticleVersion.objects.get(pk=first.successor_draft_id)

        second = self.publish(successor, idempotency_key="s03-republish")

        initial_draft.refresh_from_db()
        successor.refresh_from_db()
        article.refresh_from_db()
        self.assertEqual(initial_draft.status, VersionStatus.SUPERSEDED)
        self.assertEqual(successor.status, VersionStatus.PUBLISHED)
        self.assertEqual(article.current_published_version_id, successor.pk)
        self.assertEqual(SelfPublishRecord.objects.filter(article_version=successor).count(), 1)
        self.assertEqual(second.published_version_id, successor.pk)

    def test_missing_explicit_permission_and_non_active_article_are_rejected(self):
        article, draft = self.make_draft()
        self.manager.user_permissions.clear()
        with self.assertRaises(SelfPublishArticleVersionError) as ctx:
            self.publish(draft)
        self.assertEqual(ctx.exception.code, SELF_PUBLISH_FORBIDDEN)
        self.manager.user_permissions.add(
            Permission.objects.get(codename="self_publish_articleversion")
        )
        article.article_status = ArticleStatus.ARCHIVED
        article.save(update_fields=("article_status", "updated_at"))
        with self.assertRaises(SelfPublishArticleVersionError):
            self.publish(draft, idempotency_key="archived")


@skipUnless(connection.vendor == "postgresql", "S03 PostgreSQL concurrency requires PostgreSQL.")
class SelfPublishPostgreSQLConcurrencyTests(TransactionTestCase):
    """在独立 PostgreSQL 连接中验证自主发布的锁和幂等边界。"""

    databases = {"default"}

    def setUp(self):
        call_command("sync_system_roles", verbosity=0)
        group = Group.objects.get(name=SYSTEM_ROLE_BY_CODE[ROLE_KNOWLEDGE_ADMIN].name)
        editor_group = Group.objects.get(name=SYSTEM_ROLE_BY_CODE[ROLE_EDITOR].name)
        permission = Permission.objects.get(codename="self_publish_articleversion")
        self.owner = User.objects.create_user(username="s03-pg-owner")
        self.manager_a = User.objects.create_user(username="s03-pg-manager-a")
        self.manager_b = User.objects.create_user(username="s03-pg-manager-b")
        for manager in (self.manager_a, self.manager_b):
            manager.groups.add(group)
            manager.user_permissions.add(permission)
        # The same authorized manager may also still use the retained editor workflow.
        self.manager_a.groups.add(editor_group)
        self.space = KnowledgeSpace.objects.create(
            code="s03-pg", name="S03 PostgreSQL", space_type="employee", owner=self.owner
        )
        self.category = Category.objects.create(
            space=self.space,
            code="s03-pg",
            name="S03 PostgreSQL",
        )
        for manager in (self.manager_a, self.manager_b):
            KnowledgeManagerSpaceScope.objects.create(manager=manager, space=self.space)

    def _draft(self):
        article = Article.objects.create(
            kb_no=f"KB-{300000 + Article.objects.count():06d}",
            title="S03 PostgreSQL",
            space=self.space,
            category=self.category,
            article_type=ArticleType.GUIDE,
            audience_policy=AudiencePolicy.ALL_EMPLOYEES,
            article_status=ArticleStatus.ACTIVE,
            owner=self.manager_a,
            created_by=self.manager_a,
            updated_by=self.manager_a,
            review_due_at=timezone.now() + timedelta(days=1),
        )
        draft = ArticleVersion.objects.create(
            article=article,
            version_no=1,
            status=VersionStatus.DRAFT,
            lock_version=1,
            title="S03 PostgreSQL 正式知识",
            summary="S03 PostgreSQL 摘要",
            applicable_scope={},
            body={"format": "opsai.plaintext/1", "text": "S03PG"},
            body_plaintext="S03PG",
            change_summary="S03 PostgreSQL 自主发布",
            created_by=self.manager_a,
        )
        article.latest_working_version = draft
        article.save(update_fields=("latest_working_version", "updated_at"))
        return article, draft

    def _race(self, draft, actors_and_keys):
        barrier = Barrier(len(actors_and_keys))

        def worker(actor_id, key):
            close_old_connections()
            try:
                actor = User.objects.get(pk=actor_id)
                barrier.wait(timeout=10)
                result = self_publish_article_version(
                    actor=actor,
                    version_id=draft.pk,
                    expected_lock_version=1,
                    idempotency_key=key,
                )
                return "ok", result.self_publish_record_id
            except SelfPublishArticleVersionError as exc:
                return exc.code, None
            finally:
                close_old_connections()

        with ThreadPoolExecutor(max_workers=len(actors_and_keys)) as executor:
            return list(executor.map(lambda args: worker(*args), actors_and_keys))

    def test_two_authorized_managers_have_one_terminal_publish(self):
        article, draft = self._draft()
        results = self._race(
            draft,
            ((self.manager_a.pk, "s03-pg-a"), (self.manager_b.pk, "s03-pg-b")),
        )
        self.assertEqual(sum(code == "ok" for code, _ in results), 1)
        self.assertEqual(SelfPublishRecord.objects.filter(article_version=draft).count(), 1)
        article.refresh_from_db()
        self.assertEqual(article.current_published_version_id, draft.pk)

    def test_same_manager_same_key_replays_one_terminal_publish(self):
        _article, draft = self._draft()
        results = self._race(
            draft,
            ((self.manager_a.pk, "s03-pg-replay"), (self.manager_a.pk, "s03-pg-replay")),
        )
        self.assertEqual([code for code, _ in results], ["ok", "ok"])
        self.assertEqual(SelfPublishRecord.objects.filter(article_version=draft).count(), 1)

    def test_self_publish_vs_autosave_has_one_authoritative_outcome(self):
        """A concurrent retained-editor autosave cannot overwrite a self-publish."""

        article, draft = self._draft()
        barrier = Barrier(2)

        def publish_worker():
            close_old_connections()
            try:
                actor = User.objects.get(pk=self.manager_a.pk)
                barrier.wait(timeout=10)
                result = self_publish_article_version(
                    actor=actor,
                    version_id=draft.pk,
                    expected_lock_version=1,
                    idempotency_key="s03-pg-autosave-publish",
                )
                return "publish", "ok", result
            except SelfPublishArticleVersionError as exc:
                return "publish", exc.code, None
            finally:
                close_old_connections()

        def autosave_worker():
            close_old_connections()
            try:
                actor = User.objects.get(pk=self.manager_a.pk)
                current_article = Article.objects.get(pk=article.pk)
                barrier.wait(timeout=10)
                result = autosave_draft(
                    actor=actor,
                    article=current_article,
                    draft_id=draft.pk,
                    expected_lock_version=1,
                    title="S03 PostgreSQL autosave",
                    summary="S03 PostgreSQL autosave",
                    applicable_scope={},
                    body_text="S03PG AUTOSAVE",
                    change_summary="S03 concurrent autosave",
                )
                return "autosave", "ok", result
            except ArticleVersionWriteError as exc:
                return "autosave", exc.code, None
            finally:
                close_old_connections()

        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(executor.map(lambda worker: worker(), (publish_worker, autosave_worker)))

        self.assertEqual(sum(result[1] == "ok" for result in results), 1, results)
        draft.refresh_from_db()
        article.refresh_from_db()
        if any(result[0] == "publish" and result[1] == "ok" for result in results):
            self.assertEqual(draft.status, VersionStatus.PUBLISHED)
            self.assertEqual(article.current_published_version_id, draft.pk)
            self.assertEqual(SelfPublishRecord.objects.filter(article_version=draft).count(), 1)
            self.assertNotIn("AUTOSAVE", draft.body_plaintext)
        else:
            self.assertEqual(draft.status, VersionStatus.DRAFT)
            self.assertEqual(article.latest_working_version_id, draft.pk)
            self.assertEqual(SelfPublishRecord.objects.filter(article_version=draft).count(), 0)
            self.assertIn("AUTOSAVE", draft.body_plaintext)
