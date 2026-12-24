"""Default webhook route.

Include it in your URL configuration::

    path("pdfgate/", include("django_pdfgate.urls"))

This registers ``POST /pdfgate/webhook``, verified with
``PDFGATE_WEBHOOK_SECRET``.
"""

from django.urls import re_path

from .views import PDFGateWebhookView

app_name = "pdfgate"

urlpatterns = [
    re_path(r"^webhook/?$", PDFGateWebhookView.as_view(), name="webhook"),
]
