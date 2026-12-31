# PDFGate for Django

Django integration for the [PDFGate API](https://pdfgate.com/api), built on the official [Python SDK](https://github.com/pdfgate/pdfgate-sdk-python).

[![CI](https://github.com/pdfgate/django-pdfgate/actions/workflows/ci.yml/badge.svg)](https://github.com/pdfgate/django-pdfgate/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/django-pdfgate.svg)](https://pypi.org/project/django-pdfgate/)
[![License](https://img.shields.io/pypi/l/django-pdfgate.svg)](LICENSE)
[![Published on Django Packages](https://img.shields.io/badge/Published%20on-Django%20Packages-0c3c26)](https://djangopackages.org/packages/p/django-pdfgate/)

PDFGate lets you generate, process and sign PDFs from your Django project:

- HTML or URL to PDF
- Fillable forms and adding form fields
- Create signing envelopes from source documents
- Embedded signing inside your own application
- Flatten, compress, watermark and protect PDFs
- Extract PDF form data
- Receive signed webhook events as Django signals

📘 API Documentation: https://pdfgate.com/documentation<br>
🔑 Dashboard & API keys: https://dashboard.pdfgate.com

## Requirements

- Python 3.10 or newer
- Django 5.2, 6.0 or 6.1

## Installation

```bash
pip install django-pdfgate
```

Add your API key to the Django settings. Keys that start with `live_` call the production API and keys that start with `test_` call the sandbox API.

```python
# settings.py
import os

PDFGATE_API_KEY = os.environ["PDFGATE_API_KEY"]
PDFGATE_WEBHOOK_SECRET = os.environ.get("PDFGATE_WEBHOOK_SECRET")
```

Nothing has to be added to `INSTALLED_APPS`.

## Usage

`get_client()` returns the SDK client for your API key, so every method of the SDK is available. See the [API documentation](https://pdfgate.com/documentation) for the full list of endpoints and request options.

### Generate a PDF

```python
from django.template.loader import render_to_string
from django_pdfgate import get_client
from pdfgate import GeneratePDFParams, PageSizeType

document = get_client().generate_pdf(
    GeneratePDFParams(
        html=render_to_string("invoices/detail.html", {"invoice": invoice}),
        page_size_type=PageSizeType.A4,
        pre_signed_url_expires_in=1200,
    )
)

document["id"]
document["file_url"]
```

Pass `url` instead of `html` to convert a public page. The [HTML to PDF API](https://pdfgate.com/api/html-to-pdf) page describes the rendering options.

### Send a PDF to the browser

```python
from django_pdfgate import download, inline


def invoice_pdf(request, document_id):
    # Download
    return download(document_id, "invoice.pdf")


def invoice_preview(request, document_id):
    # Show inline in the browser's PDF viewer
    return inline(document_id, "invoice.pdf")
```

Both functions read the file from PDFGate, so "Save files" must be turned on in the dashboard settings.

### Store a PDF in a Django storage

```python
from django_pdfgate import store

name = store(document["id"], f"invoices/{invoice.pk}.pdf", storage="archive")
```

The third argument is an alias from the `STORAGES` setting or a storage instance. Leave it out to use the default storage. The function returns the name the file was saved under.

### Create and send a signing envelope

```python
from django_pdfgate import get_client
from pdfgate import (
    CreateEnvelopeParams,
    EnvelopeDocument,
    EnvelopeRecipient,
    SendEnvelopeParams,
)

client = get_client()

envelope = client.create_envelope(
    CreateEnvelopeParams(
        requester_name="Acme Inc.",
        documents=[
            EnvelopeDocument(
                source_document_id=document["id"],
                name="Service Agreement",
                recipients=[
                    EnvelopeRecipient(email="anna@example.com", name="Anna Smith"),
                ],
            ),
        ],
        metadata={"order_id": order.pk},
    )
)

client.send_envelope(SendEnvelopeParams(envelope_id=envelope["id"]))
```

### Set the email subject and message, and add viewers

The signature request email can carry your own subject and message. Set `request_subject` and `request_note` on the envelope for every recipient, or on a recipient for that recipient only. A value on a recipient overrides the envelope's value and the default subject or text.

```python
from pdfgate import (
    CreateEnvelopeParams,
    EnvelopeDocument,
    EnvelopeRecipient,
    EnvelopeViewer,
)

envelope = get_client().create_envelope(
    CreateEnvelopeParams(
        requester_name="Acme Inc.",
        request_subject="Please sign {{documentName}}",
        request_note="Hi {{recipientName}},\n{{requesterName}} asks you to sign before Friday.",
        viewers=[EnvelopeViewer(email="legal@example.com", name="Legal Team")],
        documents=[
            EnvelopeDocument(
                source_document_id=document["id"],
                name="Service Agreement",
                recipients=[
                    EnvelopeRecipient(email="anna@example.com", name="Anna Smith"),
                ],
            ),
        ],
    )
)
```

The placeholders `{{documentName}}`, `{{recipientName}}` and `{{requesterName}}` are replaced with the real values when the email is sent. `viewers` are up to 10 people who do not sign. Each viewer gets an email when a document of the envelope is completed, with a link to the signed documents and their audit logs.

### Branding

A branding is a logo and an optional colour. An envelope with a branding shows them in its signing emails, on its signing page and in its audit log, in place of the PDFGate logo and colours.

```python
from pdfgate import CreateBrandingParams, FileParam

with open("logo.png", "rb") as logo_file:
    branding = get_client().create_branding(
        CreateBrandingParams(
            name="Acme Inc.",
            logo=FileParam(name="logo.png", data=logo_file.read()),
            primary_color="#0055d4",
        )
    )
```

Pass `branding_id=branding["id"]` to `CreateEnvelopeParams` to use it on an envelope. An envelope created without a `branding_id` uses the default branding of the account, and `no_branding=True` creates an envelope with no branding. The client also has `list_brandings()`, `get_branding()`, `update_branding()` and `delete_branding()`.

### Signing templates

A signing template holds one or more documents with their fillable fields and roles, and is sent for signing more than once. You create the template once from stored documents and create an envelope from it for each set of recipients.

```python
from pdfgate import (
    CreateSigningTemplateEnvelopeParams,
    CreateSigningTemplateParams,
    SendEnvelopeParams,
    SigningTemplateDocument,
    SigningTemplateEnvelopeDocument,
    SigningTemplateEnvelopeRecipient,
)

client = get_client()

template = client.create_signing_template(
    CreateSigningTemplateParams(
        name="Employment contract",
        documents=[
            SigningTemplateDocument(source_document_id=document["id"], name="Contract"),
        ],
    )
)

template_document = template["documents"][0]

envelope = client.create_signing_template_envelope(
    CreateSigningTemplateEnvelopeParams(
        signing_template_id=template["id"],
        requester_name="Acme Inc.",
        documents=[
            SigningTemplateEnvelopeDocument(
                document_id=template_document["document_id"],
                recipients=[
                    SigningTemplateEnvelopeRecipient(
                        role="employee", email="anna@example.com", name="Anna Smith"
                    ),
                    SigningTemplateEnvelopeRecipient(
                        role="manager", email="john@example.com", name="John Doe"
                    ),
                ],
            ),
        ],
    )
)

client.send_envelope(SendEnvelopeParams(envelope_id=envelope["id"]))
```

The source document must be a stored document with fillable fields, and the roles of a template document come from the `role` of its fields. `create_signing_template_envelope` takes the parameters of `create_envelope`, with each document named by the `document_id` it has in the template. The request must include every document of the template, and every role needs exactly one recipient. The envelope is created and not sent, and its `template` holds the ID of the template and the version it had when the envelope was created.

The client also has `list_signing_templates()`, `get_signing_template()`, `update_signing_template()` and `delete_signing_template()`.

### Async views

Every SDK method has an `_async` variant for async views.

```python
document = await get_client().generate_pdf_async(GeneratePDFParams(html=html))
```

## Webhooks

The package has a view that receives webhook deliveries. Every request is checked against your webhook secret using the `x-pdfgate-signature` header. Requests with a missing, wrong or expired signature are rejected with a 403 before any signal is sent.

1. Set `PDFGATE_WEBHOOK_SECRET` in your settings.
2. Include the route in your URL configuration. It registers `POST /pdfgate/webhook`.

   ```python
   # urls.py
   from django.urls import include, path

   urlpatterns = [
       path("pdfgate/", include("django_pdfgate.urls")),
   ]
   ```

3. In the [dashboard](https://dashboard.pdfgate.com), create a webhook pointing at `https://your-app.example/pdfgate/webhook`.
4. Connect receivers to the signals below.

### Signals

A verified delivery sends `webhook_received` and, when the event type is known, one signal for that event type:

| Webhook event | Django signal |
| --- | --- |
| `envelope.sent` | `envelope_sent` |
| `envelope.completed` | `envelope_completed` |
| `envelope.expired` | `envelope_expired` |
| `envelope.voided` | `envelope_voided` |
| `envelope.deleted` | `envelope_deleted` |
| `envelope.recipient.signed` | `envelope_recipient_signed` |
| `envelope.recipient.activated` | `envelope_recipient_activated` |
| `envelope.recipient.changed` | `envelope_recipient_changed` |
| `envelope.document.completed` | `envelope_document_completed` |
| `recipient.signature.enrolled` | `recipient_signature_enrolled` |
| `recipient.signature.revoked` | `recipient_signature_revoked` |

All signals live in `django_pdfgate.signals` and are sent with two keyword arguments. `webhook` is the name of the endpoint that received the delivery, `default` unless you registered more (see below). `event` is a dictionary with these keys:

| Key | Description |
| --- | --- |
| `event_id` | Unique ID of the delivery. Use it to skip duplicates. |
| `event` | Event type, for example `envelope.completed`. |
| `timestamp` | When the event occurred, ISO 8601. |
| `resource` | The `kind` and `id` of the resource the event refers to. |
| `data` | Event data. Its shape depends on the event type, see the [webhook docs](https://pdfgate.com/documentation/webhooks). |

All keys of the event are in snake_case, the same as in the Python SDK.

```python
# agreements/receivers.py
from django.dispatch import receiver
from django_pdfgate import store
from django_pdfgate.signals import envelope_completed


@receiver(envelope_completed)
def archive_signed_agreement(sender, event, webhook, **kwargs):
    envelope = event["data"]["envelope"]

    for document in envelope["documents"]:
        signed_id = document["signed_document_id"]
        store(signed_id, f"agreements/{signed_id}.pdf")
```

Import the module with your receivers when the project starts, for example in the `ready()` method of your app config.

When a receiver raises an error the view answers with a 500 and PDFGate sends the delivery again later. Deliveries can also arrive out of order. Fetch the current state with `get_client().get_envelope()` before acting on it when ordering matters.

### Your own routes and several webhooks

Each webhook you create in the dashboard has its own signing secret. To use a different path, or to receive more than one webhook, name the secrets in `PDFGATE_WEBHOOK_SECRETS` and declare the routes yourself.

```python
# settings.py
PDFGATE_WEBHOOK_SECRETS = {
    "default": os.environ["PDFGATE_WEBHOOK_SECRET"],
    "billing": os.environ["PDFGATE_BILLING_WEBHOOK_SECRET"],
}
```

```python
# urls.py
from django.urls import path
from django_pdfgate.views import PDFGateWebhookView

urlpatterns = [
    # verified with the "default" secret
    path("hooks/pdfgate/", PDFGateWebhookView.as_view()),
    # verified with the "billing" secret
    path("hooks/pdfgate-billing/", PDFGateWebhookView.as_view(webhook="billing")),
]
```

The view is exempt from Django's CSRF check. Signals sent from the second route have `webhook == "billing"`.

## Testing your application

Patch the SDK method your code calls so your tests never reach the API:

```python
from unittest import mock

with mock.patch("pdfgate.PDFGate.generate_pdf", return_value={"id": "doc_1"}):
    response = self.client.post("/invoices/1/pdf/")
```

To test a receiver, send its signal with an event dictionary:

```python
from django_pdfgate.signals import envelope_completed

envelope_completed.send(sender=None, event=event, webhook="default")
```

## Contributing

```bash
pip install -e . pytest pytest-django ruff
pytest
ruff check .
```

## License

MIT. See [LICENSE](LICENSE).
