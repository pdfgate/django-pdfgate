import pytest
from django.core.exceptions import ImproperlyConfigured
from pdfgate import PDFGate

from django_pdfgate import get_client


def test_client_is_built_from_the_api_key_setting():
    client = get_client()

    assert isinstance(client, PDFGate)
    assert client.api_key == "test_key"
    assert client.domain == "https://api-sandbox.pdfgate.com"


def test_client_has_the_branding_methods():
    client = get_client()

    for method in (
        "create_branding",
        "list_brandings",
        "get_branding",
        "update_branding",
        "delete_branding",
    ):
        assert callable(getattr(client, method))
        assert callable(getattr(client, f"{method}_async"))


def test_client_has_the_signing_template_methods():
    client = get_client()

    for method in (
        "create_signing_template",
        "list_signing_templates",
        "get_signing_template",
        "update_signing_template",
        "delete_signing_template",
        "create_signing_template_envelope",
    ):
        assert callable(getattr(client, method))
        assert callable(getattr(client, f"{method}_async"))


def test_client_is_reused():
    assert get_client() is get_client()


def test_client_follows_a_changed_api_key(settings):
    settings.PDFGATE_API_KEY = "live_key"

    client = get_client()

    assert client.api_key == "live_key"
    assert client.domain == "https://api.pdfgate.com"


@pytest.mark.parametrize("value", [None, ""])
def test_missing_api_key_is_reported(settings, value):
    settings.PDFGATE_API_KEY = value

    with pytest.raises(ImproperlyConfigured, match="PDFGATE_API_KEY"):
        get_client()


def test_unset_api_key_is_reported(settings):
    del settings.PDFGATE_API_KEY

    with pytest.raises(ImproperlyConfigured, match="PDFGATE_API_KEY"):
        get_client()
