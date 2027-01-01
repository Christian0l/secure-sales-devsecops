"""Exige el segundo factor a los administradores."""
from django.conf import settings
from django.shortcuts import redirect
from django.urls import reverse


def is_admin(user):
    return user.is_superuser or user.groups.filter(name="Administrador").exists()


class RequireOTPMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = request.user
        if (
            settings.REQUIRE_2FA
            and user.is_authenticated
            and not user.is_verified()
            and not request.path.startswith(("/security/otp/", "/security/logout/", "/health/"))
            and is_admin(user)
        ):
            return redirect(reverse("security:otp"))
        return self.get_response(request)
