from django.contrib import admin
from .models import Vehicle, VehicleCategory, FuelType, VehicleDocument, OdometerReading, VehicleStatusHistory, VehicleTransfer


class RestrictedAdmin(admin.ModelAdmin):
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


class HistoryAdmin(RestrictedAdmin):
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


admin.site.register([VehicleCategory, FuelType], RestrictedAdmin)
admin.site.register([Vehicle, VehicleDocument, OdometerReading, VehicleStatusHistory, VehicleTransfer], HistoryAdmin)
