import hashlib
import hmac
import json
import time
from contextlib import contextmanager

import pytest
from django.core.exceptions import ImproperlyConfigured
from django.test import Client

from django_pdfgate import signals
from django_pdfgate.views import PDFGateWebhookView

DEFAULT_URL = "/pdfgate/webhook"
BILLING_URL = "/hooks/billing/"

EVENT = {
    "eventId": "evt_1",
    "event": "envelope.completed",
    "timestamp": "2026-12-23T10:00:00.000Z",
    "resource": {"kind": "envelope", "id": "env_1"},
    "data": {
        "envelope": {
            "id": "env_1",
            "documents": [{"sourceDocumentId": "doc_1", "signedDocumentId": "doc_2"}],
        }
    },
}


def sign(body: str, secret: str, timestamp=None) -> str:
    timestamp = int(time.time()) if timestamp is None else timestamp
    digest = hmac.new(
        secret.encode(), f"{timestamp}.{body}".encode(), hashlib.sha256
    ).hexdigest()

    return f"t={timestamp},v1={digest}"


def post(url: str, payload, secret: str = "default-secret", signature=None):
    body = payload if isinstance(payload, str) else json.dumps(payload)
    headers = {}
    if signature is None:
        signature = sign(body, secret)
    if signature:
        headers["x-pdfgate-signature"] = signature

    return Client(enforce_csrf_checks=True).post(
        url, data=body, content_type="application/json", headers=headers
    )


@contextmanager
def capture(signal):
    calls = []

    def receiver(sender, **kwargs):
        calls.append({"sender": sender, **kwargs})

    signal.connect(receiver)
    try:
        yield calls
    finally:
        signal.disconnect(receiver)


def test_verified_delivery_sends_both_signals():
    with (
        capture(signals.webhook_received) as received,
        capture(signals.envelope_completed) as completed,
    ):
        response = post(DEFAULT_URL, EVENT)

    assert response.status_code == 204
    assert len(received) == 1
    assert len(completed) == 1

    call = completed[0]
    assert call["sender"] is PDFGateWebhookView
    assert call["webhook"] == "default"
    assert call["event"]["event_id"] == "evt_1"
    assert call["event"]["event"] == "envelope.completed"
    assert call["event"]["resource"] == {"kind": "envelope", "id": "env_1"}
    documents = call["event"]["data"]["envelope"]["documents"]
    assert documents[0]["signed_document_id"] == "doc_2"
    assert received[0]["event"] == call["event"]


def test_route_accepts_a_trailing_slash():
    assert post(DEFAULT_URL + "/", EVENT).status_code == 204


@pytest.mark.parametrize(
    "event_type, signal_name",
    [
        ("envelope.sent", "envelope_sent"),
        ("envelope.completed", "envelope_completed"),
        ("envelope.expired", "envelope_expired"),
        ("envelope.voided", "envelope_voided"),
        ("envelope.deleted", "envelope_deleted"),
        ("envelope.recipient.signed", "envelope_recipient_signed"),
        ("envelope.recipient.activated", "envelope_recipient_activated"),
        ("envelope.recipient.changed", "envelope_recipient_changed"),
        ("envelope.document.completed", "envelope_document_completed"),
        ("recipient.signature.enrolled", "recipient_signature_enrolled"),
        ("recipient.signature.revoked", "recipient_signature_revoked"),
    ],
)
def test_each_event_type_has_its_signal(event_type, signal_name):
    with capture(getattr(signals, signal_name)) as calls:
        response = post(DEFAULT_URL, {**EVENT, "event": event_type})

    assert response.status_code == 204
    assert len(calls) == 1
    assert calls[0]["event"]["event"] == event_type


def test_every_sdk_event_type_has_a_signal():
    from pdfgate import WebhookEventType

    for event_type in WebhookEventType:
        assert signals.signal_for(event_type.value) is not None, event_type.value


def test_unknown_event_type_sends_only_webhook_received():
    with capture(signals.webhook_received) as received:
        response = post(DEFAULT_URL, {**EVENT, "event": "something.new"})

    assert response.status_code == 204
    assert len(received) == 1
    assert received[0]["event"]["event"] == "something.new"


@pytest.mark.parametrize(
    "signature",
    [
        "",
        "t=1,v1=abc",
        "garbage",
        "t=notanumber,v1=abc",
    ],
)
def test_bad_signature_is_rejected(signature):
    with capture(signals.webhook_received) as received:
        response = post(DEFAULT_URL, EVENT, signature=signature)

    assert response.status_code == 403
    assert received == []


def test_signature_made_with_another_secret_is_rejected():
    with capture(signals.webhook_received) as received:
        response = post(DEFAULT_URL, EVENT, secret="billing-secret")

    assert response.status_code == 403
    assert received == []


def test_expired_signature_is_rejected():
    body = json.dumps(EVENT)
    old = sign(body, "default-secret", timestamp=int(time.time()) - 301)

    assert post(DEFAULT_URL, body, signature=old).status_code == 403


def test_changed_body_is_rejected():
    signature = sign(json.dumps(EVENT), "default-secret")
    changed = json.dumps({**EVENT, "event": "envelope.voided"})

    assert post(DEFAULT_URL, changed, signature=signature).status_code == 403


def test_named_webhook_uses_its_own_secret():
    with capture(signals.envelope_completed) as calls:
        response = post(BILLING_URL, EVENT, secret="billing-secret")

    assert response.status_code == 204
    assert calls[0]["webhook"] == "billing"
    assert post(BILLING_URL, EVENT, secret="default-secret").status_code == 403


def test_default_secret_can_live_in_the_secrets_mapping(settings):
    settings.PDFGATE_WEBHOOK_SECRET = None
    settings.PDFGATE_WEBHOOK_SECRETS = {"default": "mapped-secret"}

    assert post(DEFAULT_URL, EVENT, secret="mapped-secret").status_code == 204


def test_missing_default_secret_is_reported(settings):
    settings.PDFGATE_WEBHOOK_SECRET = ""

    with pytest.raises(ImproperlyConfigured, match="PDFGATE_WEBHOOK_SECRET"):
        post(DEFAULT_URL, EVENT)


def test_missing_named_secret_is_reported():
    with pytest.raises(ImproperlyConfigured, match="PDFGATE_WEBHOOK_SECRETS"):
        post("/hooks/unknown/", EVENT, secret="x")


def test_signed_body_that_is_not_json_is_a_bad_request():
    assert post(DEFAULT_URL, "not json").status_code == 400


def test_signed_body_that_is_not_an_object_is_a_bad_request():
    assert post(DEFAULT_URL, "[1, 2]").status_code == 400


def test_get_is_not_allowed():
    assert Client().get(DEFAULT_URL).status_code == 405


def test_receiver_error_fails_the_delivery():
    def receiver(sender, **kwargs):
        raise RuntimeError("receiver failed")

    signals.envelope_completed.connect(receiver)
    try:
        with pytest.raises(RuntimeError, match="receiver failed"):
            post(DEFAULT_URL, EVENT)
    finally:
        signals.envelope_completed.disconnect(receiver)
