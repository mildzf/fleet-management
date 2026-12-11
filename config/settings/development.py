from .base import *  # noqa: F403

DEBUG = True
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "development-only-not-for-production")
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1")
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "db.sqlite3"}}
