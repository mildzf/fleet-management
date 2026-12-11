from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from apps.accounts.permissions import has_scoped_permission
from .models import DriverProfile, DriverLicence, DriverAuthorisation, CustodyException


def require_driver_permission(actor, permission, driver):
    if not has_scoped_permission(actor, permission, branch_id=driver.user.home_branch_id, department_id=driver.user.department_id):
        raise PermissionDenied


def eligible_to_drive(driver, category, on_date=None):
    driver = DriverProfile.objects.select_related("user").get(pk=driver.pk)
    day = on_date or timezone.localdate()
    if not driver.user.is_active or driver.user.must_change_password or driver.driving_status != DriverProfile.Status.ACTIVE or driver.authorised_since > day or not category.is_active:
        return False
    return DriverAuthorisation.objects.filter(driver=driver, vehicle_category=category, revoked_at__isnull=True, valid_from__lte=day, licence__driver=driver, licence__verification_status=DriverLicence.Verification.VERIFIED, licence__issued_on__lte=day, licence__expires_on__gte=day).filter(Q(valid_until__isnull=True) | Q(valid_until__gte=day)).exists()


@transaction.atomic
def verify_licence(*, actor, licence_id, accepted):
    licence = DriverLicence.objects.select_for_update().get(pk=licence_id)
    require_driver_permission(actor, "drivers.change_driverlicence", licence.driver)
    target = DriverLicence.Verification.VERIFIED if accepted else DriverLicence.Verification.REJECTED
    if licence.verification_status == target and licence.verified_at is not None:
        return licence
    licence.verification_status = target
    licence.verified_by = actor
    licence.verified_at = timezone.now()
    licence.save()
    return licence


@transaction.atomic
def authorise_driver(*, actor, driver, category, licence, valid_from, valid_until=None, restrictions=""):
    driver = DriverProfile.objects.select_for_update().get(pk=driver.pk)
    require_driver_permission(actor, "drivers.add_driverauthorisation", driver)
    licence = DriverLicence.objects.select_for_update().get(pk=licence.pk)
    if licence.driver_id != driver.pk or licence.verification_status != DriverLicence.Verification.VERIFIED or not category.is_active or not licence.issued_on <= valid_from <= licence.expires_on:
        raise ValidationError("A valid verified licence belonging to the driver is required.")
    entry = DriverAuthorisation(driver=driver, vehicle_category=category, licence=licence, valid_from=valid_from, valid_until=valid_until, authorised_by=actor, restrictions=restrictions)
    entry.full_clean()
    entry.save()
    return entry


@transaction.atomic
def suspend_driver(*, actor, driver_id, reason):
    driver = DriverProfile.objects.select_for_update().get(pk=driver_id)
    require_driver_permission(actor, "drivers.change_driverprofile", driver)
    if not reason.strip():
        raise ValidationError("Suspension reason required.")
    driver.driving_status = DriverProfile.Status.SUSPENDED
    driver.suspension_reason = reason
    driver.suspended_at = timezone.now()
    driver.suspended_by = actor
    driver.save()
    return driver


def custody_limit(driver, at=None):
    at = at or timezone.now()
    counts = CustodyException.objects.filter(driver=driver, revoked_at__isnull=True, valid_from__lte=at, valid_until__gt=at).values_list("permitted_vehicle_count", flat=True)
    return max([1, *counts])

@transaction.atomic
def register_driver(*, actor, user, authorised_since, notes=""):
    from django.contrib.auth import get_user_model
    user = get_user_model().objects.select_for_update().get(pk=user.pk)
    driver = DriverProfile(user=user, authorised_since=authorised_since, notes=notes)
    require_driver_permission(actor, "drivers.add_driverprofile", driver)
    if not user.is_active:
        raise ValidationError("Inactive employee.")
    driver.full_clean()
    driver.save()
    return driver


@transaction.atomic
def reinstate_driver(*, actor, driver_id, reason):
    driver = DriverProfile.objects.select_for_update().get(pk=driver_id)
    require_driver_permission(actor, "drivers.change_driverprofile", driver)
    if driver.driving_status != DriverProfile.Status.SUSPENDED or not driver.user.is_active or not reason.strip():
        raise ValidationError("Only an active employee with a suspended driving profile can be reinstated.")
    driver.driving_status = DriverProfile.Status.ACTIVE
    driver.notes += "\nReinstated by user %s at %s: %s" % (actor.pk, timezone.now().isoformat(), reason)
    driver.save(update_fields=["driving_status", "notes"])
    return driver


@transaction.atomic
def revoke_authorisation(*, actor, authorisation_id):
    entry = DriverAuthorisation.objects.select_for_update().get(pk=authorisation_id)
    require_driver_permission(actor, "drivers.change_driverauthorisation", entry.driver)
    if entry.revoked_at is None:
        entry.revoked_at = timezone.now()
        entry.save(update_fields=["revoked_at"])
    return entry
