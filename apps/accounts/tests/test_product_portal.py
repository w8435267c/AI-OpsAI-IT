"""V12-03B 产品端分流与管理入口的最小安全回归。"""

from django.contrib.auth.models import Permission
from django.test import RequestFactory, TestCase
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import ProductRoleCode, ProductRoleGrant, User
from apps.accounts.portal import authorized_next_url


class ProductPortalRoutingTests(TestCase):
    def setUp(self):
        self.employee = User.objects.create_user(username="portal-user", password="test-password")
        self.manager = User.objects.create_user(username="portal-manager", password="test-password")
        ProductRoleGrant.objects.create(
            user=self.manager,
            role_code=ProductRoleCode.NORMAL_ADMIN,
            effective_at=timezone.now(),
            reason="portal test",
        )

    def _login(self, username):
        return self.client.post(
            reverse("employee-login"), {"username": username, "password": "test-password"}
        )

    def test_employee_defaults_to_employee_portal_and_cannot_open_management(self):
        self.assertEqual(self._login(self.employee.username).url, reverse("knowledge:home"))
        self.assertEqual(self.client.get(reverse("knowledge_manage:list")).status_code, 403)

    def test_product_manager_defaults_to_management_but_needs_operation_permission(self):
        self.assertEqual(self._login(self.manager.username).url, reverse("knowledge_manage:list"))
        self.assertEqual(self.client.get(reverse("knowledge_manage:list")).status_code, 403)

    def test_safe_next_requires_management_role(self):
        target = reverse("knowledge_manage:list")
        response = self.client.post(
            reverse("employee-login"),
            {"username": self.employee.username, "password": "test-password", "next": target},
        )
        self.assertEqual(response.url, reverse("knowledge:home"))

    def test_management_next_requires_actual_list_operation_permission(self):
        target = reverse("knowledge_manage:list")
        request = RequestFactory().get("/")
        request.user = self.manager
        self.assertEqual(authorized_next_url(request=request, candidate=target), "")

        permissions = Permission.objects.filter(
            content_type__app_label="knowledge",
            codename__in=("view_article", "view_articleversion"),
        )
        self.manager.user_permissions.add(*permissions)
        self.assertEqual(authorized_next_url(request=request, candidate=target), target)

    def test_object_specific_management_next_is_rejected_without_resource_context(self):
        target = "/manage/knowledge/KB-000001/edit/"
        response = self.client.post(
            reverse("employee-login"),
            {"username": self.manager.username, "password": "test-password", "next": target},
        )
        self.assertEqual(response.url, reverse("knowledge_manage:list"))

    def test_external_and_scheme_relative_next_are_rejected(self):
        for target in ("https://invalid.example/", "//invalid.example/"):
            self.client.logout()
            response = self.client.post(
                reverse("employee-login"),
                {"username": self.manager.username, "password": "test-password", "next": target},
            )
            self.assertEqual(response.url, reverse("knowledge_manage:list"))

    def test_technical_superuser_does_not_bypass_product_portal(self):
        technical = User.objects.create_user(
            username="portal-technical", password="test-password", is_superuser=True, is_staff=True
        )
        self.assertEqual(self._login(technical.username).url, reverse("knowledge:home"))
        self.assertEqual(self.client.get(reverse("knowledge_manage:list")).status_code, 403)

    def test_revoked_product_role_is_checked_on_next_request(self):
        grant = ProductRoleGrant.objects.get(user=self.manager)
        self._login(self.manager.username)
        grant.revoked_at = timezone.now()
        grant.save(update_fields=("revoked_at", "updated_at"))
        self.assertEqual(self.client.get(reverse("knowledge_manage:list")).status_code, 403)

    def test_group_permission_is_not_enough_after_product_role_is_revoked(self):
        permission = Permission.objects.get(
            content_type__app_label="knowledge", codename="view_article"
        )
        self.manager.user_permissions.add(permission)
        grant = ProductRoleGrant.objects.get(user=self.manager)
        grant.revoked_at = timezone.now()
        grant.save(update_fields=("revoked_at", "updated_at"))
        self._login(self.manager.username)
        self.assertEqual(self.client.get(reverse("knowledge_manage:list")).status_code, 403)
