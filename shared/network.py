from django.conf import settings


def client_ip(request):
    """Detrás del proxy, la IP real es la última que agregó Caddy."""
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
    if settings.TRUST_PROXY and forwarded:
        return forwarded.split(",")[-1].strip()
    return request.META.get("REMOTE_ADDR", "")
