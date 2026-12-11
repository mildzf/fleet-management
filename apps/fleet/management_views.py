from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_http_methods
from django.views.decorators.cache import never_cache
from django.db import IntegrityError, transaction
from .forms import VehicleRegistrationForm, VehicleDetailsForm, VehicleDocumentForm
from .models import Vehicle, VehicleDocument
from .services import register_vehicle, update_vehicle_details, verify_document, require_vehicle_permission


def admin_only(request):
    if not request.user.is_superuser or not request.user.is_active or request.user.must_change_password:
        raise PermissionDenied


def process_form(request, form, title, action):
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                action(**form.cleaned_data)
        except ValidationError as exc:
            form.add_error(None, ValidationError(exc.messages))
        except IntegrityError:
            form.add_error(None, "The record conflicts with existing data. Refresh and try again.")
        else:
            return redirect("registry:index")
    return render(request, "registry/form.html", {"form": form, "heading": title})


@never_cache
@login_required
def index(request):
    admin_only(request)
    from apps.drivers.models import DriverProfile, DriverLicence, DriverAuthorisation
    return render(request, "registry/index.html", {"vehicles": Vehicle.objects.all(), "documents": VehicleDocument.objects.all(), "drivers": DriverProfile.objects.all(), "licences": DriverLicence.objects.all(), "authorisations": DriverAuthorisation.objects.all()})


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def vehicle_create(request):
    admin_only(request)
    return process_form(request, VehicleRegistrationForm(request.POST if request.method == "POST" else None), "Register vehicle", lambda **data: register_vehicle(actor=request.user, **data))


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def vehicle_edit(request, pk):
    admin_only(request)
    vehicle = get_object_or_404(Vehicle, pk=pk)
    return process_form(request, VehicleDetailsForm(request.POST if request.method == "POST" else None, instance=vehicle), "Edit vehicle", lambda **data: update_vehicle_details(actor=request.user, vehicle_id=pk, **data))


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def document_create(request):
    admin_only(request)
    from django.db import transaction
    def save(**data):
        require_vehicle_permission(request.user, "fleet.add_vehicledocument", data["vehicle"])
        with transaction.atomic():
            VehicleDocument.objects.create(uploaded_by=request.user, **data)
    return process_form(request, VehicleDocumentForm(request.POST if request.method == "POST" else None, request.FILES if request.method == "POST" else None), "Upload vehicle document", save)


@never_cache
@login_required
@require_http_methods(["POST"])
def document_verify(request, pk):
    admin_only(request)
    from django.http import HttpResponseBadRequest
    try:
        verify_document(actor=request.user, document_id=get_object_or_404(VehicleDocument, pk=pk).pk)
    except ValidationError:
        return HttpResponseBadRequest("Document cannot be verified.")
    return redirect("registry:index")


@never_cache
@login_required
@require_http_methods(["GET"])
def document_download(request, pk):
    from django.http import FileResponse, Http404
    admin_only(request)
    document = get_object_or_404(VehicleDocument, pk=pk)
    require_vehicle_permission(request.user, "fleet.view_vehicledocument", document.vehicle)
    try:
        handle = document.document.open("rb")
    except (FileNotFoundError, ValueError):
        raise Http404
    response = FileResponse(handle, as_attachment=True, filename="vehicle-document.pdf", content_type="application/octet-stream")
    response["Cache-Control"] = "private, no-store"
    response["X-Content-Type-Options"] = "nosniff"
    return response
