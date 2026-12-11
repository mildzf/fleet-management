from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError, PermissionDenied
from django.test import TestCase
from apps.organisation.models import Branch, CompanySettings
from apps.organisation.policies import OperationalPolicy, resolve_policy
from apps.fleet.models import Vehicle, VehicleCategory, FuelType, OdometerReading
from apps.fleet.services import register_vehicle, record_odometer, change_status


class RegistryTests(TestCase):
    def setUp(self):
        self.actor = get_user_model().objects.create_superuser(username="admin", must_change_password=False)
        self.branch = Branch.objects.create(code="N", name="North")
        self.category = VehicleCategory.objects.create(code="CAR", name="Car")
        self.fuel = FuelType.objects.create(code="PET", name="Petrol")
        self.vehicle = register_vehicle(actor=self.actor, fleet_number="F1", registration_number="R1", make="Example", model="Car", branch=self.branch, category=self.category, fuel_type=self.fuel, current_odometer=100)

    def test_registration_records_odometer(self):
        self.assertEqual(OdometerReading.objects.get(vehicle=self.vehicle).reading, 100)

    def test_odometer_correction_requires_reason(self):
        with self.assertRaises(ValidationError):
            record_odometer(actor=self.actor, vehicle_id=self.vehicle.pk, reading=90)
        record_odometer(actor=self.actor, vehicle_id=self.vehicle.pk, reading=90, correction_reason="Entry error")
        self.vehicle.refresh_from_db()
        self.assertEqual(self.vehicle.current_odometer, 90)

    def test_retirement_terminal(self):
        change_status(actor=self.actor, vehicle_id=self.vehicle.pk, status=Vehicle.Status.RETIRED, reason="Sold")
        with self.assertRaises(ValidationError):
            change_status(actor=self.actor, vehicle_id=self.vehicle.pk, status=Vehicle.Status.SERVICEABLE, reason="Reopen")

    def test_unauthorised_odometer(self):
        user = get_user_model().objects.create_user(username="other", must_change_password=False)
        with self.assertRaises(PermissionDenied):
            record_odometer(actor=user, vehicle_id=self.vehicle.pk, reading=110)

    def test_policy_field_inheritance(self):
        company = CompanySettings.objects.create(name="Example")
        OperationalPolicy.objects.create(company=company, issuing_mode="BOTH", periodic_inspection_interval_hours=48)
        OperationalPolicy.objects.create(branch=self.branch, issuing_mode="OFFICER")
        OperationalPolicy.objects.create(vehicle=self.vehicle, issuing_mode="SELF_SERVICE")
        policy = resolve_policy(self.vehicle)
        self.assertEqual(policy["issuing_mode"], "SELF_SERVICE")
        self.assertEqual(policy["periodic_inspection_interval_hours"], 48)
