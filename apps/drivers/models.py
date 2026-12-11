from django.conf import settings
from django.db import models
from django.db.models import Q, F


class DriverProfile(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE"
        SUSPENDED = "SUSPENDED"
        REVOKED = "REVOKED"
        INACTIVE = "INACTIVE"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    photograph = models.ImageField(upload_to="drivers/", blank=True)
    driving_status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    authorised_since = models.DateField()
    maximum_active_vehicles = models.PositiveIntegerField(default=1)
    suspension_reason = models.TextField(blank=True)
    suspended_at = models.DateTimeField(null=True, blank=True)
    suspended_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    notes = models.TextField(blank=True)

    class Meta:
        constraints = [models.CheckConstraint(condition=Q(maximum_active_vehicles__gte=1), name="driver_minimum_custody_limit")]

    def __str__(self):
        return str(self.user)


class DriverLicence(models.Model):
    class Verification(models.TextChoices):
        PENDING = "PENDING"
        VERIFIED = "VERIFIED"
        REJECTED = "REJECTED"

    driver = models.ForeignKey(DriverProfile, on_delete=models.PROTECT)
    licence_number = models.CharField(max_length=50)
    issuing_authority = models.CharField(max_length=100)
    issuing_country = models.CharField(max_length=2)
    issued_on = models.DateField()
    expires_on = models.DateField()
    licence_front = models.FileField(upload_to="licences/", blank=True)
    licence_back = models.FileField(upload_to="licences/", blank=True)
    verification_status = models.CharField(max_length=20, choices=Verification.choices, default=Verification.PENDING)
    verified_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT)
    verified_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [models.CheckConstraint(condition=Q(expires_on__gte=F("issued_on")), name="licence_valid_dates")]


class DriverAuthorisation(models.Model):
    driver = models.ForeignKey(DriverProfile, on_delete=models.PROTECT)
    vehicle_category = models.ForeignKey("fleet.VehicleCategory", on_delete=models.PROTECT)
    licence = models.ForeignKey(DriverLicence, null=True, blank=True, on_delete=models.PROTECT)
    valid_from = models.DateField()
    valid_until = models.DateField(null=True, blank=True)
    authorised_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    revoked_at = models.DateTimeField(null=True, blank=True)
    restrictions = models.TextField(blank=True)

    class Meta:
        constraints = [models.CheckConstraint(condition=Q(valid_until__isnull=True) | Q(valid_until__gte=F("valid_from")), name="driver_authorisation_dates")]


class CustodyException(models.Model):
    driver = models.ForeignKey(DriverProfile, on_delete=models.PROTECT)
    permitted_vehicle_count = models.PositiveIntegerField()
    valid_from = models.DateTimeField()
    valid_until = models.DateTimeField()
    reason = models.TextField()
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    revoked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(valid_until__gt=F("valid_from")), name="custody_exception_dates"),
            models.CheckConstraint(condition=Q(permitted_vehicle_count__gt=1), name="custody_exception_count"),
        ]
