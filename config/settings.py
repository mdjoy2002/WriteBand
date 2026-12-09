"""Django settings for WriteBand."""
from email.utils import parseaddr
import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "django-insecure-writeband-development-key-change-before-deployment",
)
DEBUG = os.environ.get("DJANGO_DEBUG", "True").lower() in {"true", "1", "yes"}
ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
    if host.strip()
]
CSRF_TRUSTED_ORIGINS = [
    origin.strip().rstrip("/")
    for origin in os.environ.get("DJANGO_CSRF_TRUSTED_ORIGINS", "").split(",")
    if origin.strip()
]

if not DEBUG:
    if SECRET_KEY.startswith("django-insecure-") or len(SECRET_KEY) < 50:
        raise RuntimeError("Set DJANGO_SECRET_KEY to a long, random value in production.")
    if (
        not ALLOWED_HOSTS
        or all(host in {"localhost", "127.0.0.1"} for host in ALLOWED_HOSTS)
        or any(host == "*" or host.startswith(".") for host in ALLOWED_HOSTS)
    ):
        raise RuntimeError("Set specific DJANGO_ALLOWED_HOSTS values in production.")
    if not CSRF_TRUSTED_ORIGINS:
        raise RuntimeError("Set DJANGO_CSRF_TRUSTED_ORIGINS in production.")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "accounts.apps.AccountsConfig",
    "practice.apps.PracticeConfig",
    "evaluation.apps.EvaluationConfig",
    "chatbot.apps.ChatbotConfig",
    "dashboard.apps.DashboardConfig",
    "siteconfig.apps.SiteconfigConfig",
    "learning.apps.LearningConfig",
    "reading.apps.ReadingConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "siteconfig.context_processors.site_settings",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

SECURE_SSL_REDIRECT = os.environ.get(
    "DJANGO_SECURE_SSL_REDIRECT",
    str(not DEBUG),
).lower() in {"true", "1", "yes"}
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
SECURE_HSTS_SECONDS = int(
    os.environ.get("DJANGO_SECURE_HSTS_SECONDS", "31536000" if not DEBUG else "0")
)
# PythonAnywhere's shared subdomains must not inherit this site's HSTS policy.
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LOGIN_REDIRECT_URL = "dashboard:index"
LOGOUT_REDIRECT_URL = "home"
EMAIL_BACKEND = os.environ.get(
    "DJANGO_EMAIL_BACKEND",
    "django.core.mail.backends.console.EmailBackend",
)
EMAIL_HOST = os.environ.get("DJANGO_EMAIL_HOST", "")
EMAIL_PORT = int(os.environ.get("DJANGO_EMAIL_PORT", "587"))
EMAIL_USE_TLS = os.environ.get("DJANGO_EMAIL_USE_TLS", "True").lower() in {
    "true",
    "1",
    "yes",
}
EMAIL_HOST_USER = os.environ.get("DJANGO_EMAIL_HOST_USER", "").strip()
EMAIL_HOST_PASSWORD = os.environ.get("DJANGO_EMAIL_HOST_PASSWORD", "").strip()
EMAIL_TIMEOUT = 15
DEFAULT_FROM_EMAIL = os.environ.get("DJANGO_DEFAULT_FROM_EMAIL", "WriteBand <webmaster@localhost>")
BREVO_API_KEY = os.environ.get("BREVO_API_KEY", "").strip()
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.6-flash")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
GROQ_MODEL = os.environ.get("GROQ_MODEL", "openai/gpt-oss-20b")
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
OPENROUTER_MODEL = os.environ.get("OPENROUTER_MODEL", "openai/gpt-4o")
OPENROUTER_HTTP_REFERER = os.environ.get(
    "OPENROUTER_HTTP_REFERER",
    "http://localhost:8000",
).strip()
OPENROUTER_APP_NAME = os.environ.get("OPENROUTER_APP_NAME", "WriteBand").strip()
READING_AI_ENABLED = os.environ.get("READING_AI_ENABLED", "True").lower() in {
    "true",
    "1",
    "yes",
}

if not DEBUG:
    if EMAIL_BACKEND == "django.core.mail.backends.console.EmailBackend":
        raise RuntimeError("Configure a real DJANGO_EMAIL_BACKEND in production.")
    if parseaddr(DEFAULT_FROM_EMAIL)[1].lower().endswith("@localhost"):
        raise RuntimeError("Set DJANGO_DEFAULT_FROM_EMAIL to a verified sender in production.")
    if (
        EMAIL_BACKEND == "accounts.backends.BrevoEmailBackend"
        and not BREVO_API_KEY
    ):
        raise RuntimeError("Set BREVO_API_KEY when using the Brevo email backend.")
    if (
        EMAIL_BACKEND == "django.core.mail.backends.smtp.EmailBackend"
        and not all((EMAIL_HOST, EMAIL_HOST_USER, EMAIL_HOST_PASSWORD))
    ):
        raise RuntimeError(
            "Set DJANGO_EMAIL_HOST, DJANGO_EMAIL_HOST_USER, and "
            "DJANGO_EMAIL_HOST_PASSWORD when using SMTP."
        )
    if not any(
        key.strip() for key in (GEMINI_API_KEY, GROQ_API_KEY, OPENROUTER_API_KEY)
    ):
        raise RuntimeError("Configure at least one AI provider API key in production.")
