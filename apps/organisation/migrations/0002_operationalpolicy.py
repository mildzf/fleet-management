from django.db import migrations, models
from django.db.models import Q, F
from django.core.validators import MinValueValidator
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [("organisation","0001_initial"),("fleet","0001_initial")]
    operations = [
        migrations.CreateModel(name="OperationalPolicy", fields=[
        ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
        ("company", models.OneToOneField("organisation.companysettings", null=True, blank=True, on_delete=django.db.models.deletion.PROTECT)),
        ("branch", models.OneToOneField("organisation.branch", null=True, blank=True, on_delete=django.db.models.deletion.PROTECT)),
        ("vehicle", models.OneToOneField("fleet.vehicle", null=True, blank=True, on_delete=django.db.models.deletion.PROTECT)),
        ("issuing_mode", models.CharField(max_length=25, choices=[(x,x) for x in ("OFFICER","SELF_SERVICE","BOTH")], null=True, blank=True)),
        ("self_service_mode", models.CharField(max_length=25, choices=[(x,x) for x in ("DRIVER","REMOTE_OTP","BOTH")], null=True, blank=True)),
        ("direct_handover_mode", models.CharField(max_length=25, choices=[(x,x) for x in ("INDEPENDENT","SUPERVISED","PROHIBITED")], null=True, blank=True)),
        ("permanent_custody_mode", models.CharField(max_length=25, choices=[(x,x) for x in ("DAILY_RETURN","CONTINUOUS")], null=True, blank=True)),
        ("periodic_inspection_interval_hours", models.PositiveIntegerField(null=True, blank=True)),
        ("overdue_inspection_action", models.CharField(max_length=20, choices=[(x,x) for x in ("WARN","RESTRICT")], null=True, blank=True)),
        ("onsite_fuel_mode", models.CharField(max_length=25, choices=[(x,x) for x in ("ATTENDANT","SELF_SERVICE","BOTH")], null=True, blank=True)),
        ("offsite_fuel_mode", models.CharField(max_length=25, choices=[(x,x) for x in ("PREAUTH","DIRECT","BOTH")], null=True, blank=True))
        ], options={"constraints": [models.CheckConstraint(condition=Q(company__isnull=False, branch__isnull=True, vehicle__isnull=True) | Q(company__isnull=True, branch__isnull=False, vehicle__isnull=True) | Q(company__isnull=True, branch__isnull=True, vehicle__isnull=False), name="policy_exactly_one_owner")]})
    ]
