from .base import *  # noqa: F403
from django.core.exceptions import ImproperlyConfigured

DEBUG = False
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "")
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS")
CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS")
if len(SECRET_KEY) < 50 or SECRET_KEY.startswith(("django-insecure-", "replace-with-")) or not ALLOWED_HOSTS:
    raise ImproperlyConfigured("Configure a strong secret key and allowed hosts.")
for name in ("DB_NAME", "DB_USER", "DB_PASSWORD", "DB_HOST"):
    if not os.getenv(name):
        raise ImproperlyConfigured(f"Missing {name}")
DATABASES = {"default": {
    "ENGINE": "django.db.backends.mysql",
    "NAME": os.environ["DB_NAME"], "USER": os.environ["DB_USER"],
    "PASSWORD": os.environ["DB_PASSWORD"], "HOST": os.environ["DB_HOST"],
    "PORT": os.getenv("DB_PORT", "3306"),
    "OPTIONS": {"charset": "utf8mb4", "init_command": "SET sql_mode='STRICT_TRANS_TABLES'"},
}}
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_SSL_REDIRECT = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"

SESSION_COOKIE_HTTPONLY = True
SECURE_REFERRER_POLICY = 'same-origin'
