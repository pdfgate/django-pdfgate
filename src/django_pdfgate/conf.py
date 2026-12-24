"""Reads the PDFGate settings from the Django settings module."""

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured

DEFAULT_WEBHOOK = "default"


def get_api_key() -> str:
    """Return ``PDFGATE_API_KEY`` from the Django settings.

    Raises:
        ImproperlyConfigured: If the setting is missing or empty.
    """
    api_key: str | None = getattr(settings, "PDFGATE_API_KEY", None)
    if not api_key:
        raise ImproperlyConfigured("Set PDFGATE_API_KEY in your Django settings.")

    return api_key


def get_webhook_secret(webhook: str = DEFAULT_WEBHOOK) -> str:
    """Return the signing secret of a webhook by its name.

    ``PDFGATE_WEBHOOK_SECRETS`` maps webhook names to secrets. The name
    ``default`` falls back to ``PDFGATE_WEBHOOK_SECRET``.

    Raises:
        ImproperlyConfigured: If no secret is set for the name.
    """
    secrets = getattr(settings, "PDFGATE_WEBHOOK_SECRETS", None) or {}
    secret: str | None = secrets.get(webhook)

    if not secret and webhook == DEFAULT_WEBHOOK:
        secret = getattr(settings, "PDFGATE_WEBHOOK_SECRET", None)

    if not secret:
        if webhook == DEFAULT_WEBHOOK:
            raise ImproperlyConfigured(
                "Set PDFGATE_WEBHOOK_SECRET in your Django settings."
            )
        raise ImproperlyConfigured(
            f'Add a secret for "{webhook}" to PDFGATE_WEBHOOK_SECRETS in your '
            "Django settings."
        )

    return secret
