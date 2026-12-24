"""Saves a stored PDFGate document to a Django storage."""

from django.core.files.base import ContentFile
from django.core.files.storage import Storage, default_storage, storages
from pdfgate import GetFileParams

from .client import get_client


def store(
    document_id: str,
    path: str,
    storage: str | Storage | None = None,
) -> str:
    """Download a stored document and save it to a Django storage.

    Args:
        document_id: Document ID returned by the API.
        path: Path inside the storage, for example ``invoices/123.pdf``.
        storage: An alias from the ``STORAGES`` setting or a storage
            instance. Leave it out to use the default storage.

    Returns:
        The name the file was saved under. Django picks another name when a
        file with the same path exists and the storage does not overwrite.
    """
    content = get_client().get_file(GetFileParams(document_id=document_id))

    return _resolve_storage(storage).save(path, ContentFile(content))


def _resolve_storage(storage: str | Storage | None) -> Storage:
    if storage is None:
        return default_storage
    if isinstance(storage, str):
        return storages[storage]

    return storage
