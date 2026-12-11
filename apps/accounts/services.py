from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.utils import timezone
from .scopes import RoleAssignment


def require_role_administrator(actor):
    if not actor.is_authenticated or not actor.is_active or not actor.is_superuser or actor.must_change_password:
        raise PermissionDenied("Only an unlocked superuser may administer roles.")


@transaction.atomic
def grant_role(*, actor, user, group, branch=None, department=None, is_global=False, valid_from=None, valid_until=None):
    require_role_administrator(actor)
    assignment = RoleAssignment(user=user, group=group, branch=branch, department=department,
                                is_global=is_global, assigned_by=actor,
                                valid_from=valid_from or timezone.now(), valid_until=valid_until)
    assignment.full_clean()
    assignment.save()
    return assignment


@transaction.atomic
def revoke_role(*, actor, assignment_id):
    require_role_administrator(actor)
    assignment = RoleAssignment.objects.select_for_update().get(pk=assignment_id)
    if assignment.revoked_at is None:
        assignment.revoked_at = timezone.now()
        assignment.revoked_by = actor
        assignment.save(update_fields=["revoked_at", "revoked_by"])
    return assignment
