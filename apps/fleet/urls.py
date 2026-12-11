from django.urls import path
from . import management_views as v
from apps.drivers import management_views as d

app_name = "registry"
urlpatterns = [
    path("", v.index, name="index"),
    path("vehicles/new/", v.vehicle_create, name="vehicle_create"),
    path("vehicles/<int:pk>/edit/", v.vehicle_edit, name="vehicle_edit"),
    path("documents/new/", v.document_create, name="document_create"),
    path("documents/<int:pk>/verify/", v.document_verify, name="document_verify"),
    path("documents/<int:pk>/download/", v.document_download, name="document_download"),
    path("drivers/action/<str:action>/", d.manage, name="driver_action"),
    path("drivers/action/<str:action>/<int:pk>/", d.manage, name="driver_object_action"),
    path("licences/<int:pk>/verify/", d.verify, name="licence_verify"),
    path("authorisations/<int:pk>/revoke/", d.revoke, name="authorisation_revoke"),
]
