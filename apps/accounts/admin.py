from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .forms import AccountCreationForm, AccountChangeForm
from .models import User


@admin.register(User)
class AccountAdmin(UserAdmin):
    add_form = AccountCreationForm
    form = AccountChangeForm
    fieldsets = UserAdmin.fieldsets + (
        ("Employment", {"fields": ("employee_number", "telephone", "must_change_password")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Employment", {"fields": ("first_name", "last_name", "email", "employee_number", "telephone")}),
    )
    search_fields = UserAdmin.search_fields + ("employee_number",)
    readonly_fields = ("must_change_password",)

    def user_change_password(self, request, id, form_url=""):
        response = super().user_change_password(request, id, form_url)
        if request.method == "POST" and response.status_code == 302:
            User.objects.filter(pk=id).update(must_change_password=True)
        return response
