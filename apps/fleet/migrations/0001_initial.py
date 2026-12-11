from django.db import migrations, models
from django.db.models import Q, F
from django.core.validators import MinValueValidator
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [("accounts","0002_organisation_roles"),("organisation","0001_initial")]
    operations = [
        migrations.CreateModel(name="FuelType", fields=[
        ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
        ("code", models.CharField(max_length=15, unique=True)),
        ("name", models.CharField(max_length=50)),
        ("is_active", models.BooleanField(default=True))
        ], options={}),
        migrations.CreateModel(name="VehicleCategory", fields=[
        ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
        ("code", models.CharField(max_length=20, unique=True)),
        ("name", models.CharField(max_length=80)),
        ("description", models.TextField(blank=True)),
        ("is_active", models.BooleanField(default=True))
        ], options={}),
        migrations.CreateModel(name="Vehicle", fields=[
        ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
        ("fleet_number", models.CharField(max_length=30, unique=True)),
        ("registration_number", models.CharField(max_length=30, unique=True)),
        ("vin", models.CharField(max_length=50, unique=True, null=True, blank=True)),
        ("make", models.CharField(max_length=80)),
        ("model", models.CharField(max_length=80)),
        ("manufacture_year", models.PositiveIntegerField(null=True, blank=True)),
        ("colour", models.CharField(max_length=50, blank=True)),
        ("category", models.ForeignKey("fleet.vehiclecategory", on_delete=django.db.models.deletion.PROTECT)),
        ("branch", models.ForeignKey("organisation.branch", on_delete=django.db.models.deletion.PROTECT)),
        ("department", models.ForeignKey("organisation.department", null=True, blank=True, on_delete=django.db.models.deletion.PROTECT)),
        ("fuel_type", models.ForeignKey("fleet.fueltype", on_delete=django.db.models.deletion.PROTECT)),
        ("fuel_tank_capacity", models.DecimalField(max_digits=12, decimal_places=3, null=True, blank=True, validators=[MinValueValidator(0)])),
        ("current_odometer", models.DecimalField(max_digits=12, decimal_places=1, default=0, validators=[MinValueValidator(0)])),
        ("operational_status", models.CharField(max_length=25, choices=[("SERVICEABLE","Serviceable"),("RESTRICTED","Restricted"),("UNDER_MAINTENANCE","Under Maintenance"),("OUT_OF_SERVICE","Out Of Service"),("RETIRED","Retired")], default="SERVICEABLE")),
        ("assignment_mode", models.CharField(max_length=20, choices=[("PERMANENT","Permanent"),("SHARED","Shared"),("POOL","Pool")], default="POOL")),
        ("acquisition_date", models.DateField(null=True, blank=True)),
        ("acquisition_cost", models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])),
        ("photograph", models.ImageField(upload_to="vehicles/", blank=True)),
        ("retired_at", models.DateTimeField(null=True, blank=True)),
        ("retirement_reason", models.TextField(blank=True)),
        ("created_at", models.DateTimeField(auto_now_add=True)),
        ("updated_at", models.DateTimeField(auto_now=True))
        ], options={"constraints": [
                    models.CheckConstraint(condition=Q(current_odometer__gte=0), name="vehicle_odometer_nonnegative"),
                    models.CheckConstraint(condition=Q(fuel_tank_capacity__isnull=True) | Q(fuel_tank_capacity__gt=0), name="vehicle_capacity_positive"),
                    models.CheckConstraint(condition=Q(acquisition_cost__isnull=True) | Q(acquisition_cost__gte=0), name="vehicle_cost_nonnegative"),
                    models.CheckConstraint(condition=Q(operational_status__in=["SERVICEABLE","RESTRICTED","UNDER_MAINTENANCE","OUT_OF_SERVICE","RETIRED"]), name="vehicle_valid_status"),
                    models.CheckConstraint(condition=Q(assignment_mode__in=["PERMANENT","SHARED","POOL"]), name="vehicle_valid_assignment"),
                ],"indexes": [models.Index(fields=["branch", "operational_status"], name="vehicle_branch_status_idx")]}),
        migrations.CreateModel(name="VehicleDocument", fields=[
        ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
        ("vehicle", models.ForeignKey("fleet.vehicle", on_delete=django.db.models.deletion.PROTECT)),
        ("document_type", models.CharField(max_length=30)),
        ("reference_number", models.CharField(max_length=100, blank=True)),
        ("issued_on", models.DateField(null=True, blank=True)),
        ("expires_on", models.DateField(null=True, blank=True)),
        ("document", models.FileField(upload_to="vehicle-documents/")),
        ("uploaded_by", models.ForeignKey("accounts.user", on_delete=django.db.models.deletion.PROTECT, related_name="+")),
        ("verified_by", models.ForeignKey("accounts.user", null=True, blank=True, on_delete=django.db.models.deletion.PROTECT, related_name="+")),
        ("verified_at", models.DateTimeField(null=True, blank=True))
        ], options={}),
        migrations.CreateModel(name="OdometerReading", fields=[
        ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
        ("vehicle", models.ForeignKey("fleet.vehicle", on_delete=django.db.models.deletion.PROTECT)),
        ("reading", models.DecimalField(max_digits=12, decimal_places=1)),
        ("recorded_at", models.DateTimeField(auto_now_add=True)),
        ("recorded_by", models.ForeignKey("accounts.user", on_delete=django.db.models.deletion.PROTECT)),
        ("source_type", models.CharField(max_length=25)),
        ("correction_reason", models.TextField(blank=True))
        ], options={"constraints": [models.CheckConstraint(condition=Q(reading__gte=0), name="reading_nonnegative")]}),
        migrations.CreateModel(name="VehicleStatusHistory", fields=[
        ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
        ("vehicle", models.ForeignKey("fleet.vehicle", on_delete=django.db.models.deletion.PROTECT)),
        ("previous_status", models.CharField(max_length=25, choices=[("SERVICEABLE","Serviceable"),("RESTRICTED","Restricted"),("UNDER_MAINTENANCE","Under Maintenance"),("OUT_OF_SERVICE","Out Of Service"),("RETIRED","Retired")])),
        ("new_status", models.CharField(max_length=25, choices=[("SERVICEABLE","Serviceable"),("RESTRICTED","Restricted"),("UNDER_MAINTENANCE","Under Maintenance"),("OUT_OF_SERVICE","Out Of Service"),("RETIRED","Retired")])),
        ("changed_by", models.ForeignKey("accounts.user", on_delete=django.db.models.deletion.PROTECT)),
        ("changed_at", models.DateTimeField(auto_now_add=True)),
        ("reason", models.TextField())
        ], options={}),
        migrations.CreateModel(name="VehicleTransfer", fields=[
        ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
        ("vehicle", models.ForeignKey("fleet.vehicle", on_delete=django.db.models.deletion.PROTECT)),
        ("from_branch", models.ForeignKey("organisation.branch", on_delete=django.db.models.deletion.PROTECT, related_name="+")),
        ("to_branch", models.ForeignKey("organisation.branch", on_delete=django.db.models.deletion.PROTECT, related_name="+")),
        ("from_department", models.ForeignKey("organisation.department", null=True, blank=True, on_delete=django.db.models.deletion.PROTECT, related_name="+")),
        ("to_department", models.ForeignKey("organisation.department", null=True, blank=True, on_delete=django.db.models.deletion.PROTECT, related_name="+")),
        ("effective_at", models.DateTimeField(auto_now_add=True)),
        ("reason", models.TextField()),
        ("authorised_by", models.ForeignKey("accounts.user", on_delete=django.db.models.deletion.PROTECT))
        ], options={})
    ]
