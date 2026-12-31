"""Configuración del proyecto. Los secretos y lo que cambia por entorno salen de .env."""
import os
from datetime import timedelta
from decimal import Decimal
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def env_bool(name):
    return os.environ.get(name, "0") == "1"


SECRET_KEY = os.environ["SECRET_KEY"]  # sin valor por defecto: si falta, no arranca
DEBUG = env_bool("DEBUG")
ALLOWED_HOSTS = os.environ.get("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "axes",
    "django_otp",
    "django_otp.plugins.otp_totp",
    "billing",
    "security",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django_otp.middleware.OTPMiddleware",
    "security.middleware.RequireOTPMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "shared.middleware.ContentSecurityPolicyMiddleware",
    "axes.middleware.AxesMiddleware",  # siempre al final
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

# SQLite en tu PC; PostgreSQL cuando existe POSTGRES_HOST
if os.environ.get("POSTGRES_HOST"):
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "HOST": os.environ["POSTGRES_HOST"],
            "PORT": os.environ.get("POSTGRES_PORT", "5432"),
            "NAME": os.environ["POSTGRES_DB"],
            "USER": os.environ["POSTGRES_USER"],
            "PASSWORD": os.environ["POSTGRES_PASSWORD"],
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": f"django.contrib.auth.password_validation.{name}"}
    for name in (
        "UserAttributeSimilarityValidator",
        "MinimumLengthValidator",
        "CommonPasswordValidator",
        "NumericPasswordValidator",
    )
]

LANGUAGE_CODE = "es-ec"
TIME_ZONE = "America/Guayaquil"
USE_I18N = True
USE_TZ = True
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": (
            "django.contrib.staticfiles.storage.StaticFilesStorage"
            if DEBUG
            else "whitenoise.storage.CompressedManifestStaticFilesStorage"
        )
    },
}

LOGIN_URL = "security:login"
LOGIN_REDIRECT_URL = "billing:home"
LOGOUT_REDIRECT_URL = "security:login"

# Bloqueo tras 5 intentos fallidos (django-axes)
AUTHENTICATION_BACKENDS = [
    "axes.backends.AxesStandaloneBackend",
    "django.contrib.auth.backends.ModelBackend",
]
AXES_FAILURE_LIMIT = 5
AXES_COOLOFF_TIME = timedelta(minutes=15)
AXES_LOCKOUT_PARAMETERS = [["username", "ip_address"]]
AXES_CLIENT_IP_CALLABLE = "shared.network.client_ip"
TRUST_PROXY = env_bool("TRUST_PROXY")  # 1 solo detrás de Caddy

AUDIT_LOG_FILE = Path(os.environ.get("AUDIT_LOG_FILE", BASE_DIR / "logs" / "audit.jsonl"))
BACKUP_DIR = Path(os.environ.get("BACKUP_DIR", BASE_DIR / "backups"))

REQUIRE_2FA = env_bool("REQUIRE_2FA")  # segundo factor para administradores
MAX_DISCOUNT = Decimal(os.environ.get("MAX_DISCOUNT", "20"))

# Facturación electrónica (datos del emisor)
SRI = {
    "environment": os.environ.get("SRI_ENVIRONMENT", "1"),  # 1 pruebas, 2 producción
    "allow_production": env_bool("SRI_ALLOW_PRODUCTION"),
    "ruc": os.environ.get("SRI_RUC", ""),
    "name": os.environ.get("SRI_NAME", ""),
    "trade_name": os.environ.get("SRI_TRADE_NAME") or os.environ.get("SRI_NAME", ""),
    "address": os.environ.get("SRI_ADDRESS", ""),
    "establishment": os.environ.get("SRI_ESTABLISHMENT", "001"),
    "point": os.environ.get("SRI_POINT", "001"),
    "accounting": os.environ.get("SRI_ACCOUNTING", "NO"),  # obligado a llevar contabilidad
    "certificate": os.environ.get("SRI_CERTIFICATE", ""),  # ruta del .p12
    "password": os.environ.get("SRI_CERTIFICATE_PASSWORD", ""),
}

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"simple": {"format": "{asctime} {levelname} {name} {message}", "style": "{"}},
    "handlers": {"console": {"class": "logging.StreamHandler", "formatter": "simple"}},
    "root": {"handlers": ["console"], "level": os.environ.get("LOG_LEVEL", "WARNING")},
}

if not DEBUG:
    # Producción: todo por HTTPS y cookies protegidas
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = True
    SECURE_REDIRECT_EXEMPT = [r"^health/$"]
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 3600  # subir a 31536000 cuando HTTPS esté estable
    # Subdominios y preload se activan solo si todo el dominio usa HTTPS
    SILENCED_SYSTEM_CHECKS = ["security.W005", "security.W021"]
