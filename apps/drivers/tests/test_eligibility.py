from datetime import timedelta
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from apps.drivers.models import DriverProfile, DriverLicence, CustodyException
from apps.drivers.services import eligible_to_drive, verify_licence, authorise_driver, suspend_driver, custody_limit
from apps.fleet.models import VehicleCategory


class EligibilityTests(TestCase):
    def setUp(self):
        users = get_user_model().objects
        self.actor = users.create_superuser(username="admin", must_change_password=False)
        self.user = users.create_user(username="driver", must_change_password=False)
        self.day = timezone.localdate()
        self.driver = DriverProfile.objects.create(user=self.user, authorised_since=self.day)
        self.category = VehicleCategory.objects.create(code="CAR", name="Car")
        self.licence = DriverLicence.objects.create(driver=self.driver, licence_number="L1", issuing_authority="Authority", issuing_country="LC", issued_on=self.day, expires_on=self.day+timedelta(days=30))

    def authorise(self):
        self.licence = verify_licence(actor=self.actor, licence_id=self.licence.pk, accepted=True)
        return authorise_driver(actor=self.actor, driver=self.driver, category=self.category, licence=self.licence, valid_from=self.day)

    def test_verified_authorisation_required(self):
        self.assertFalse(eligible_to_drive(self.driver, self.category))
        self.authorise()
        self.assertTrue(eligible_to_drive(self.driver, self.category))
        self.assertFalse(eligible_to_drive(self.driver, self.category, self.day+timedelta(days=31)))

    def test_suspension_blocks_eligibility(self):
        self.authorise()
        self.driver = suspend_driver(actor=self.actor, driver_id=self.driver.pk, reason="Review")
        self.assertFalse(eligible_to_drive(self.driver, self.category))

    def test_temporary_custody_exception(self):
        now = timezone.now()
        self.assertEqual(custody_limit(self.driver, now), 1)
        CustodyException.objects.create(driver=self.driver, permitted_vehicle_count=2, valid_from=now, valid_until=now+timedelta(hours=1), reason="Approved", approved_by=self.actor)
        self.assertEqual(custody_limit(self.driver, now), 2)
        self.assertEqual(custody_limit(self.driver, now+timedelta(hours=2)), 1)

    def test_reinstatement_and_revocation(self):
        from apps.drivers.services import reinstate_driver, revoke_authorisation
        entry = self.authorise()
        suspend_driver(actor=self.actor, driver_id=self.driver.pk, reason="Review")
        self.assertFalse(eligible_to_drive(self.driver, self.category))
        reinstate_driver(actor=self.actor, driver_id=self.driver.pk, reason="Cleared")
        self.assertTrue(eligible_to_drive(self.driver, self.category))
        revoke_authorisation(actor=self.actor, authorisation_id=entry.pk)
        self.assertFalse(eligible_to_drive(self.driver, self.category))
