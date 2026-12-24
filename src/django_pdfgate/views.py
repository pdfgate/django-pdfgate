"""Receives PDFGate webhook deliveries."""

from django.http import (
    HttpRequest,
    HttpResponse,
    HttpResponseBadRequest,
    HttpResponseForbidden,
)
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from pdfgate import WebhookSignatureVerificationError, verify_signature

from .conf import DEFAULT_WEBHOOK, get_webhook_secret
from .signals import signal_for, webhook_received

SIGNATURE_HEADER = "x-pdfgate-signature"


@method_decorator(csrf_exempt, name="dispatch")
class PDFGateWebhookView(View):
    """Verifies a webhook delivery and sends Django signals for it.

    Requests with a missing, wrong or expired signature get a 403 and no
    signal is sent. A verified delivery sends ``webhook_received`` and, when
    the event type is known, the signal of that event type.

    Set ``webhook`` to verify with another secret from
    ``PDFGATE_WEBHOOK_SECRETS``, for example
    ``PDFGateWebhookView.as_view(webhook="billing")``.
    """

    http_method_names = ["post"]
    webhook = DEFAULT_WEBHOOK

    def post(self, request: HttpRequest) -> HttpResponse:
        secret = get_webhook_secret(self.webhook)

        try:
            event = verify_signature(
                secret=secret,
                signature_header=request.headers.get(SIGNATURE_HEADER, ""),
                payload=request.body,
            )
        except WebhookSignatureVerificationError:
            return HttpResponseForbidden("Invalid webhook signature.")
        except ValueError:
            return HttpResponseBadRequest("Webhook body is not valid JSON.")

        if not isinstance(event, dict):
            return HttpResponseBadRequest("Webhook body is not a JSON object.")

        sender = type(self)
        webhook_received.send(sender=sender, event=event, webhook=self.webhook)

        signal = signal_for(event.get("event"))
        if signal is not None:
            signal.send(sender=sender, event=event, webhook=self.webhook)

        return HttpResponse(status=204)
