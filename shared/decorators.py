from functools import wraps

from shared import audit_log


def audit_action(action):
    """Decorador con parámetro: registra los POST de una vista basada en función."""

    def decorator(view):
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            response = view(request, *args, **kwargs)
            # Solo se registra si hubo cambio real (POST que terminó en redirect)
            if request.method == "POST" and response.status_code == 302:
                audit_log.record(request.user, action, request.path)
            return response

        return wrapper

    return decorator
