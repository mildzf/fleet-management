from django.conf import settings
from django.contrib.auth.models import Group
from django.db import models
from django.db.models import F, Q
from django.utils import timezone
from django.core.exceptions import ValidationError


class RoleAssignment(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="role_assignments")
    group = models.ForeignKey(Group, on_delete=models.PROTECT)
    branch = models.ForeignKey("organisation.Branch", null=True, blank=True, on_delete=models.PROTECT)
    department = models.ForeignKey("organisation.Department", null=True, blank=True, on_delete=models.PROTECT)
    is_global = models.BooleanField(default=False)
    assigned_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="roles_granted")
    valid_from = models.DateTimeField(default=timezone.now)
    valid_until = models.DateTimeField(null=True, blank=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    revoked_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="roles_revoked")

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(is_global=True, branch__isnull=True, department__isnull=True) | (Q(is_global=False) & (Q(branch__isnull=False) | Q(department__isnull=False))), name="valid_role_scope"),
            models.CheckConstraint(condition=Q(valid_until__isnull=True) | Q(valid_until__gt=F("valid_from")), name="valid_role_dates"),
            models.CheckConstraint(condition=Q(revoked_at__isnull=True, revoked_by__isnull=True) | Q(revoked_at__isnull=False, revoked_by__isnull=False), name="valid_role_revocation"),
        ]
        indexes = [models.Index(fields=["user", "revoked_at", "valid_from"], name="role_user_active_idx")]

    def clean(self):
        super().clean()
        if self.branch_id and not self.branch.is_active:
            raise ValidationError("Branch is inactive.")
        if self.department_id and not self.department.is_active:
            raise ValidationError("Department is inactive.")
        if self.branch_id and self.department_id:
            from apps.organisation.models import BranchDepartment
            if not BranchDepartment.objects.filter(branch_id=self.branch_id, department_id=self.department_id, is_active=True).exists():
                raise ValidationError("Department is not active at this branch.")

    def __str__(self):
        return f"{self.user} / {self.group}"
