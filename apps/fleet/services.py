from decimal import Decimal
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone
from apps.accounts.permissions import has_scoped_permission
from apps.organisation.models import BranchDepartment
from .models import Vehicle, OdometerReading, VehicleStatusHistory, VehicleTransfer


def require_vehicle_permission(actor, permission, vehicle):
    if not has_scoped_permission(actor, permission, branch_id=vehicle.branch_id, department_id=vehicle.department_id):
        raise PermissionDenied


def validate_location(branch, department):
    if not branch.is_active or (department and (not department.is_active or not BranchDepartment.objects.filter(branch=branch, department=department, is_active=True).exists())):
        raise ValidationError("Invalid organisational location.")


@transaction.atomic
def register_vehicle(*, actor, **fields):
    allowed = {"fleet_number", "registration_number", "vin", "make", "model", "manufacture_year", "colour", "category", "branch", "department", "fuel_type", "fuel_tank_capacity", "current_odometer", "assignment_mode", "acquisition_date", "acquisition_cost"}
    if not fields.keys() <= allowed:
        raise ValidationError("Invalid registration fields.")
    vehicle = Vehicle(**fields)
    vehicle.vin = vehicle.vin or None
    require_vehicle_permission(actor, "fleet.add_vehicle", vehicle)
    validate_location(vehicle.branch, vehicle.department)
    if not vehicle.category.is_active or not vehicle.fuel_type.is_active:
        raise ValidationError("Inactive category or fuel type.")
    vehicle.full_clean()
    vehicle.save()
    OdometerReading.objects.create(vehicle=vehicle, reading=vehicle.current_odometer, recorded_by=actor, source_type="REGISTRATION")
    return vehicle


@transaction.atomic
def record_odometer(*, actor, vehicle_id, reading, correction_reason=""):
    vehicle = Vehicle.objects.select_for_update().get(pk=vehicle_id)
    require_vehicle_permission(actor, "fleet.add_odometerreading", vehicle)
    reading = Decimal(str(reading))
    if not reading.is_finite() or reading < 0:
        raise ValidationError("Invalid odometer.")
    if reading < vehicle.current_odometer:
        require_vehicle_permission(actor, "fleet.change_vehicle", vehicle)
        if not correction_reason.strip():
            raise ValidationError("A correction reason is required.")
    entry = OdometerReading(vehicle=vehicle, reading=reading, recorded_by=actor, source_type="CORRECTION" if correction_reason else "MANUAL", correction_reason=correction_reason)
    entry.full_clean()
    entry.save()
    vehicle.current_odometer = reading
    vehicle.save(update_fields=["current_odometer", "updated_at"])
    return entry


@transaction.atomic
def change_status(*, actor, vehicle_id, status, reason):
    vehicle = Vehicle.objects.select_for_update().get(pk=vehicle_id)
    require_vehicle_permission(actor, "fleet.change_vehicle", vehicle)
    if status not in Vehicle.Status.values or not reason.strip() or vehicle.operational_status == Vehicle.Status.RETIRED:
        raise ValidationError("Invalid status transition or missing reason.")
    if status == vehicle.operational_status:
        raise ValidationError("Status is unchanged.")
    VehicleStatusHistory.objects.create(vehicle=vehicle, previous_status=vehicle.operational_status, new_status=status, changed_by=actor, reason=reason)
    vehicle.operational_status = status
    if status == Vehicle.Status.RETIRED:
        vehicle.retired_at = timezone.now()
        vehicle.retirement_reason = reason
    vehicle.save()
    return vehicle


@transaction.atomic
def transfer_vehicle(*, actor, vehicle_id, branch, department=None, reason):
    vehicle = Vehicle.objects.select_for_update().get(pk=vehicle_id)
    require_vehicle_permission(actor, "fleet.change_vehicle", vehicle)
    if not has_scoped_permission(actor, "fleet.change_vehicle", branch_id=branch.pk, department_id=department.pk if department else None):
        raise PermissionDenied
    validate_location(branch, department)
    if not reason.strip() or vehicle.operational_status == Vehicle.Status.RETIRED:
        raise ValidationError("Transfer not permitted.")
    VehicleTransfer.objects.create(vehicle=vehicle, from_branch=vehicle.branch, to_branch=branch, from_department=vehicle.department, to_department=department, reason=reason, authorised_by=actor)
    vehicle.branch, vehicle.department = branch, department
    vehicle.save()
    return vehicle

@transaction.atomic
def verify_document(*, actor, document_id):
    from .models import VehicleDocument
    document = VehicleDocument.objects.select_for_update().get(pk=document_id)
    require_vehicle_permission(actor, "fleet.change_vehicledocument", document.vehicle)
    if not document.document or (document.issued_on and document.expires_on and document.expires_on < document.issued_on):
        raise ValidationError("Invalid document.")
    if document.verified_at is not None:
        return document
    document.verified_by = actor
    document.verified_at = timezone.now()
    document.save(update_fields=["verified_by", "verified_at"])
    return document


@transaction.atomic
def update_vehicle_details(*, actor, vehicle_id, **fields):
    vehicle = Vehicle.objects.select_for_update().get(pk=vehicle_id)
    require_vehicle_permission(actor, "fleet.change_vehicle", vehicle)
    allowed = {"make", "model", "colour", "manufacture_year", "vin", "registration_number", "assignment_mode", "acquisition_date", "acquisition_cost", "fuel_tank_capacity"}
    if not fields.keys() <= allowed or vehicle.operational_status == Vehicle.Status.RETIRED:
        raise ValidationError("Invalid vehicle update.")
    for key, value in fields.items():
        setattr(vehicle, key, value)
    vehicle.vin = vehicle.vin or None
    vehicle.full_clean()
    vehicle.save()
    return vehicle
