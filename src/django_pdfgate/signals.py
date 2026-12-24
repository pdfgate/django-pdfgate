"""Django signals sent for verified PDFGate webhook deliveries.

Every signal is sent with two keyword arguments. ``event`` is the verified
webhook event as a dictionary with snake_case keys, and ``webhook`` is the
name of the endpoint that received the delivery.
"""

from django.dispatch import Signal

webhook_received = Signal()
"""Sent for every verified delivery, whatever its event type."""

envelope_sent = Signal()
envelope_completed = Signal()
envelope_expired = Signal()
envelope_voided = Signal()
envelope_deleted = Signal()
envelope_recipient_signed = Signal()
envelope_recipient_activated = Signal()
envelope_recipient_changed = Signal()
envelope_document_completed = Signal()
recipient_signature_enrolled = Signal()
recipient_signature_revoked = Signal()

_SIGNALS_BY_EVENT_TYPE = {
    "envelope.sent": envelope_sent,
    "envelope.completed": envelope_completed,
    "envelope.expired": envelope_expired,
    "envelope.voided": envelope_voided,
    "envelope.deleted": envelope_deleted,
    "envelope.recipient.signed": envelope_recipient_signed,
    "envelope.recipient.activated": envelope_recipient_activated,
    "envelope.recipient.changed": envelope_recipient_changed,
    "envelope.document.completed": envelope_document_completed,
    "recipient.signature.enrolled": recipient_signature_enrolled,
    "recipient.signature.revoked": recipient_signature_revoked,
}


def signal_for(event_type: object) -> Signal | None:
    """Return the signal of a webhook event type.

    Returns ``None`` for event types this package version does not know.
    """
    if not isinstance(event_type, str):
        return None

    return _SIGNALS_BY_EVENT_TYPE.get(event_type)
