"""Builds the PDFGate SDK client from the Django settings."""

from functools import lru_cache

from pdfgate import PDFGate

from .conf import get_api_key


@lru_cache(maxsize=8)
def _build_client(api_key: str) -> PDFGate:
    return PDFGate(api_key=api_key)


def get_client() -> PDFGate:
    """Return the PDFGate SDK client for ``PDFGATE_API_KEY``.

    The client is created once per API key and reused. Every method of the
    SDK is available on it, including the ``*_async`` variants.

    Raises:
        ImproperlyConfigured: If ``PDFGATE_API_KEY`` is missing or empty.
    """
    return _build_client(get_api_key())
