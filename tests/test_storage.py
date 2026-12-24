from unittest import mock

import pytest
from django.core.files.storage import InMemoryStorage, default_storage, storages
from django.core.files.storage.handler import InvalidStorageError
from pdfgate import GetFileParams, PDFGate

from django_pdfgate import store

PDF_BYTES = b"%PDF-1.7 test file"


@pytest.fixture
def get_file():
    with mock.patch.object(PDFGate, "get_file", return_value=PDF_BYTES) as patched:
        yield patched


def read(storage, name: str) -> bytes:
    with storage.open(name) as stored:
        return stored.read()


def test_store_saves_to_the_default_storage(get_file):
    name = store("doc_123", "invoices/123.pdf")

    get_file.assert_called_once_with(GetFileParams(document_id="doc_123"))
    assert name == "invoices/123.pdf"
    assert read(default_storage, name) == PDF_BYTES


def test_store_saves_to_a_storage_alias(get_file):
    name = store("doc_123", "agreements/1.pdf", storage="archive")

    assert read(storages["archive"], name) == PDF_BYTES
    assert not default_storage.exists(name)


def test_store_saves_to_a_storage_instance(get_file):
    storage = InMemoryStorage()

    name = store("doc_123", "agreements/2.pdf", storage=storage)

    assert read(storage, name) == PDF_BYTES


def test_store_returns_the_name_django_picked(get_file):
    storage = InMemoryStorage()

    first = store("doc_123", "same.pdf", storage=storage)
    second = store("doc_123", "same.pdf", storage=storage)

    assert first == "same.pdf"
    assert second != first
    assert read(storage, second) == PDF_BYTES


def test_unknown_storage_alias_is_reported(get_file):
    with pytest.raises(InvalidStorageError):
        store("doc_123", "x.pdf", storage="missing")
