"""PostgreSQL-only concurrency checks for V12-03A authorization services."""

import threading
import time
from datetime import timedelta
from unittest import skipUnless

from django.contrib.auth.models import Permission
from django.db import IntegrityError, close_old_connections, connection, transaction
from django.test import TransactionTestCase
from django.utils import timezone

from apps.accounts.authorization import (
    ProductAuthorizationError,
    grant_management_scope,
    grant_product_role,
    revoke_management_scope,
    revoke_product_role,
)
from apps.accounts.models import (
    AuthorizationGovernanceLock,
    ProductRoleCode,
    ProductRoleGrant,
    User,
)
from apps.audit.models import AuditEvent
from apps.knowledge.models import AudiencePolicy, KnowledgeManagerSpaceScope, KnowledgeSpace, SpaceType
from unittest.mock import patch


@skipUnless(connection.vendor == "postgresql", "requires PostgreSQL row locking")
class TrustedDatabaseTimePostgreSQLTests(TransactionTestCase):
    """The worker must obtain its time after the governance-row wait ends."""

    reset_sequences = True

    def setUp(self):
        now = timezone.now()
        AuthorizationGovernanceLock.objects.get_or_create(key="product-authorization")
        self.actor = User.objects.create_user(username="pg-super-admin")
        self.target = User.objects.create_user(username="pg-target")
        ProductRoleGrant.objects.create(
            user=self.actor,
            role_code=ProductRoleCode.SUPER_ADMIN,
            effective_at=now - timedelta(minutes=1),
            reason="postgresql fixture",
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
        self.actor.user_permissions.add(*permissions)

    def _wait_until_worker_blocks(self, application_name):
        deadline = time.monotonic() + 10
        with connection.cursor() as cursor:
            while time.monotonic() < deadline:
                cursor.execute(
                    """
                    SELECT EXISTS(
                        SELECT 1 FROM pg_stat_activity
                        WHERE application_name = %s AND wait_event_type = 'Lock'
                    )
                    """,
                    [application_name],
                )
                if cursor.fetchone()[0]:
                    return
                cursor.execute("SELECT pg_sleep(0.05)")
        self.fail("authorization worker did not reach PostgreSQL lock wait")

    def _run_worker(self, application_name, operation):
        started = threading.Event()
        result = {}

        def worker():
            close_old_connections()
            try:
                with connection.cursor() as cursor:
                    cursor.execute("SET application_name = %s", [application_name])
                started.set()
                operation()
                result["outcome"] = "success"
            except ProductAuthorizationError:
                result["outcome"] = "rejected"
            except Exception as exc:  # pragma: no cover - diagnostic assertion below
                result["outcome"] = exc
            finally:
                close_old_connections()

        thread = threading.Thread(target=worker, daemon=True)
        thread.start()
        self.assertTrue(started.wait(5), "worker did not start")
        return thread, result

    def test_pg11_expired_actor_is_rejected_after_governance_lock_wait(self):
        grant = ProductRoleGrant.objects.get(user=self.actor)
        grant.expires_at = timezone.now() + timedelta(seconds=1)
        grant.save(update_fields=("expires_at", "updated_at"))
        effective_at = timezone.now() + timedelta(minutes=2)

        with transaction.atomic():
            AuthorizationGovernanceLock.objects.select_for_update().get(key="product-authorization")
            thread, result = self._run_worker(
                "opsai-v1203a-pg11",
                lambda: grant_product_role(
                    actor=self.actor,
                    user=self.target,
                    role_code=ProductRoleCode.NORMAL_ADMIN,
                    effective_at=effective_at,
                    reason="pg11 lock wait",
                ),
            )
            self._wait_until_worker_blocks("opsai-v1203a-pg11")
            with connection.cursor() as cursor:
                cursor.execute("SELECT pg_sleep(1.2)")

        thread.join(10)
        self.assertFalse(thread.is_alive())
        self.assertEqual(result.get("outcome"), "rejected")
        self.assertFalse(ProductRoleGrant.objects.filter(user=self.target).exists())

    def test_pg13_expired_target_manager_is_rejected_after_lock_wait(self):
        manager = User.objects.create_user(username="pg-manager")
        ProductRoleGrant.objects.create(
            user=manager,
            role_code=ProductRoleCode.NORMAL_ADMIN,
            effective_at=timezone.now() - timedelta(minutes=1),
            expires_at=timezone.now() + timedelta(seconds=1),
            reason="postgresql fixture",
        )
        space = KnowledgeSpace.objects.create(
            code="pg-scope",
            name="PostgreSQL scope",
            space_type=SpaceType.ADMIN,
            owner=self.actor,
            default_audience_policy=AudiencePolicy.RESTRICTED,
        )
        effective_at = timezone.now() + timedelta(minutes=2)

        with transaction.atomic():
            AuthorizationGovernanceLock.objects.select_for_update().get(key="product-authorization")
            thread, result = self._run_worker(
                "opsai-v1203a-pg13",
                lambda: grant_management_scope(
                    actor=self.actor,
                    manager=manager,
                    space=space,
                    effective_at=effective_at,
                    reason="pg13 lock wait",
                ),
            )
            self._wait_until_worker_blocks("opsai-v1203a-pg13")
            with connection.cursor() as cursor:
                cursor.execute("SELECT pg_sleep(1.2)")

        thread.join(10)
        self.assertFalse(thread.is_alive())
        self.assertEqual(result.get("outcome"), "rejected")
        self.assertFalse(space.knowledge_manager_scopes.exists())


@skipUnless(connection.vendor == "postgresql", "requires PostgreSQL row locking")
class ProductAuthorizationPostgreSQLMatrixTests(TransactionTestCase):
    """PG01--PG30: real PostgreSQL service and transaction boundary evidence."""

    reset_sequences = True

    def setUp(self):
        now = timezone.now()
        AuthorizationGovernanceLock.objects.get_or_create(key="product-authorization")
        self.actor = User.objects.create_user(username="matrix-super")
        self.target = User.objects.create_user(username="matrix-target")
        ProductRoleGrant.objects.create(
            user=self.actor,
            role_code=ProductRoleCode.SUPER_ADMIN,
            effective_at=now - timedelta(minutes=1),
            reason="postgresql matrix fixture",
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
        self.actor.user_permissions.add(*permissions)

    def _future(self, minutes=5):
        return timezone.now() + timedelta(minutes=minutes)

    def _space(self, code):
        return KnowledgeSpace.objects.create(
            code=code,
            name=code,
            space_type=SpaceType.ADMIN,
            owner=self.actor,
            default_audience_policy=AudiencePolicy.RESTRICTED,
        )

    def _race(self, *operations):
        barrier = threading.Barrier(len(operations))
        results = []
        result_lock = threading.Lock()

        def worker(operation):
            close_old_connections()
            try:
                barrier.wait(timeout=10)
                operation()
                outcome = "success"
            except ProductAuthorizationError:
                outcome = "rejected"
            except Exception as exc:  # pragma: no cover - asserted below
                outcome = exc
            finally:
                close_old_connections()
            with result_lock:
                results.append(outcome)

        threads = [threading.Thread(target=worker, args=(operation,), daemon=True) for operation in operations]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(15)
            self.assertFalse(thread.is_alive(), "authorization worker timed out")
        self.assertFalse(any(isinstance(result, Exception) for result in results), results)
        return results

    def _grant_role(self, *, user, effective_at, expires_at=None, role=ProductRoleCode.NORMAL_ADMIN):
        return grant_product_role(
            actor=self.actor,
            user=user,
            role_code=role,
            effective_at=effective_at,
            expires_at=expires_at,
            reason="postgresql matrix",
        )

    def _grant_manager(self, manager):
        ProductRoleGrant.objects.create(
            user=manager,
            role_code=ProductRoleCode.NORMAL_ADMIN,
            effective_at=timezone.now() - timedelta(minutes=1),
            reason="postgresql manager fixture",
        )

    def test_pg01_to_pg08_role_interval_and_revoke_races(self):
        start = self._future()
        results = self._race(
            lambda: self._grant_role(user=self.target, effective_at=start),
            lambda: self._grant_role(user=self.target, effective_at=start),
        )
        self.assertEqual(sorted(results), ["rejected", "success"])
        self.assertEqual(ProductRoleGrant.objects.filter(user=self.target).count(), 1)

        interval_user = User.objects.create_user(username="matrix-interval")
        first = self._grant_role(user=interval_user, effective_at=start + timedelta(hours=1), expires_at=start + timedelta(hours=2))
        results = self._race(
            lambda: self._grant_role(user=interval_user, effective_at=first.effective_at, expires_at=first.expires_at),
            lambda: self._grant_role(user=interval_user, effective_at=first.effective_at + timedelta(minutes=1), expires_at=first.expires_at + timedelta(minutes=1)),
        )
        self.assertEqual(results.count("rejected"), 2)

        other = User.objects.create_user(username="matrix-non-overlap")
        left = self._future(20)
        results = self._race(
            lambda: self._grant_role(user=other, effective_at=left, expires_at=left + timedelta(minutes=1)),
            lambda: self._grant_role(user=other, effective_at=left + timedelta(minutes=1), expires_at=left + timedelta(minutes=2)),
        )
        self.assertEqual(results.count("success"), 2)

        grant = ProductRoleGrant.objects.get(user=self.target, role_code=ProductRoleCode.NORMAL_ADMIN)
        results = self._race(
            lambda: revoke_product_role(actor=self.actor, grant_id=grant.pk),
            lambda: revoke_product_role(actor=self.actor, grant_id=grant.pk),
        )
        self.assertEqual(sorted(results), ["rejected", "success"])

    def test_pg09_pg12_and_pg15_to_pg18_role_and_scope_races(self):
        successor = User.objects.create_user(username="matrix-successor")
        ProductRoleGrant.objects.create(user=successor, role_code=ProductRoleCode.SUPER_ADMIN, effective_at=timezone.now()-timedelta(minutes=1), reason="successor")
        successor.user_permissions.add(*self.actor.user_permissions.all())
        actor_grant = ProductRoleGrant.objects.get(user=self.actor, role_code=ProductRoleCode.SUPER_ADMIN)
        start = self._future()
        results = self._race(
            lambda: self._grant_role(user=self.target, effective_at=start),
            lambda: revoke_product_role(actor=successor, grant_id=actor_grant.pk),
        )
        self.assertIn("success", results)
        actor_grant.refresh_from_db()
        if actor_grant.revoked_at:
            self.assertNotEqual(results[0], results[1])

        manager = User.objects.create_user(username="matrix-manager")
        self._grant_manager(manager)
        space = self._space("matrix-scope")
        results = self._race(
            lambda: grant_management_scope(actor=successor, manager=manager, space=space, effective_at=self._future(), reason="scope race"),
            lambda: revoke_product_role(actor=successor, grant_id=ProductRoleGrant.objects.get(user=manager).pk),
        )
        self.assertIn("success", results)
        scope = space.knowledge_manager_scopes.first()
        if scope:
            results = self._race(
                lambda: revoke_management_scope(actor=successor, scope_id=scope.pk),
                lambda: revoke_management_scope(actor=successor, scope_id=scope.pk),
            )
            self.assertEqual(sorted(results), ["rejected", "success"])

        other_manager = User.objects.create_user(username="matrix-manager-two")
        self._grant_manager(other_manager)
        other_space = self._space("matrix-scope-two")
        results = self._race(
            lambda: grant_management_scope(actor=successor, manager=other_manager, space=other_space, effective_at=self._future(), reason="first"),
            lambda: grant_management_scope(actor=successor, manager=other_manager, space=other_space, effective_at=self._future(), reason="second"),
        )
        self.assertEqual(sorted(results), ["rejected", "success"])

    def test_pg19_to_pg22_last_long_term_super_admin_protection(self):
        only = ProductRoleGrant.objects.get(user=self.actor, role_code=ProductRoleCode.SUPER_ADMIN)
        with self.assertRaises(ProductAuthorizationError):
            revoke_product_role(actor=self.actor, grant_id=only.pk)

        successor = User.objects.create_user(username="matrix-long-term-successor")
        successor_grant = ProductRoleGrant.objects.create(user=successor, role_code=ProductRoleCode.SUPER_ADMIN, effective_at=timezone.now()-timedelta(minutes=1), reason="successor")
        successor.user_permissions.add(*self.actor.user_permissions.all())
        revoke_product_role(actor=self.actor, grant_id=only.pk)
        self.assertIsNotNone(ProductRoleGrant.objects.get(pk=only.pk).revoked_at)

        third = User.objects.create_user(username="matrix-third-super")
        ProductRoleGrant.objects.create(user=third, role_code=ProductRoleCode.SUPER_ADMIN, effective_at=timezone.now()-timedelta(minutes=1), reason="third")
        third.user_permissions.add(*self.actor.user_permissions.all())
        results = self._race(
            lambda: revoke_product_role(actor=successor, grant_id=successor_grant.pk),
            lambda: revoke_product_role(actor=third, grant_id=ProductRoleGrant.objects.get(user=third, role_code=ProductRoleCode.SUPER_ADMIN).pk),
        )
        self.assertIn("rejected", results)

    def test_pg25_to_pg29_audit_failure_and_transaction_rollback(self):
        start = self._future()
        with patch("apps.accounts.authorization.AuditEvent.objects.create", side_effect=RuntimeError("audit unavailable")):
            with self.assertRaises(RuntimeError):
                self._grant_role(user=self.target, effective_at=start)
        self.assertFalse(ProductRoleGrant.objects.filter(user=self.target).exists())

        grant = ProductRoleGrant.objects.create(user=self.target, role_code=ProductRoleCode.NORMAL_ADMIN, effective_at=timezone.now()-timedelta(minutes=1), reason="revoke fixture")
        with patch("apps.accounts.authorization.AuditEvent.objects.create", side_effect=RuntimeError("audit unavailable")):
            with self.assertRaises(RuntimeError):
                revoke_product_role(actor=self.actor, grant_id=grant.pk)
        grant.refresh_from_db()
        self.assertIsNone(grant.revoked_at)

        manager = User.objects.create_user(username="matrix-audit-manager")
        self._grant_manager(manager)
        space = self._space("matrix-audit-scope")
        with patch("apps.accounts.authorization.AuditEvent.objects.create", side_effect=RuntimeError("audit unavailable")):
            with self.assertRaises(RuntimeError):
                grant_management_scope(actor=self.actor, manager=manager, space=space, effective_at=self._future(), reason="audit")
        self.assertFalse(space.knowledge_manager_scopes.exists())

    def test_pg27_scope_grant_audit_failure_rolls_back_and_recovers(self):
        manager = User.objects.create_user(username="pg27-manager")
        self._grant_manager(manager)
        space = self._space("pg27-space")
        before = list(space.knowledge_manager_scopes.values("pk", "version", "granted_by_id"))

        with patch("apps.accounts.authorization.AuditEvent.objects.create", side_effect=RuntimeError("audit unavailable")):
            with self.assertRaises(RuntimeError):
                grant_management_scope(
                    actor=self.actor, manager=manager, space=space,
                    effective_at=self._future(), reason="pg27 rollback",
                )
        self.assertEqual(list(space.knowledge_manager_scopes.values("pk", "version", "granted_by_id")), before)

        scope = grant_management_scope(
            actor=self.actor, manager=manager, space=space,
            effective_at=self._future(), reason="pg27 recovery",
        )
        self.assertTrue(scope.is_active)

    def test_pg28_scope_revoke_audit_failure_rolls_back_and_recovers(self):
        manager = User.objects.create_user(username="pg28-manager")
        self._grant_manager(manager)
        space = self._space("pg28-space")
        scope = grant_management_scope(
            actor=self.actor, manager=manager, space=space,
            effective_at=self._future(), reason="pg28 fixture",
        )
        before = (scope.is_active, scope.revoked_at, scope.revoked_by_id, scope.version)
        with patch("apps.accounts.authorization.AuditEvent.objects.create", side_effect=RuntimeError("audit unavailable")):
            with self.assertRaises(RuntimeError):
                revoke_management_scope(actor=self.actor, scope_id=scope.pk)
        scope.refresh_from_db()
        self.assertEqual((scope.is_active, scope.revoked_at, scope.revoked_by_id, scope.version), before)

        revoke_management_scope(actor=self.actor, scope_id=scope.pk)
        scope.refresh_from_db()
        self.assertIsNotNone(scope.revoked_at)

    def test_pg29_database_unique_constraint_rolls_back_and_connection_recovers(self):
        manager = User.objects.create_user(username="pg29-manager")
        self._grant_manager(manager)
        space = self._space("pg29-space")
        existing = grant_management_scope(
            actor=self.actor, manager=manager, space=space,
            effective_at=self._future(), reason="pg29 fixture",
        )
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                KnowledgeManagerSpaceScope.objects.create(manager=manager, space=space)
        self.assertEqual(space.knowledge_manager_scopes.count(), 1)
        self.assertEqual(space.knowledge_manager_scopes.get().pk, existing.pk)

        other_space = self._space("pg29-recovery")
        recovered = grant_management_scope(
            actor=self.actor, manager=manager, space=other_space,
            effective_at=self._future(), reason="pg29 recovery",
        )
        self.assertTrue(recovered.is_active)

    def test_pg30_concurrent_failure_has_no_partial_grant_or_audit_and_recovers(self):
        target = User.objects.create_user(username="pg30-target")
        start = self._future()
        results = self._race(
            lambda: self._grant_role(user=target, effective_at=start),
            lambda: self._grant_role(user=target, effective_at=start),
        )
        self.assertEqual(sorted(results), ["rejected", "success"])
        grants = ProductRoleGrant.objects.filter(user=target, revoked_at__isnull=True)
        self.assertEqual(grants.count(), 1)
        self.assertEqual(grants.get().version, 1)
        self.assertEqual(
            AuditEvent.objects.filter(metadata__target_user_id=str(target.pk)).count(), 1
        )

        revoke_product_role(actor=self.actor, grant_id=grants.get().pk)
        later = self._future(30)
        follow_up = self._grant_role(
            user=target, effective_at=later, expires_at=later + timedelta(minutes=1)
        )
        self.assertEqual(follow_up.effective_at, later)
