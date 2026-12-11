from django.contrib import admin
from django.contrib.auth.admin import UserAdmin, GroupAdmin
from django.contrib.auth.models import Group
from django.db import transaction
from .forms import AccountCreationForm, AccountChangeForm
from .models import User


@admin.register(User)
class AccountAdmin(UserAdmin):
    add_form = AccountCreationForm
    form = AccountChangeForm
    fieldsets = UserAdmin.fieldsets + (
        ("Employment", {"fields": ("employee_number", "telephone", "home_branch", "department", "must_change_password")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Employment", {"fields": ("first_name", "last_name", "email", "employee_number", "telephone", "home_branch", "department")}),
    )
    search_fields = UserAdmin.search_fields + ("employee_number",)
    readonly_fields = ("must_change_password",)

    def has_module_permission(self, request):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return False

    @transaction.atomic
    def user_change_password(self, request, id, form_url=""):
        response = super().user_change_password(request, id, form_url)
        if request.method == "POST" and response.status_code == 302:
            User.objects.filter(pk=id).update(must_change_password=True)
        return response


admin.site.unregister(Group)


@admin.register(Group)
class RestrictedGroupAdmin(GroupAdmin):
    def has_module_permission(self, request):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser


from .scopes import RoleAssignment  # noqa: E402
from .services import revoke_role  # noqa: E402


@admin.register(RoleAssignment)
class RoleAssignmentAdmin(admin.ModelAdmin):
    list_display = ("user", "group", "branch", "department", "is_global", "valid_from", "valid_until", "revoked_at")
    list_filter = ("group", "branch", "department", "is_global")
    actions = ["revoke_selected"]

    def has_module_permission(self, request):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser and obj is None

    def has_delete_permission(self, request, obj=None):
        return False

    def get_readonly_fields(self, request, obj=None):
        return ("assigned_by", "revoked_at", "revoked_by")

    def save_model(self, request, obj, form, change):
        obj.assigned_by = request.user
        obj.full_clean()
        super().save_model(request, obj, form, change)

    @admin.action(description="Revoke selected role assignments")
    def revoke_selected(self, request, queryset):
        for assignment in queryset:
            revoke_role(actor=request.user, assignment_id=assignment.pk)
