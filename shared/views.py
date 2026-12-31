from django.db import connection
from django.http import JsonResponse


def health(request):
    """Lo consultan Docker y el monitor: responde 200 si hay base de datos."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except Exception:  # cualquier fallo significa "no disponible"
        return JsonResponse({"status": "error"}, status=503)
    return JsonResponse({"status": "ok"})
