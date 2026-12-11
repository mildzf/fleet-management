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
