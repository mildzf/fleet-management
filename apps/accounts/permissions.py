from django.db.models import Q, Exists, OuterRef
from django.utils import timezone
from rest_framework.permissions import BasePermission
from .scopes import RoleAssignment


def active_assignments(user, permission):
    if not isinstance(permission, str) or permission.count(".") != 1:
        return RoleAssignment.objects.none()
    app_label, codename = permission.split(".", 1)
    now = timezone.now()
    from apps.organisation.models import BranchDepartment
    active_pair = BranchDepartment.objects.filter(branch_id=OuterRef("branch_id"), department_id=OuterRef("department_id"), is_active=True)
    return RoleAssignment.objects.filter(
        user=user, revoked_at__isnull=True, valid_from__lte=now,
        group__permissions__content_type__app_label=app_label,
        group__permissions__codename=codename,
    ).filter(Q(valid_until__isnull=True) | Q(valid_until__gt=now)).filter(
        Q(branch__isnull=True) | Q(branch__is_active=True),
        Q(department__isnull=True) | Q(department__is_active=True),
    ).annotate(active_pair=Exists(active_pair)).filter(
        Q(branch__isnull=True) | Q(department__isnull=True) | Q(active_pair=True)
    ).distinct()


def has_scoped_permission(user, permission, *, branch_id=None, department_id=None):
    if not user.is_authenticated or not user.is_active or user.must_change_password:
        return False
    if user.is_superuser:
        return True
    assignments = active_assignments(user, permission)
    scope = Q(is_global=True)
    if branch_id is not None:
        scope |= Q(is_global=False, branch_id=branch_id, department__isnull=True)
    if department_id is not None:
        scope |= Q(is_global=False, branch__isnull=True, department_id=department_id)
    if branch_id is not None and department_id is not None:
        from apps.organisation.models import BranchDepartment
        if BranchDepartment.objects.filter(branch_id=branch_id, department_id=department_id, is_active=True).exists():
            scope |= Q(is_global=False, branch_id=branch_id, department_id=department_id)
    return assignments.filter(scope).exists()


def filter_scoped_queryset(queryset, user, permission, *, branch_field="branch_id", department_field="department_id"):
    if not user.is_authenticated or not user.is_active or user.must_change_password:
        return queryset.none()
    if user.is_superuser:
        return queryset
    assignments = active_assignments(user, permission)
    if assignments.filter(is_global=True).exists():
        return queryset
    scope = Q(pk__in=[])
    for assignment in assignments:
        if assignment.branch_id and assignment.department_id:
            from apps.organisation.models import BranchDepartment
            if not BranchDepartment.objects.filter(branch_id=assignment.branch_id, department_id=assignment.department_id, is_active=True).exists():
                continue
        fields = {}
        if assignment.branch_id:
            fields[branch_field] = assignment.branch_id
        if assignment.department_id:
            fields[department_field] = assignment.department_id
        if fields:
            scope |= Q(**fields)
    return queryset.filter(scope).distinct()


class ScopedObjectPermission(BasePermission):
    # Views must define permission_by_method and scope_for_object(obj).
    # List endpoints must additionally use filter_scoped_queryset.
    def has_permission(self, request, view):
        permission = getattr(view, "permission_by_method", {}).get(request.method)
        return bool(permission and request.user.is_authenticated and request.user.is_active
                    and not request.user.must_change_password and (
                        request.user.is_superuser or active_assignments(request.user, permission).exists()))

    def has_object_permission(self, request, view, obj):
        return has_scoped_permission(request.user, view.permission_by_method[request.method],
                                     **view.scope_for_object(obj))
