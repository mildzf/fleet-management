from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class AuthenticationTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="driver", password="Temporary!Pass123", employee_number="EMP001"
        )

    def test_anonymous_redirect(self):
        self.assertRedirects(self.client.get(reverse("accounts:home")),
                             reverse("accounts:login") + "?next=/")

    def test_required_change_blocks_home_and_api(self):
        self.client.force_login(self.user)
        self.assertRedirects(self.client.get(reverse("accounts:home")),
                             reverse("accounts:password_change"))
        self.assertEqual(self.client.get(reverse("auth-me")).status_code, 403)

    def test_password_change_unlocks_account(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("accounts:password_change"), {
            "old_password": "Temporary!Pass123",
            "new_password1": "New!UniquePass987",
            "new_password2": "New!UniquePass987",
        })
        self.assertRedirects(response, reverse("accounts:home"))
        self.user.refresh_from_db()
        self.assertFalse(self.user.must_change_password)
        self.assertTrue(self.user.check_password("New!UniquePass987"))
        self.assertEqual(self.client.get(reverse("auth-me")).status_code, 200)

    def test_invalid_password_change_remains_locked(self):
        self.client.force_login(self.user)
        self.client.post(reverse("accounts:password_change"), {
            "old_password": "incorrect", "new_password1": "New!UniquePass987",
            "new_password2": "New!UniquePass987",
        })
        self.user.refresh_from_db()
        self.assertTrue(self.user.must_change_password)

    def test_logout_while_locked(self):
        self.client.force_login(self.user)
        self.assertRedirects(self.client.post(reverse("accounts:logout")),
                             reverse("accounts:login"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_blank_employee_numbers(self):
        model = get_user_model()
        model.objects.create_user(username="one", employee_number="")
        model.objects.create_user(username="two", employee_number="")

    def test_temporary_password_cannot_be_reused(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("accounts:password_change"), {
            "old_password": "Temporary!Pass123",
            "new_password1": "Temporary!Pass123",
            "new_password2": "Temporary!Pass123",
        })
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.must_change_password)

    def test_staff_cannot_manage_users_or_groups(self):
        from django.contrib.auth.models import Permission
        self.user.is_staff = True
        self.user.must_change_password = False
        self.user.save()
        self.user.user_permissions.add(*Permission.objects.filter(
            content_type__app_label__in=["accounts", "auth"]))
        self.client.force_login(self.user)
        for name in ("admin:accounts_user_changelist", "admin:accounts_user_add",
                     "admin:auth_group_changelist", "admin:auth_group_add"):
            self.assertEqual(self.client.get(reverse(name)).status_code, 403)

    def test_locked_superuser_cannot_access_admin(self):
        admin = get_user_model().objects.create_superuser(
            username="root", password="Temporary!Pass123")
        self.client.force_login(admin)
        self.assertRedirects(self.client.get(reverse("admin:index")),
                             reverse("accounts:password_change"))

    def test_logout_requires_post(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("accounts:logout")).status_code, 405)
