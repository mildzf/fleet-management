from django.contrib.auth.forms import UserCreationForm, UserChangeForm, PasswordChangeForm
from .models import User


class AccountCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name", "email", "employee_number", "telephone")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.must_change_password = True
        if commit:
            user.save()
        return user


class AccountChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = User
        fields = "__all__"


class DistinctPasswordChangeForm(PasswordChangeForm):
    def clean_new_password2(self):
        password = super().clean_new_password2()
        if password and self.user.check_password(password):
            from django.core.exceptions import ValidationError
            raise ValidationError("Choose a password different from your current password.")
        return password
