# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-27

### Added

- `get_client()` returns the PDFGate Python SDK client built from the `PDFGATE_API_KEY` setting, so every SDK method is available.
- `download()` and `inline()` return a stored document as a Django response.
- `store()` saves a stored document to a Django storage, chosen by its alias in `STORAGES` or passed as an instance.
- `PDFGateWebhookView` verifies webhook deliveries with `PDFGATE_WEBHOOK_SECRET` and sends Django signals. `django_pdfgate.urls` registers it at `POST /pdfgate/webhook`.
- One signal per webhook event type in `django_pdfgate.signals`, plus `webhook_received` for every verified delivery.
- Named webhook secrets in `PDFGATE_WEBHOOK_SECRETS` for projects that receive more than one webhook.
