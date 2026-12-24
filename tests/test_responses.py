from unittest import mock

import pytest
from pdfgate import GetFileParams, PDFGate

from django_pdfgate import download, inline

PDF_BYTES = b"%PDF-1.7 test file"


@pytest.fixture
def get_file():
    with mock.patch.object(PDFGate, "get_file", return_value=PDF_BYTES) as patched:
        yield patched


def body(response) -> bytes:
    return b"".join(response.streaming_content)


def test_download_returns_the_file_as_an_attachment(get_file):
    response = download("doc_123", "invoice.pdf")

    get_file.assert_called_once_with(GetFileParams(document_id="doc_123"))
    assert response.status_code == 200
    assert response["Content-Type"] == "application/pdf"
    assert response["Content-Disposition"] == 'attachment; filename="invoice.pdf"'
    assert response["Content-Length"] == str(len(PDF_BYTES))
    assert body(response) == PDF_BYTES


def test_inline_returns_the_file_for_the_pdf_viewer(get_file):
    response = inline("doc_123", "invoice.pdf")

    get_file.assert_called_once_with(GetFileParams(document_id="doc_123"))
    assert response["Content-Type"] == "application/pdf"
    assert response["Content-Disposition"] == 'inline; filename="invoice.pdf"'
    assert body(response) == PDF_BYTES


def test_default_filename(get_file):
    assert (
        download("doc_123")["Content-Disposition"]
        == 'attachment; filename="document.pdf"'
    )
    assert inline("doc_123")["Content-Disposition"] == 'inline; filename="document.pdf"'


def test_filename_with_other_alphabets_is_encoded(get_file):
    response = download("doc_123", "τιμολόγιο.pdf")

    assert response["Content-Disposition"] == (
        "attachment; filename*=utf-8''"
        "%CF%84%CE%B9%CE%BC%CE%BF%CE%BB%CF%8C%CE%B3%CE%B9%CE%BF.pdf"
    )
