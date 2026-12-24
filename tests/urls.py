"""URL configuration for the test suite."""

from django.urls import include, path

from django_pdfgate.views import PDFGateWebhookView

urlpatterns = [
    path("pdfgate/", include("django_pdfgate.urls")),
    path(
        "hooks/billing/",
        PDFGateWebhookView.as_view(webhook="billing"),
        name="billing-webhook",
    ),
    path(
        "hooks/unknown/",
        PDFGateWebhookView.as_view(webhook="unknown"),
        name="unknown-webhook",
    ),
]
