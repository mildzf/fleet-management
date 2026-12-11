from django.contrib import admin
from django.urls import include, path
from apps.accounts.views import me

urlpatterns = [
    path("registry/", include("apps.fleet.urls")),
    path("admin/", admin.site.urls),
    path("api/v1/auth/me/", me, name="auth-me"),
    path("", include("apps.accounts.urls")),
]
