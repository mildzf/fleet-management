from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import PasswordChangeView
from django.contrib.auth import update_session_auth_hash
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .forms import DistinctPasswordChangeForm


class RequiredPasswordChangeView(PasswordChangeView):
    template_name = "accounts/password_change.html"
    form_class = DistinctPasswordChangeForm
    success_url = reverse_lazy("accounts:home")

    def form_valid(self, form):
        user = form.save(commit=False)
        user.must_change_password = False
        user.save(update_fields=["password", "must_change_password"])
        update_session_auth_hash(self.request, user)
        return redirect(self.get_success_url())


@login_required
def home(request):
    return render(request, "accounts/home.html")


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def me(request):
    user = request.user
    return Response({"id": user.pk, "username": user.username,
                     "first_name": user.first_name, "last_name": user.last_name,
                     "must_change_password": user.must_change_password})
