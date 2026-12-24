"""Django settings for the test suite."""

SECRET_KEY = "test-secret-key"
USE_TZ = True
ROOT_URLCONF = "tests.urls"
ALLOWED_HOSTS = ["testserver"]
DATABASES: dict[str, dict[str, str]] = {}

MIDDLEWARE = [
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
]

STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.InMemoryStorage"},
    "archive": {"BACKEND": "django.core.files.storage.InMemoryStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}

PDFGATE_API_KEY = "test_key"
PDFGATE_WEBHOOK_SECRET = "default-secret"
PDFGATE_WEBHOOK_SECRETS = {"billing": "billing-secret"}
