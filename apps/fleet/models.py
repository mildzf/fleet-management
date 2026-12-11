from django.conf import settings
from django.db import models
from django.db.models import Q
from django.core.validators import MinValueValidator


class FuelType(models.Model):
    code = models.CharField(max_length=15, unique=True)
    name = models.CharField(max_length=50)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class VehicleCategory(models.Model):
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=80)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Vehicle(models.Model):
    class Status(models.TextChoices):
        SERVICEABLE = "SERVICEABLE"
        RESTRICTED = "RESTRICTED"
        UNDER_MAINTENANCE = "UNDER_MAINTENANCE"
        OUT_OF_SERVICE = "OUT_OF_SERVICE"
        RETIRED = "RETIRED"

    class AssignmentMode(models.TextChoices):
        PERMANENT = "PERMANENT"
        SHARED = "SHARED"
        POOL = "POOL"

    fleet_number = models.CharField(max_length=30, unique=True)
    registration_number = models.CharField(max_length=30, unique=True)
    vin = models.CharField(max_length=50, unique=True, null=True, blank=True)
    make = models.CharField(max_length=80)
    model = models.CharField(max_length=80)
    manufacture_year = models.PositiveIntegerField(null=True, blank=True)
    colour = models.CharField(max_length=50, blank=True)
    category = models.ForeignKey(VehicleCategory, on_delete=models.PROTECT)
    branch = models.ForeignKey("organisation.Branch", on_delete=models.PROTECT)
    department = models.ForeignKey("organisation.Department", null=True, blank=True, on_delete=models.PROTECT)
    fuel_type = models.ForeignKey(FuelType, on_delete=models.PROTECT)
    fuel_tank_capacity = models.DecimalField(max_digits=12, decimal_places=3, null=True, blank=True, validators=[MinValueValidator(0)])
    current_odometer = models.DecimalField(max_digits=12, decimal_places=1, default=0, validators=[MinValueValidator(0)])
    operational_status = models.CharField(max_length=25, choices=Status.choices, default=Status.SERVICEABLE)
    assignment_mode = models.CharField(max_length=20, choices=AssignmentMode.choices, default=AssignmentMode.POOL)
    acquisition_date = models.DateField(null=True, blank=True)
    acquisition_cost = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    photograph = models.ImageField(upload_to="vehicles/", blank=True)
    retired_at = models.DateTimeField(null=True, blank=True)
    retirement_reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=Q(current_odometer__gte=0), name="vehicle_odometer_nonnegative"),
            models.CheckConstraint(condition=Q(fuel_tank_capacity__isnull=True) | Q(fuel_tank_capacity__gt=0), name="vehicle_capacity_positive"),
            models.CheckConstraint(condition=Q(acquisition_cost__isnull=True) | Q(acquisition_cost__gte=0), name="vehicle_cost_nonnegative"),
            models.CheckConstraint(condition=Q(operational_status__in=["SERVICEABLE","RESTRICTED","UNDER_MAINTENANCE","OUT_OF_SERVICE","RETIRED"]), name="vehicle_valid_status"),
            models.CheckConstraint(condition=Q(assignment_mode__in=["PERMANENT","SHARED","POOL"]), name="vehicle_valid_assignment"),
        ]
        indexes = [models.Index(fields=["branch", "operational_status"], name="vehicle_branch_status_idx")]

    def save(self, *args, **kwargs):
        self.vin = self.vin or None
        super().save(*args, **kwargs)

    def __str__(self):
        return self.fleet_number


class VehicleDocument(models.Model):
    vehicle = models.ForeignKey(Vehicle, on_delete=models.PROTECT)
    document_type = models.CharField(max_length=30)
    reference_number = models.CharField(max_length=100, blank=True)
    issued_on = models.DateField(null=True, blank=True)
    expires_on = models.DateField(null=True, blank=True)
    document = models.FileField(upload_to="vehicle-documents/")
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    verified_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    verified_at = models.DateTimeField(null=True, blank=True)


class OdometerReading(models.Model):
    vehicle = models.ForeignKey(Vehicle, on_delete=models.PROTECT)
    reading = models.DecimalField(max_digits=12, decimal_places=1)
    recorded_at = models.DateTimeField(auto_now_add=True)
    recorded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    source_type = models.CharField(max_length=25)
    correction_reason = models.TextField(blank=True)

    class Meta:
        constraints = [models.CheckConstraint(condition=Q(reading__gte=0), name="reading_nonnegative")]


class VehicleStatusHistory(models.Model):
    vehicle = models.ForeignKey(Vehicle, on_delete=models.PROTECT)
    previous_status = models.CharField(max_length=25, choices=Vehicle.Status.choices)
    new_status = models.CharField(max_length=25, choices=Vehicle.Status.choices)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    changed_at = models.DateTimeField(auto_now_add=True)
    reason = models.TextField()


class VehicleTransfer(models.Model):
    vehicle = models.ForeignKey(Vehicle, on_delete=models.PROTECT)
    from_branch = models.ForeignKey("organisation.Branch", on_delete=models.PROTECT, related_name="+")
    to_branch = models.ForeignKey("organisation.Branch", on_delete=models.PROTECT, related_name="+")
    from_department = models.ForeignKey("organisation.Department", null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    to_department = models.ForeignKey("organisation.Department", null=True, blank=True, on_delete=models.PROTECT, related_name="+")
    effective_at = models.DateTimeField(auto_now_add=True)
    reason = models.TextField()
    authorised_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
