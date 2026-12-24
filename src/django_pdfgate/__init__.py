"""Django integration for the PDFGate API."""

# SPDX-FileCopyrightText: 2026-present PDFGate <support@pdfgate.com>
#
# SPDX-License-Identifier: MIT
from .__about__ import __version__
from .client import get_client
from .responses import download, inline
from .storage import store

__all__ = [
    "__version__",
    "get_client",
    "download",
    "inline",
    "store",
]
