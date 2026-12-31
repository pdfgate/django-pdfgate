# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.2.0] - 2026-12-31

### Added

- Signing templates: the client has `create_signing_template()`, `list_signing_templates()`, `get_signing_template()`, `update_signing_template()`, `delete_signing_template()` and `create_signing_template_envelope()` (Python SDK 1.6).
- An envelope created from a signing template carries `template`, with the ID of the template and its version.

### Changed

- Requires `pdfgate` 1.6.0 or later.

## [1.1.0] - 2026-12-27

### Added

- Branding: the client has `create_branding()`, `list_brandings()`, `get_branding()`, `update_branding()` and `delete_branding()`, and an envelope takes `branding_id` or `no_branding` (Python SDK 1.5).
- Email subject and message: an envelope and an envelope recipient take `request_subject` and `request_note` for the signature request email.
- Viewers: an envelope takes `viewers`, people who do not sign and receive the signed documents by email.

### Changed

- Requires `pdfgate` 1.5.0 or later.

## [1.0.0] - 2026-12-27

### Added

- `get_client()` returns the PDFGate Python SDK client built from the `PDFGATE_API_KEY` setting, so every SDK method is available.
- `download()` and `inline()` return a stored document as a Django response.
- `store()` saves a stored document to a Django storage, chosen by its alias in `STORAGES` or passed as an instance.
- `PDFGateWebhookView` verifies webhook deliveries with `PDFGATE_WEBHOOK_SECRET` and sends Django signals. `django_pdfgate.urls` registers it at `POST /pdfgate/webhook`.
- One signal per webhook event type in `django_pdfgate.signals`, plus `webhook_received` for every verified delivery.
- Named webhook secrets in `PDFGATE_WEBHOOK_SECRETS` for projects that receive more than one webhook.
