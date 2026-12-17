from __future__ import annotations

import os
from typing import Any, List, Optional, Tuple, Union

from ._client import _Client
from ._models import Sender, SenderDocument

DocumentInput = Union[bytes, bytearray, str, "os.PathLike[str]", Any]

_EXT_TYPES = {
    ".pdf": "application/pdf",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
}


def _guess_content_type(file_name: str, content: bytes) -> str:
    ext = os.path.splitext(file_name)[1].lower()
    if ext in _EXT_TYPES:
        return _EXT_TYPES[ext]
    if content.startswith(b"%PDF"):
        return "application/pdf"
    if content.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if content.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    return "application/octet-stream"


def _read_document(file: DocumentInput, file_name: Optional[str]) -> Tuple[bytes, str]:
    if isinstance(file, (bytes, bytearray)):
        return bytes(file), file_name or "document"
    if isinstance(file, (str, os.PathLike)):
        path = os.fspath(file)
        with open(path, "rb") as fh:
            return fh.read(), file_name or os.path.basename(path)
    if hasattr(file, "read"):
        data = file.read()
        if isinstance(data, str):
            raise TypeError("file must be opened in binary mode ('rb')")
        name = file_name or os.path.basename(str(getattr(file, "name", "") or "")) or "document"
        return bytes(data), name
    raise TypeError("file must be bytes, a path (str / os.PathLike) or a binary file-like object")


class SendersResource:
    """SMS Sender IDs: request, track and manage the account's Sender IDs and
    their supporting documents.

    New and renamed senders start as ``"Pending"`` until reviewed by CastBrick;
    subscribe to the ``SenderApproved`` / ``SenderRejected`` webhooks to be notified.
    Partners (resellers) can request a sender on behalf of a client with
    ``partner_client_id``.
    """

    def __init__(self, client: _Client) -> None:
        self._c = client

    def list(self) -> List[Sender]:
        """All Sender IDs of the account."""
        res = self._c.get("/sms/senders")
        return [Sender._from_dict(x) for x in res or []]

    def get(self, id: str) -> Sender:
        """One Sender ID by its UUID (404 ``Sender.NotFound``)."""
        return Sender._from_dict(self._c.get(f"/sms/senders/{id}"))

    def create(
        self,
        *,
        sender_id: str,
        description: Optional[str] = None,
        partner_client_id: Optional[str] = None,
    ) -> str:
        """Request a new Sender ID. Returns its UUID; it starts as ``"Pending"``.

        ``sender_id``: 1-11 characters (letters, digits, space, ``.``, ``-``, ``&``,
        with at least one letter) or 3-15 digits. ``partner_client_id`` links it to
        one of your partner clients.
        """
        body: dict = {"senderId": sender_id, "description": description}
        if partner_client_id is not None:
            body["partnerClientId"] = partner_client_id
        res = self._c.post("/sms/senders", body)
        return str(res["id"]) if isinstance(res, dict) else str(res)

    def update(
        self,
        id: str,
        *,
        sender_id: str,
        description: Optional[str] = None,
        is_default: bool = False,
    ) -> None:
        """Update a Sender ID. Changing ``sender_id`` sends it back to ``"Pending"``."""
        body = {"senderId": sender_id, "description": description, "isDefault": is_default}
        self._c.put(f"/sms/senders/{id}", body)

    def delete(self, id: str) -> None:
        """Delete a Sender ID."""
        self._c.delete(f"/sms/senders/{id}")

    # ── Documents ────────────────────────────────────────────────────────────

    def upload_document(
        self,
        id: str,
        file: DocumentInput,
        file_name: Optional[str] = None,
    ) -> SenderDocument:
        """Attach a supporting document (PDF, PNG or JPEG, up to 5 MB, max 5 per sender).

        ``file`` may be ``bytes``, a path (``str`` or ``pathlib.Path``) or a binary
        file-like object. ``file_name`` defaults to the path's name; the content type
        is inferred from the extension (or the file's signature).
        """
        content, name = _read_document(file, file_name)
        content_type = _guess_content_type(name, content)
        res = self._c.post_multipart(f"/sms/senders/{id}/documents", "file", name, content, content_type)
        return SenderDocument._from_dict(res)

    def list_documents(self, id: str) -> List[SenderDocument]:
        """Documents attached to a Sender ID."""
        res = self._c.get(f"/sms/senders/{id}/documents")
        return [SenderDocument._from_dict(x) for x in res or []]

    def download_document(self, doc_id: str) -> bytes:
        """The raw bytes of a document."""
        return self._c.get_bytes(f"/sms/senders/documents/{doc_id}")

    def delete_document(self, doc_id: str) -> None:
        """Delete a document."""
        self._c.delete(f"/sms/senders/documents/{doc_id}")
