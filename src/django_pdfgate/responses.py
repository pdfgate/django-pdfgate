"""Sends a stored PDFGate document to the browser."""

from io import BytesIO

from django.http import FileResponse
from pdfgate import GetFileParams

from .client import get_client

DEFAULT_FILENAME = "document.pdf"


def download(document_id: str, filename: str = DEFAULT_FILENAME) -> FileResponse:
    """Return a stored document as a file download.

    Args:
        document_id: Document ID returned by the API.
        filename: File name the browser saves the download as.
    """
    return _file_response(document_id, filename, as_attachment=True)


def inline(document_id: str, filename: str = DEFAULT_FILENAME) -> FileResponse:
    """Return a stored document for display in the browser's PDF viewer.

    Args:
        document_id: Document ID returned by the API.
        filename: File name shown by the browser's PDF viewer.
    """
    return _file_response(document_id, filename, as_attachment=False)


def _file_response(
    document_id: str, filename: str, as_attachment: bool
) -> FileResponse:
    content = get_client().get_file(GetFileParams(document_id=document_id))

    return FileResponse(
        BytesIO(content),
        as_attachment=as_attachment,
        filename=filename,
        content_type="application/pdf",
    )
