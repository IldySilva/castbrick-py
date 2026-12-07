from __future__ import annotations

import os
from typing import Any, Optional, Union

from ._client import _Client
from ._models import (
    CreatedClientKey,
    PartnerClientDetail,
    PartnerClientImportResult,
    PartnerClientsReport,
    PartnerClientStatement,
)

CsvInput = Union[str, bytes, "os.PathLike[str]", Any]


def _save_body(
    name: str,
    contact_name: Optional[str],
    contact_email: Optional[str],
    contact_phone: Optional[str],
    notes: Optional[str],
    monthly_sms_limit: Optional[int],
    resale_price_per_sms: Optional[float],
    uses_allocation: Optional[bool],
    notify_contact: Optional[bool],
    clear_resale_price: bool,
) -> dict:
    body: dict = {
        "name": name,
        "contactName": contact_name,
        "contactEmail": contact_email,
        "contactPhone": contact_phone,
        "notes": notes,
        "monthlySmsLimit": monthly_sms_limit,
    }
    if resale_price_per_sms is not None:
        body["resalePricePerSms"] = resale_price_per_sms
    if uses_allocation is not None:
        body["usesAllocation"] = uses_allocation
    if notify_contact is not None:
        body["notifyContact"] = notify_contact
    if clear_resale_price:
        body["clearResalePrice"] = True
    return body


def _read_csv(file: CsvInput) -> bytes:
    if isinstance(file, bytes):
        return file
    if isinstance(file, str):
        return file.encode("utf-8")
    if isinstance(file, os.PathLike):
        with open(file, "rb") as fh:
            return fh.read()
    if hasattr(file, "read"):
        data = file.read()
        return data.encode("utf-8") if isinstance(data, str) else data
    raise TypeError("file must be CSV text (str), bytes, a path (os.PathLike) or a file-like object")


class PartnerResource:
    """Partner accounts (resellers): manage your clients, their limits, allocations,
    keys, senders, read-only portal and monthly statements.

    Works with a dashboard session or a **Full**, non-sandbox API key that is not
    linked to a client (otherwise the API returns 403 ``Partner.ApiKeyNotAllowed``).
    """

    def __init__(self, client: _Client) -> None:
        self._c = client

    # ── Clients ──────────────────────────────────────────────────────────────

    def list_clients(
        self,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None,
        search: Optional[str] = None,
    ) -> PartnerClientsReport:
        """Clients with usage for the period (defaults to the current month), limits and balances."""
        params = {"from": from_date, "to": to_date, "search": search}
        return PartnerClientsReport._from_dict(self._c.get("/partner/clients", params))

    def export_clients(
        self,
        from_date: Optional[str] = None,
        to_date: Optional[str] = None,
        search: Optional[str] = None,
    ) -> bytes:
        """The clients report as an Excel (.xlsx) file."""
        params = {"from": from_date, "to": to_date, "search": search}
        return self._c.get_bytes("/partner/clients/export", params)

    def get_client(self, client_id: str, months: Optional[int] = None) -> PartnerClientDetail:
        """Client detail: limit, balance, keys, senders and the last ``months`` of billing (API default 6)."""
        params = {"months": months} if months is not None else None
        return PartnerClientDetail._from_dict(self._c.get(f"/partner/clients/{client_id}", params))

    def create_client(
        self,
        *,
        name: str,
        contact_name: Optional[str] = None,
        contact_email: Optional[str] = None,
        contact_phone: Optional[str] = None,
        notes: Optional[str] = None,
        monthly_sms_limit: Optional[int] = None,
        resale_price_per_sms: Optional[float] = None,
        uses_allocation: Optional[bool] = None,
        notify_contact: Optional[bool] = None,
    ) -> str:
        """Create a client. Returns the new client ID."""
        body = _save_body(name, contact_name, contact_email, contact_phone, notes, monthly_sms_limit,
                          resale_price_per_sms, uses_allocation, notify_contact, False)
        res = self._c.post("/partner/clients", body)
        return str(res["id"]) if isinstance(res, dict) else str(res)

    def update_client(
        self,
        client_id: str,
        *,
        name: str,
        contact_name: Optional[str] = None,
        contact_email: Optional[str] = None,
        contact_phone: Optional[str] = None,
        notes: Optional[str] = None,
        monthly_sms_limit: Optional[int] = None,
        resale_price_per_sms: Optional[float] = None,
        uses_allocation: Optional[bool] = None,
        notify_contact: Optional[bool] = None,
        clear_resale_price: bool = False,
    ) -> None:
        """Update a client.

        ``resale_price_per_sms``, ``uses_allocation`` and ``notify_contact`` keep their
        current value when ``None``. Use ``clear_resale_price=True`` to remove the resale price.
        """
        body = _save_body(name, contact_name, contact_email, contact_phone, notes, monthly_sms_limit,
                          resale_price_per_sms, uses_allocation, notify_contact, clear_resale_price)
        self._c.put(f"/partner/clients/{client_id}", body)

    def delete_client(self, client_id: str) -> None:
        """Delete a client. Its keys and senders are kept, just unlinked."""
        self._c.delete(f"/partner/clients/{client_id}")

    def suspend_client(self, client_id: str, reason: Optional[str] = None) -> None:
        """Pause every send of the client without revoking its keys."""
        self._c.post(f"/partner/clients/{client_id}/suspend", {"reason": reason})

    def resume_client(self, client_id: str) -> None:
        """Resume the client's sends."""
        self._c.post(f"/partner/clients/{client_id}/resume")

    def allocate(self, client_id: str, amount: int, note: Optional[str] = None) -> int:
        """Give (positive) or remove (negative) SMS from the client's allocated balance.
        Returns the new balance."""
        body: dict = {"amount": amount}
        if note is not None:
            body["note"] = note
        res = self._c.post(f"/partner/clients/{client_id}/allocations", body)
        return int(res["balance"]) if isinstance(res, dict) else int(res)

    # ── Client keys ──────────────────────────────────────────────────────────

    def create_client_key(self, client_id: str, name: Optional[str] = None) -> CreatedClientKey:
        """Create an SMS-only API key linked to the client. The full key is only returned here."""
        body = {"name": name} if name is not None else {}
        return CreatedClientKey._from_dict(self._c.post(f"/partner/clients/{client_id}/keys", body))

    def revoke_client_key(self, client_id: str, key_id: str) -> None:
        """Revoke one of the client's keys."""
        self._c.delete(f"/partner/clients/{client_id}/keys/{key_id}")

    def assign_key(self, key_id: str, client_id: Optional[str]) -> None:
        """Link an existing API key to a client (or unlink it with ``client_id=None``)."""
        self._c.put(f"/partner/keys/{key_id}/client", {"clientId": client_id})

    def assign_sender(self, sender_id: str, client_id: Optional[str]) -> None:
        """Link a sender to a client (or unlink it with ``client_id=None``).
        ``sender_id`` is the sender's UUID, not its name."""
        self._c.put(f"/partner/senders/{sender_id}/client", {"clientId": client_id})

    # ── Portal ───────────────────────────────────────────────────────────────

    def enable_portal(self, client_id: str) -> str:
        """Create (or renew) the client's read-only portal link. Returns the token;
        any previous link stops working. Public URL: ``/public/partner-portal/{token}``."""
        res = self._c.post(f"/partner/clients/{client_id}/portal")
        return str(res["token"]) if isinstance(res, dict) else str(res)

    def disable_portal(self, client_id: str) -> None:
        """Disable the client's portal link."""
        self._c.delete(f"/partner/clients/{client_id}/portal")

    # ── Statement ────────────────────────────────────────────────────────────

    def get_statement(self, client_id: str, period: Optional[str] = None) -> PartnerClientStatement:
        """Monthly statement of a client. ``period`` is ``"yyyy-MM"`` (defaults to the current month)."""
        params = {"period": period, "format": "json"}
        return PartnerClientStatement._from_dict(self._c.get(f"/partner/clients/{client_id}/statement", params))

    def get_statement_file(self, client_id: str, period: Optional[str] = None, format: str = "xlsx") -> bytes:
        """Monthly statement as a file: ``format="xlsx"`` (Excel) or ``"html"`` (print/save as PDF)."""
        params = {"period": period, "format": format}
        return self._c.get_bytes(f"/partner/clients/{client_id}/statement", params)

    # ── Import ───────────────────────────────────────────────────────────────

    def import_clients(self, file: CsvInput, filename: str = "clients.csv") -> PartnerClientImportResult:
        """Import clients from a CSV (max 2 MB).

        ``file`` may be CSV text (``str``), ``bytes``, a path (``pathlib.Path``) or a
        file-like object. Header requires ``name`` (or ``nome``); optional columns:
        ``contactName``, ``email``, ``phone``/``telefone``, ``limit``/``limite``,
        ``notes``/``notas``. Separator ``,`` or ``;``.
        """
        content = _read_csv(file)
        res = self._c.post_multipart("/partner/clients/import", "file", filename, content, "text/csv")
        return PartnerClientImportResult._from_dict(res or {})
