from django.http import JsonResponse
from django.shortcuts import redirect
from django.urls import resolve, Resolver404


class MandatoryPasswordChangeMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = request.user
        if user.is_authenticated and user.must_change_password:
            try:
                name = resolve(request.path_info).view_name
            except Resolver404:
                name = None
            if name not in {"accounts:password_change", "accounts:logout"}:
                if request.path_info.startswith("/api/"):
                    return JsonResponse({"code": "PASSWORD_CHANGE_REQUIRED",
                                         "message": "Change your temporary password."}, status=403)
                return redirect("accounts:password_change")
        return self.get_response(request)
