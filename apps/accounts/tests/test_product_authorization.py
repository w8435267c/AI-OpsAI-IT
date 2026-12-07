from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth.models import Permission
from django.test import TestCase
from django.utils import timezone

from apps.accounts.authorization import (
    ProductAuthorizationError,
    active_management_scope_ids,
    active_product_roles,
    grant_management_scope,
    grant_product_role,
    has_management_portal_access,
    resolve_product_role,
    revoke_management_scope,
    revoke_product_role,
)
from apps.accounts.models import ProductRoleCode, ProductRoleGrant, User
from apps.audit.models import AuditEvent, AuditEventType
from apps.knowledge.models import AudiencePolicy, KnowledgeSpace, SpaceType


class ProductAuthorizationTests(TestCase):
    def setUp(self):
        self.now = timezone.now()
        self.super_admin = User.objects.create_user(username="product-super")
        self.user = User.objects.create_user(username="product-user")
        ProductRoleGrant.objects.create(
            user=self.super_admin,
            role_code=ProductRoleCode.SUPER_ADMIN,
            effective_at=self.now - timedelta(minutes=1),
            reason="isolated test",
        )
        permissions = Permission.objects.filter(
            content_type__app_label="accounts",
            content_type__model="productrolegrant",
            codename__in=(
                "grant_product_role",
                "revoke_product_role",
                "grant_knowledge_space_scope",
                "revoke_knowledge_space_scope",
            ),
        )
        self.super_admin.user_permissions.add(*permissions)

    def test_product_role_is_explicit_not_technical_or_legacy(self):
        technical = User.objects.create_superuser(username="technical-root", password="x")
        self.assertFalse(has_management_portal_access(user=technical, now=self.now))
        self.assertFalse(has_management_portal_access(user=self.user, now=self.now))
        self.assertEqual(resolve_product_role(user=self.user, now=self.now), ProductRoleCode.USER)
        self.user.groups.create(name="knowledge_admin")
        self.assertEqual(resolve_product_role(user=self.user, now=self.now), ProductRoleCode.USER)

    def test_inactive_account_has_no_product_role(self):
        self.user.account_status = "disabled"
        self.user.save(update_fields=("account_status",))
        self.assertIsNone(resolve_product_role(user=self.user, now=self.now))

    def test_effective_expired_and_revoked_grants_are_evaluated_per_request(self):
        effective_at = timezone.now() + timedelta(minutes=1)
        grant = grant_product_role(
            actor=self.super_admin,
            user=self.user,
            role_code=ProductRoleCode.NORMAL_ADMIN,
            effective_at=effective_at,
            expires_at=effective_at + timedelta(minutes=1),
            reason="isolated test",
        )
        self.assertIn(
            ProductRoleCode.NORMAL_ADMIN, active_product_roles(user=self.user, now=effective_at)
        )
        self.assertNotIn(
            ProductRoleCode.NORMAL_ADMIN,
            active_product_roles(user=self.user, now=effective_at + timedelta(minutes=1)),
        )
        revoke_product_role(actor=self.super_admin, grant_id=grant.pk)
        self.assertFalse(
            has_management_portal_access(user=self.user, now=effective_at + timedelta(seconds=1))
        )

    def test_adjacent_intervals_are_allowed_but_overlap_is_rejected(self):
        effective_at = timezone.now() + timedelta(minutes=1)
        first_end = effective_at + timedelta(minutes=1)
        grant_product_role(
            actor=self.super_admin,
            user=self.user,
            role_code=ProductRoleCode.NORMAL_ADMIN,
            effective_at=effective_at,
            expires_at=first_end,
            reason="first interval",
        )
        second = grant_product_role(
            actor=self.super_admin,
            user=self.user,
            role_code=ProductRoleCode.NORMAL_ADMIN,
            effective_at=first_end,
            expires_at=first_end + timedelta(minutes=1),
            reason="adjacent interval",
        )
        self.assertEqual(second.effective_at, first_end)
        with self.assertRaises(ProductAuthorizationError):
            grant_product_role(
                actor=self.super_admin,
                user=self.user,
                role_code=ProductRoleCode.NORMAL_ADMIN,
                effective_at=first_end - timedelta(seconds=1),
                expires_at=first_end + timedelta(minutes=2),
                reason="overlapping interval",
            )

    def test_no_self_grant_or_overlapping_unrevoked_role(self):
        with self.assertRaises(ProductAuthorizationError):
            grant_product_role(
                actor=self.user,
                user=self.user,
                role_code=ProductRoleCode.NORMAL_ADMIN,
                effective_at=self.now,
                reason="no",
            )
        effective_at = timezone.now() + timedelta(minutes=1)
        grant_product_role(
            actor=self.super_admin,
            user=self.user,
            role_code=ProductRoleCode.NORMAL_ADMIN,
            effective_at=effective_at,
            reason="first",
        )
        with self.assertRaises(ProductAuthorizationError):
            grant_product_role(
                actor=self.super_admin,
                user=self.user,
                role_code=ProductRoleCode.NORMAL_ADMIN,
                effective_at=effective_at + timedelta(days=1),
                reason="overlap",
            )

    def test_conflicting_active_roles_are_rejected(self):
        ProductRoleGrant.objects.create(
            user=self.user,
            role_code=ProductRoleCode.NORMAL_ADMIN,
            effective_at=self.now - timedelta(minutes=1),
            reason="first",
        )
        ProductRoleGrant.objects.create(
            user=self.user,
            role_code=ProductRoleCode.SUPER_ADMIN,
            effective_at=self.now - timedelta(minutes=1),
            reason="conflict fixture",
        )
        with self.assertRaises(ProductAuthorizationError):
            resolve_product_role(user=self.user, now=self.now)

    def test_audit_failure_rolls_back_grant_fact(self):
        effective_at = timezone.now() + timedelta(minutes=1)
        with patch(
            "apps.accounts.authorization.AuditEvent.objects.create",
            side_effect=RuntimeError("audit unavailable"),
        ):
            with self.assertRaises(RuntimeError):
                grant_product_role(
                    actor=self.super_admin,
                    user=self.user,
                    role_code=ProductRoleCode.NORMAL_ADMIN,
                    effective_at=effective_at,
                    reason="must be atomic",
                )
        self.assertFalse(ProductRoleGrant.objects.filter(user=self.user).exists())
        self.assertFalse(
            AuditEvent.objects.filter(event_type=AuditEventType.PRODUCT_ROLE_GRANTED).exists()
        )

    def test_last_qualified_long_term_super_admin_cannot_be_revoked(self):
        grant = ProductRoleGrant.objects.get(user=self.super_admin)
        with self.assertRaises(ProductAuthorizationError):
            revoke_product_role(actor=self.super_admin, grant_id=grant.pk)

        successor = User.objects.create_user(username="qualified-successor")
        ProductRoleGrant.objects.create(
            user=successor,
            role_code=ProductRoleCode.SUPER_ADMIN,
            effective_at=self.now - timedelta(minutes=1),
            reason="handover fixture",
        )
        successor.user_permissions.add(*self.super_admin.user_permissions.all())
        revoke_product_role(actor=self.super_admin, grant_id=grant.pk)
        grant.refresh_from_db()
        self.assertIsNotNone(grant.revoked_at)

    def test_management_scope_is_time_bound_audited_and_revocable(self):
        manager = User.objects.create_user(username="scoped-manager")
        ProductRoleGrant.objects.create(
            user=manager,
            role_code=ProductRoleCode.NORMAL_ADMIN,
            effective_at=self.now - timedelta(minutes=1),
            reason="fixture role",
        )
        space = KnowledgeSpace.objects.create(
            code="scope-test",
            name="Scope test",
            space_type=SpaceType.ADMIN,
            owner=self.super_admin,
            default_audience_policy=AudiencePolicy.RESTRICTED,
        )
        effective_at = timezone.now() + timedelta(minutes=1)
        scope = grant_management_scope(
            actor=self.super_admin,
            manager=manager,
            space=space,
            effective_at=effective_at,
            expires_at=effective_at + timedelta(minutes=1),
            reason="isolated scope",
        )
        self.assertIn(space.pk, active_management_scope_ids(user=manager, now=effective_at))
        self.assertNotIn(
            space.pk,
            active_management_scope_ids(user=manager, now=effective_at + timedelta(minutes=1)),
        )
        revoke_management_scope(actor=self.super_admin, scope_id=scope.pk)
        self.assertFalse(active_management_scope_ids(user=manager, now=effective_at))
        self.assertTrue(
            AuditEvent.objects.filter(
                event_type=AuditEventType.MANAGEMENT_SCOPE_GRANTED,
                metadata__scope_id=str(scope.pk),
            ).exists()
        )
