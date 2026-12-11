from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_http_methods
from django.views.decorators.cache import never_cache
from apps.fleet.management_views import admin_only, process_form
from .forms import DriverRegistrationForm, DriverLicenceForm, DriverAuthorisationForm, ReasonForm
from .models import DriverProfile, DriverLicence, DriverAuthorisation
from .services import register_driver, require_driver_permission, verify_licence, authorise_driver, suspend_driver, reinstate_driver, revoke_authorisation


@never_cache
@login_required
@require_http_methods(["GET", "POST"])
def manage(request, action, pk=None):
    admin_only(request)
    data = request.POST if request.method == "POST" else None
    if action == "register":
        return process_form(request, DriverRegistrationForm(data), "Register driver", lambda **fields: register_driver(actor=request.user, **fields))
    if action == "licence":
        def save(**fields):
            require_driver_permission(request.user, "drivers.add_driverlicence", fields["driver"])
            DriverLicence.objects.create(**fields)
        return process_form(request, DriverLicenceForm(data), "Record licence", save)
    if action == "authorise":
        def save(**fields):
            fields["category"] = fields.pop("vehicle_category")
            authorise_driver(actor=request.user, **fields)
        return process_form(request, DriverAuthorisationForm(data), "Authorise driver", save)
    if action in ("suspend", "reinstate"):
        driver = get_object_or_404(DriverProfile, pk=pk)
        service = suspend_driver if action == "suspend" else reinstate_driver
        return process_form(request, ReasonForm(data), action.title()+" driver", lambda reason: service(actor=request.user, driver_id=driver.pk, reason=reason))
    from django.http import Http404
    raise Http404


@never_cache
@login_required
@require_http_methods(["POST"])
def verify(request, pk):
    admin_only(request)
    verify_licence(actor=request.user, licence_id=get_object_or_404(DriverLicence, pk=pk).pk, accepted=True)
    return redirect("registry:index")


@never_cache
@login_required
@require_http_methods(["POST"])
def revoke(request, pk):
    admin_only(request)
    revoke_authorisation(actor=request.user, authorisation_id=get_object_or_404(DriverAuthorisation, pk=pk).pk)
    return redirect("registry:index")
