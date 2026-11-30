from django.contrib.auth.models import Group, Permission
from django.core.management import call_command
from django.test import TestCase

from apps.accounts.models import AccountStatus, User
from apps.accounts.roles import (
    ROLE_EDITOR,
    ROLE_KNOWLEDGE_ADMIN,
    ROLE_REVIEWER,
    SYSTEM_ROLE_BY_CODE,
)
from apps.knowledge.models import (
    KnowledgeManagerSpaceScope,
    KnowledgeSpace,
    ReviewerSpaceScope,
)
from apps.knowledge.self_publish_authorization import (
    SelfPublishAuthorizationError,
    require_self_publish_authorization,
)


class SelfPublishAuthorizationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("sync_system_roles", verbosity=0)
        cls.admin_group = Group.objects.get(name=SYSTEM_ROLE_BY_CODE[ROLE_KNOWLEDGE_ADMIN].name)
        cls.editor_group = Group.objects.get(name=SYSTEM_ROLE_BY_CODE[ROLE_EDITOR].name)
        cls.reviewer_group = Group.objects.get(name=SYSTEM_ROLE_BY_CODE[ROLE_REVIEWER].name)
        cls.permission = Permission.objects.get(codename="self_publish_articleversion")
        owner = User.objects.create_user(username="scope-owner")
        cls.space = KnowledgeSpace.objects.create(
            code="s02-space", name="S02 空间", space_type="employee", owner=owner
        )
        cls.other_space = KnowledgeSpace.objects.create(
            code="s02-other", name="S02 其他空间", space_type="employee", owner=owner
        )

    def manager(self, username="manager"):
        user = User.objects.create_user(username=username)
        user.groups.add(self.admin_group)
        user.user_permissions.add(self.permission)
        KnowledgeManagerSpaceScope.objects.create(manager=user, space=self.space)
        return user

    def assert_denied(self, user, space=None):
        with self.assertRaises(SelfPublishAuthorizationError):
            require_self_publish_authorization(actor=user, space_id=(space or self.space).pk)

    def test_complete_direct_authorization_is_allowed(self):
        manager = self.manager("valid")
        self.assertEqual(
            require_self_publish_authorization(actor=manager, space_id=self.space.pk), manager
        )

    def test_missing_permission_scope_or_other_space_is_denied(self):
        missing_permission = User.objects.create_user(username="missing-permission")
        missing_permission.groups.add(self.admin_group)
        KnowledgeManagerSpaceScope.objects.create(manager=missing_permission, space=self.space)
        self.assert_denied(missing_permission)
        manager = self.manager("scope-manager")
        self.assert_denied(manager, self.other_space)

    def test_old_roles_reviewer_scope_superuser_and_inactive_are_denied(self):
        for name, group in (
            ("employee", None),
            ("editor", self.editor_group),
            ("reviewer", self.reviewer_group),
        ):
            user = User.objects.create_user(username=name)
            if group:
                user.groups.add(group)
            user.user_permissions.add(self.permission)
            KnowledgeManagerSpaceScope.objects.create(manager=user, space=self.space)
            self.assert_denied(user)
        reviewer = User.objects.create_user(username="scoped-reviewer")
        reviewer.groups.add(self.reviewer_group)
        reviewer.user_permissions.add(self.permission)
        ReviewerSpaceScope.objects.create(reviewer=reviewer, space=self.space)
        self.assert_denied(reviewer)
        superuser = User.objects.create_superuser(username="root", password="x")
        self.assert_denied(superuser)
        disabled = self.manager("disabled")
        disabled.account_status = AccountStatus.DISABLED
        disabled.save(update_fields=["account_status"])
        self.assert_denied(disabled)

    def test_superuser_with_complete_explicit_business_authorization_is_allowed(self):
        superuser = User.objects.create_superuser(username="authorized-root", password="x")
        superuser.groups.add(self.admin_group)
        superuser.user_permissions.add(self.permission)
        KnowledgeManagerSpaceScope.objects.create(manager=superuser, space=self.space)
        self.assertEqual(
            require_self_publish_authorization(actor=superuser, space_id=self.space.pk), superuser
        )

    def test_revoking_permission_or_role_is_effective_for_stale_actor(self):
        manager = self.manager("revoked")
        manager.user_permissions.remove(self.permission)
        self.assert_denied(manager)
        manager.user_permissions.add(self.permission)
        manager.groups.remove(self.admin_group)
        self.assert_denied(manager)

    def test_inactive_scope_and_role_sync_do_not_implicitly_grant_permission(self):
        manager = self.manager("inactive-scope")
        scope = KnowledgeManagerSpaceScope.objects.get(manager=manager)
        scope.is_active = False
        scope.save(update_fields=["is_active"])
        self.assert_denied(manager)
        call_command("sync_system_roles", verbosity=0)
        self.assertFalse(
            self.admin_group.permissions.filter(codename="self_publish_articleversion").exists()
        )
