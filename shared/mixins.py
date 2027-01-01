from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import ProtectedError
from django.shortcuts import redirect

from shared import audit_log


def is_admin(user):
    return user.is_authenticated and (
        user.is_superuser or user.groups.filter(name="Administrador").exists()
    )


class AdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Solo el rol Administrador o el superusuario."""

    def test_func(self):
        return is_admin(self.request.user)


class AuditMixin:
    """Registra en la bitácora cada formulario guardado."""

    def form_valid(self, form):
        response = super().form_valid(form)
        audit_log.record(self.request.user, type(self).__name__, self.request.path)
        return response


class ProtectedDeleteMixin:
    """Evita el error 500 al borrar algo que otros registros usan."""

    def form_valid(self, form):
        try:
            return super().form_valid(form)
        except ProtectedError:
            messages.error(
                self.request,
                "No se puede eliminar: tiene registros asociados. Desactívelo.",
            )
            return redirect(self.success_url)
