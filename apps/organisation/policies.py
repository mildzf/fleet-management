from django.db import models
from django.db.models import Q


class OperationalPolicy(models.Model):
    company = models.OneToOneField("organisation.CompanySettings", null=True, blank=True, on_delete=models.PROTECT)
    branch = models.OneToOneField("organisation.Branch", null=True, blank=True, on_delete=models.PROTECT)
    vehicle = models.OneToOneField("fleet.Vehicle", null=True, blank=True, on_delete=models.PROTECT)
    issuing_mode = models.CharField(max_length=25, choices=[(x,x) for x in ("OFFICER","SELF_SERVICE","BOTH")], null=True, blank=True)
    self_service_mode = models.CharField(max_length=25, choices=[(x,x) for x in ("DRIVER","REMOTE_OTP","BOTH")], null=True, blank=True)
    direct_handover_mode = models.CharField(max_length=25, choices=[(x,x) for x in ("INDEPENDENT","SUPERVISED","PROHIBITED")], null=True, blank=True)
    permanent_custody_mode = models.CharField(max_length=25, choices=[(x,x) for x in ("DAILY_RETURN","CONTINUOUS")], null=True, blank=True)
    periodic_inspection_interval_hours = models.PositiveIntegerField(null=True, blank=True)
    overdue_inspection_action = models.CharField(max_length=20, choices=[(x,x) for x in ("WARN","RESTRICT")], null=True, blank=True)
    onsite_fuel_mode = models.CharField(max_length=25, choices=[(x,x) for x in ("ATTENDANT","SELF_SERVICE","BOTH")], null=True, blank=True)
    offsite_fuel_mode = models.CharField(max_length=25, choices=[(x,x) for x in ("PREAUTH","DIRECT","BOTH")], null=True, blank=True)

    class Meta:
        constraints = [models.CheckConstraint(condition=Q(company__isnull=False, branch__isnull=True, vehicle__isnull=True) | Q(company__isnull=True, branch__isnull=False, vehicle__isnull=True) | Q(company__isnull=True, branch__isnull=True, vehicle__isnull=False), name="policy_exactly_one_owner")]


def resolve_policy(vehicle):
    defaults = {"issuing_mode":"OFFICER", "self_service_mode":"REMOTE_OTP", "direct_handover_mode":"PROHIBITED", "permanent_custody_mode":"DAILY_RETURN", "periodic_inspection_interval_hours":24, "overdue_inspection_action":"RESTRICT", "onsite_fuel_mode":"ATTENDANT", "offsite_fuel_mode":"PREAUTH"}
    for policy in (OperationalPolicy.objects.filter(company_id=1).first(), OperationalPolicy.objects.filter(branch=vehicle.branch).first(), OperationalPolicy.objects.filter(vehicle=vehicle).first()):
        if policy:
            for key in defaults:
                value = getattr(policy, key)
                if value is not None and value != "":
                    defaults[key] = value
    return defaults
