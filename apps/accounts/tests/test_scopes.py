from datetime import timedelta
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.exceptions import PermissionDenied, ValidationError
from django.test import TestCase
from django.utils import timezone
from apps.organisation.models import Branch, Department, BranchDepartment
from apps.accounts.permissions import has_scoped_permission, filter_scoped_queryset
from apps.accounts.services import grant_role, revoke_role


class ScopeTests(TestCase):
    def setUp(self):
        users = get_user_model().objects
        self.admin = users.create_superuser(username="root", must_change_password=False)
        self.user = users.create_user(username="manager", must_change_password=False)
        self.a = Branch.objects.create(code="A", name="North")
        self.b = Branch.objects.create(code="B", name="South")
        self.d = Department.objects.create(code="OPS", name="Operations")
        self.e = Department.objects.create(code="FIN", name="Finance")
        self.link = BranchDepartment.objects.create(branch=self.a, department=self.d)
        BranchDepartment.objects.create(branch=self.a, department=self.e)
        BranchDepartment.objects.create(branch=self.b, department=self.d)
        self.group = Group.objects.create(name="Fleet manager")
        self.group.permissions.add(Permission.objects.get(content_type__app_label="organisation", codename="view_branchdepartment"))
        self.permission = "organisation.view_branchdepartment"

    def grant(self, **kwargs):
        return grant_role(actor=self.admin, user=self.user, group=self.group, **kwargs)

    def test_default_deny_and_unscoped_group_not_enough(self):
        self.user.groups.add(self.group)
        self.assertFalse(has_scoped_permission(self.user, self.permission, branch_id=self.a.pk))

    def test_branch_scope(self):
        self.grant(branch=self.a)
        self.assertTrue(has_scoped_permission(self.user, self.permission, branch_id=self.a.pk))
        self.assertFalse(has_scoped_permission(self.user, self.permission, branch_id=self.b.pk))
        self.assertFalse(has_scoped_permission(self.user, self.permission))
        self.assertEqual(filter_scoped_queryset(BranchDepartment.objects.all(), self.user, self.permission).count(), 2)

    def test_intersection_scope(self):
        self.grant(branch=self.a, department=self.d)
        self.assertTrue(has_scoped_permission(self.user, self.permission, branch_id=self.a.pk, department_id=self.d.pk))
        self.assertFalse(has_scoped_permission(self.user, self.permission, branch_id=self.a.pk, department_id=self.e.pk))
        self.assertEqual(list(filter_scoped_queryset(BranchDepartment.objects.all(), self.user, self.permission)), [self.link])
        self.link.is_active = False
        self.link.save()
        self.assertFalse(has_scoped_permission(self.user, self.permission, branch_id=self.a.pk, department_id=self.d.pk))

    def test_department_scope(self):
        self.grant(department=self.d)
        self.assertEqual(filter_scoped_queryset(BranchDepartment.objects.all(), self.user, self.permission).count(), 2)

    def test_global_revocation(self):
        assignment = self.grant(is_global=True)
        self.assertTrue(has_scoped_permission(self.user, self.permission))
        revoke_role(actor=self.admin, assignment_id=assignment.pk)
        self.assertFalse(has_scoped_permission(self.user, self.permission))

    def test_expired_and_future_roles(self):
        now = timezone.now()
        self.grant(is_global=True, valid_from=now-timedelta(days=2), valid_until=now-timedelta(days=1))
        self.grant(is_global=True, valid_from=now+timedelta(days=1))
        self.assertFalse(has_scoped_permission(self.user, self.permission))

    def test_inactive_and_locked_user(self):
        self.grant(is_global=True)
        self.user.must_change_password = True
        self.assertFalse(has_scoped_permission(self.user, self.permission))
        self.user.must_change_password = False
        self.user.is_active = False
        self.assertFalse(has_scoped_permission(self.user, self.permission))

    def test_invalid_scope_and_unauthorised_grant(self):
        with self.assertRaises(ValidationError):
            self.grant()
        with self.assertRaises(PermissionDenied):
            grant_role(actor=self.user, user=self.user, group=self.group, is_global=True)

    def test_disabled_pair_denies_view_level_permission(self):
        from apps.accounts.permissions import active_assignments
        self.grant(branch=self.a, department=self.d)
        self.link.is_active = False
        self.link.save()
        self.assertFalse(active_assignments(self.user, self.permission).exists())
        self.assertFalse(filter_scoped_queryset(BranchDepartment.objects.all(), self.user, self.permission).exists())

    def test_inactive_branch_cannot_be_granted(self):
        self.a.is_active = False
        self.a.save()
        with self.assertRaises(ValidationError):
            self.grant(branch=self.a)

    def test_multiple_scopes_do_not_create_cross_product(self):
        self.grant(branch=self.a, department=self.e)
        self.grant(branch=self.b, department=self.d)
        self.assertFalse(has_scoped_permission(self.user, self.permission, branch_id=self.a.pk, department_id=self.d.pk))
        self.assertEqual(filter_scoped_queryset(BranchDepartment.objects.all(), self.user, self.permission).count(), 2)
