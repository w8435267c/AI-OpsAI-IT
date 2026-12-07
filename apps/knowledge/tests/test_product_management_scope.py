"""V12-03B：产品管理员的操作权限与空间范围不能被旧身份旁路。"""

from datetime import timedelta

from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import ProductRoleCode, ProductRoleGrant, User
from apps.knowledge.models import (
    Article,
    ArticleType,
    AudiencePolicy,
    Category,
    KnowledgeManagerSpaceScope,
    KnowledgeSpace,
)
from apps.knowledge.services import ArticleCreationError, create_article


class ProductManagementScopeTests(TestCase):
    def setUp(self):
        self.manager = User.objects.create_user(username="v1203b-scope-manager")
        self.technical = User.objects.create_user(
            username="v1203b-scope-technical", is_staff=True, is_superuser=True
        )
        ProductRoleGrant.objects.create(
            user=self.manager,
            role_code=ProductRoleCode.NORMAL_ADMIN,
            effective_at=timezone.now() - timedelta(minutes=1),
            reason="scope fixture",
        )
        self.owner = User.objects.create_user(username="v1203b-scope-owner")
        self.space_a = KnowledgeSpace.objects.create(
            code="v1203b-scope-a", name="Scope A", space_type="employee", owner=self.owner
        )
        self.space_b = KnowledgeSpace.objects.create(
            code="v1203b-scope-b", name="Scope B", space_type="employee", owner=self.owner
        )
        self.category_a = Category.objects.create(space=self.space_a, code="scope-a", name="A")
        self.category_b = Category.objects.create(space=self.space_b, code="scope-b", name="B")
        self.article_a = self._article("KB-820001", self.space_a, self.category_a)
        self.article_b = self._article("KB-820002", self.space_b, self.category_b)
        self.permissions = Permission.objects.filter(
            content_type__app_label="knowledge",
            codename__in=(
                "view_knowledgespace",
                "view_category",
                "add_article",
                "change_article",
                "view_article",
                "add_articleversion",
                "change_articleversion",
                "view_articleversion",
            ),
        )

    def _article(self, kb_no, space, category):
        return Article.objects.create(
            kb_no=kb_no,
            title=kb_no,
            space=space,
            category=category,
            article_type=ArticleType.GUIDE,
            audience_policy=AudiencePolicy.ALL_EMPLOYEES,
            owner=self.owner,
            created_by=self.owner,
            updated_by=self.owner,
            review_due_at=timezone.now() + timedelta(days=30),
        )

    def _create(self, space, category):
        return create_article(
            actor=self.manager,
            space=space,
            category=category,
            article_type=ArticleType.GUIDE,
            title="范围创建",
            summary="范围创建摘要",
            applicable_scope={},
            body_text="范围创建正文",
            change_summary="范围创建",
            review_due_at=timezone.now() + timedelta(days=30),
        )

    def test_role_without_operation_permission_cannot_create_or_list(self):
        self.client.force_login(self.manager)
        self.assertEqual(self.client.get(reverse("knowledge_manage:list")).status_code, 403)
        with self.assertRaises(ArticleCreationError) as caught:
            self._create(self.space_a, self.category_a)
        self.assertEqual(caught.exception.code, "ARTICLE_CREATE_PERMISSION_DENIED")

    def test_permission_and_scope_allow_only_scoped_space(self):
        self.manager.user_permissions.add(*self.permissions)
        KnowledgeManagerSpaceScope.objects.create(manager=self.manager, space=self.space_a)
        self.client.force_login(self.manager)
        page = self.client.get(reverse("knowledge_manage:list"))
        self.assertContains(page, self.article_a.kb_no)
        self.assertNotContains(page, self.article_b.kb_no)
        self.assertEqual(
            self.client.get(
                reverse("knowledge_manage:edit", args=[self.article_b.kb_no])
            ).status_code,
            404,
        )
        self._create(self.space_a, self.category_a)
        with self.assertRaises(ArticleCreationError) as caught:
            self._create(self.space_b, self.category_b)
        self.assertEqual(caught.exception.code, "ARTICLE_CREATE_PERMISSION_DENIED")

    def test_technical_superuser_does_not_bypass_product_contract(self):
        self.client.force_login(self.technical)
        self.assertEqual(self.client.get(reverse("knowledge_manage:list")).status_code, 403)
