from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from tempfile import TemporaryDirectory
from apps.fleet.models import VehicleDocument
from apps.fleet.tests import test_registry


class ManagementTests(TestCase):
    def setUp(self):
        self.admin = get_user_model().objects.create_superuser(username="root", must_change_password=False)
        self.user = get_user_model().objects.create_user(username="ordinary", must_change_password=False)

    def test_registry_denies_ordinary_user(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("registry:index")).status_code, 403)

    def test_registry_admin_forms(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse("registry:index")).status_code, 200)
        self.assertEqual(self.client.get(reverse("registry:vehicle_create")).status_code, 200)
        self.assertEqual(self.client.get(reverse("registry:driver_action", args=["register"])).status_code, 200)

    def test_verification_requires_post(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse("registry:document_verify", args=[1])).status_code, 405)


class DocumentTests(TestCase):
    setUp = test_registry.RegistryTests.setUp

    def test_document_upload_verify_download(self):
        with TemporaryDirectory() as directory, override_settings(MEDIA_ROOT=directory):
            self.client.force_login(self.actor)
            response = self.client.post(reverse("registry:document_create"), {"vehicle": self.vehicle.pk, "document_type":"INSURANCE", "document":SimpleUploadedFile("test.pdf", b"%PDF-1.4\n", content_type="application/pdf")})
            self.assertEqual(response.status_code, 302)
            document = VehicleDocument.objects.get()
            self.assertEqual(self.client.post(reverse("registry:document_verify", args=[document.pk])).status_code, 302)
            document.refresh_from_db()
            self.assertEqual(document.verified_by, self.actor)
            response = self.client.get(reverse("registry:document_download", args=[document.pk]))
            self.assertEqual(response.status_code, 200)
            self.assertIn("attachment", response["Content-Disposition"])
            response.close()
            self.client.logout()
            self.assertEqual(self.client.get(reverse("registry:document_download", args=[document.pk])).status_code, 302)

    def test_invalid_upload_rejected(self):
        with TemporaryDirectory() as directory, override_settings(MEDIA_ROOT=directory):
            self.client.force_login(self.actor)
            response = self.client.post(reverse("registry:document_create"), {"vehicle": self.vehicle.pk, "document_type":"INSURANCE", "document":SimpleUploadedFile("fake.pdf", b"<html>not a pdf</html>")})
            self.assertEqual(response.status_code, 200)
            self.assertFalse(VehicleDocument.objects.exists())

    def test_document_verification_is_idempotent(self):
        from apps.fleet.services import verify_document
        document = VehicleDocument.objects.create(vehicle=self.vehicle, document_type="INSURANCE", document="vehicle-documents/example.pdf", uploaded_by=self.actor)
        first = verify_document(actor=self.actor, document_id=document.pk)
        other = get_user_model().objects.create_superuser(username="second", must_change_password=False)
        second = verify_document(actor=other, document_id=document.pk)
        self.assertEqual(first.verified_at, second.verified_at)
        self.assertEqual(second.verified_by, self.actor)

    def test_registry_no_cache(self):
        self.client.force_login(self.actor)
        self.assertIn("no-store", self.client.get(reverse("registry:index")).get("Cache-Control", ""))
