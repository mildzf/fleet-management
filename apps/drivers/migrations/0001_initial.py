from django.db import migrations, models
from django.db.models import Q, F
from django.core.validators import MinValueValidator
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [("accounts","0002_organisation_roles"),("fleet","0001_initial")]
    operations = [
        migrations.CreateModel(name="DriverProfile", fields=[
        ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
        ("user", models.OneToOneField("accounts.user", on_delete=django.db.models.deletion.PROTECT)),
        ("photograph", models.ImageField(upload_to="drivers/", blank=True)),
        ("driving_status", models.CharField(max_length=20, choices=[("ACTIVE","Active"),("SUSPENDED","Suspended"),("REVOKED","Revoked"),("INACTIVE","Inactive")], default="ACTIVE")),
        ("authorised_since", models.DateField()),
        ("maximum_active_vehicles", models.PositiveIntegerField(default=1)),
        ("suspension_reason", models.TextField(blank=True)),
        ("suspended_at", models.DateTimeField(null=True, blank=True)),
        ("suspended_by", models.ForeignKey("accounts.user", null=True, blank=True, on_delete=django.db.models.deletion.PROTECT, related_name="+")),
        ("notes", models.TextField(blank=True))
        ], options={"constraints": [models.CheckConstraint(condition=Q(maximum_active_vehicles__gte=1), name="driver_minimum_custody_limit")]}),
        migrations.CreateModel(name="DriverLicence", fields=[
        ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
        ("driver", models.ForeignKey("drivers.driverprofile", on_delete=django.db.models.deletion.PROTECT)),
        ("licence_number", models.CharField(max_length=50)),
        ("issuing_authority", models.CharField(max_length=100)),
        ("issuing_country", models.CharField(max_length=2)),
        ("issued_on", models.DateField()),
        ("expires_on", models.DateField()),
        ("licence_front", models.FileField(upload_to="licences/", blank=True)),
        ("licence_back", models.FileField(upload_to="licences/", blank=True)),
        ("verification_status", models.CharField(max_length=20, choices=[("PENDING","Pending"),("VERIFIED","Verified"),("REJECTED","Rejected")], default="PENDING")),
        ("verified_by", models.ForeignKey("accounts.user", null=True, blank=True, on_delete=django.db.models.deletion.PROTECT)),
        ("verified_at", models.DateTimeField(null=True, blank=True))
        ], options={"constraints": [models.CheckConstraint(condition=Q(expires_on__gte=F("issued_on")), name="licence_valid_dates")]}),
        migrations.CreateModel(name="DriverAuthorisation", fields=[
        ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
        ("driver", models.ForeignKey("drivers.driverprofile", on_delete=django.db.models.deletion.PROTECT)),
        ("vehicle_category", models.ForeignKey("fleet.vehiclecategory", on_delete=django.db.models.deletion.PROTECT)),
        ("licence", models.ForeignKey("drivers.driverlicence", null=True, blank=True, on_delete=django.db.models.deletion.PROTECT)),
        ("valid_from", models.DateField()),
        ("valid_until", models.DateField(null=True, blank=True)),
        ("authorised_by", models.ForeignKey("accounts.user", on_delete=django.db.models.deletion.PROTECT)),
        ("revoked_at", models.DateTimeField(null=True, blank=True)),
        ("restrictions", models.TextField(blank=True))
        ], options={"constraints": [models.CheckConstraint(condition=Q(valid_until__isnull=True) | Q(valid_until__gte=F("valid_from")), name="driver_authorisation_dates")]}),
        migrations.CreateModel(name="CustodyException", fields=[
        ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
        ("driver", models.ForeignKey("drivers.driverprofile", on_delete=django.db.models.deletion.PROTECT)),
        ("permitted_vehicle_count", models.PositiveIntegerField()),
        ("valid_from", models.DateTimeField()),
        ("valid_until", models.DateTimeField()),
        ("reason", models.TextField()),
        ("approved_by", models.ForeignKey("accounts.user", on_delete=django.db.models.deletion.PROTECT)),
        ("revoked_at", models.DateTimeField(null=True, blank=True))
        ], options={"constraints": [
                    models.CheckConstraint(condition=Q(valid_until__gt=F("valid_from")), name="custody_exception_dates"),
                    models.CheckConstraint(condition=Q(permitted_vehicle_count__gt=1), name="custody_exception_count"),
                ]})
    ]
