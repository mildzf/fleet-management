from django.contrib import admin
from .models import CompanySettings, Branch, Department, BranchDepartment


class OrganisationAdmin(admin.ModelAdmin):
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


@admin.register(CompanySettings)
class CompanyAdmin(OrganisationAdmin):
    exclude = ("logo",)  # Protected upload handling is a later milestone.

    def has_add_permission(self, request):
        return super().has_add_permission(request) and not CompanySettings.objects.exists()


@admin.register(Branch, Department)
class UnitAdmin(OrganisationAdmin):
    list_display = ("code", "name", "is_active")
    search_fields = ("code", "name")
    list_filter = ("is_active",)


@admin.register(BranchDepartment)
class BranchDepartmentAdmin(OrganisationAdmin):
    list_display = ("branch", "department", "is_active")
    list_filter = ("branch", "department", "is_active")


from .policies import OperationalPolicy  # noqa: E402

admin.site.register(OperationalPolicy, OrganisationAdmin)
