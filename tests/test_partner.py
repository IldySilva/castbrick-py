"""
Tests for the partner resource, SMS partner filter and webhook event parsing.

Uses an in-process stdlib HTTP server that records each request and returns
canned responses shaped like the CastBrick API (camelCase JSON).
"""

import json
import threading
import unittest
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer

from castbrick import (
    CastBrick,
    CastBrickApiError,
    CreatedClientKey,
    PartnerClientDetail,
    PartnerClientImportResult,
    PartnerClientLimitReachedEvent,
    PartnerClientsReport,
    PartnerClientStatement,
    SmsMessage,
    WebhookEvent,
    WebhookEventType,
)

CLIENT_ID = "11111111-1111-1111-1111-111111111111"
KEY_ID = "22222222-2222-2222-2222-222222222222"
SENDER_ID = "33333333-3333-3333-3333-333333333333"

CLIENT_DTO = {
    "id": CLIENT_ID, "name": "Loja Kianda", "contactName": "Ana", "contactEmail": "ana@kianda.ao",
    "contactPhone": "+244923000000", "createdAt": "2026-11-01T10:00:00Z", "monthlySmsLimit": 1000,
    "usedThisMonth": 250, "sent": 260, "delivered": 250, "failed": 10, "cost": 260.0, "keys": 1,
    "senders": 1, "lastSentAt": "2026-12-01T09:00:00Z", "verificationsSent": 5, "suspendedAt": None,
    "usesAllocation": True, "allocationBalance": 750, "resalePricePerSms": 12.5,
}

DETAIL = {
    "id": CLIENT_ID, "name": "Loja Kianda", "contactName": "Ana", "contactEmail": None, "contactPhone": None,
    "notes": "VIP", "createdAt": "2026-11-01T10:00:00Z", "monthlySmsLimit": 1000, "usedThisMonth": 250,
    "lastSentAt": None, "unitPriceKz": 9.5,
    "keys": [{"id": KEY_ID, "name": "Kianda", "key": "cb_live_****abcd", "permission": "SmsOnly",
              "isActive": True, "createdAt": "2026-11-01T10:00:00Z", "lastUsedAt": None}],
    "senders": [{"id": SENDER_ID, "senderId": "KIANDA", "status": "Approved", "isDefault": True}],
    "months": [{"period": "2026-12", "sent": 260, "delivered": 250, "failed": 10, "cost": 260.0,
                "amountKz": 2470.0, "verificationsSent": 5, "resaleAmountKz": 3250.0, "marginKz": 780.0}],
    "suspendedAt": None, "suspendedReason": None, "resalePricePerSms": 12.5, "usesAllocation": True,
    "allocatedTotal": 1000, "allocationBalance": 750,
    "allocations": [{"id": "a1", "amount": 1000, "note": "Pack", "createdAt": "2026-11-01T10:00:00Z"}],
    "notifyContact": True, "portalToken": "tok123",
}

STATEMENT = {
    "partnerName": "Revenda X", "partnerLogoUrl": None, "clientId": CLIENT_ID, "clientName": "Loja Kianda",
    "contactName": "Ana", "contactEmail": None, "period": "2026-11", "sent": 100, "delivered": 95, "failed": 5,
    "verificationsSent": 3, "billable": 98, "resalePricePerSms": 12.5, "resaleAmountKz": 1225.0,
    "days": [{"date": "2026-11-02", "sms": 50, "verificationsSent": 1}],
    "senders": [{"senderId": "KIANDA", "sms": 100}],
}


class _Handler(BaseHTTPRequestHandler):
    log = []

    def log_message(self, *args):
        pass

    def _send(self, status, body=None, content_type="application/json"):
        raw = b"" if body is None else (body if isinstance(body, bytes) else json.dumps(body).encode())
        self.send_response(status)
        if raw:
            self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _handle(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path[3:] if parsed.path.startswith("/v1/") else parsed.path
        query = dict(urllib.parse.parse_qsl(parsed.query))
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b""
        ctype = self.headers.get("Content-Type") or ""
        body = json.loads(raw) if raw and ctype.startswith("application/json") else raw
        _Handler.log.append({"method": self.command, "path": path, "query": query, "body": body, "ctype": ctype})

        if self.headers.get("Authorization") == "Bearer forbidden_key":
            return self._send(403, {"title": "Partner.ApiKeyNotAllowed"})

        m, base = self.command, f"/partner/clients/{CLIENT_ID}"
        routes = {
            ("GET", "/partner/clients"): (200, {"from": "2026-12-01T00:00:00Z", "to": "2027-01-01T00:00:00Z",
                "totals": {"clients": 1, "sent": 260, "delivered": 250, "failed": 10, "cost": 260.0, "atLimit": 0},
                "items": [CLIENT_DTO]}),
            ("GET", "/partner/clients/export"): (200, b"PK\x03\x04xlsx"),
            ("POST", "/partner/clients/import"): (200, {"created": 2, "skipped": 1,
                "errors": [{"line": 4, "message": "Name is required."}]}),
            ("GET", base): (200, DETAIL),
            ("POST", "/partner/clients"): (200, {"id": CLIENT_ID}),
            ("PUT", base): (204, None),
            ("DELETE", base): (204, None),
            ("POST", base + "/suspend"): (204, None),
            ("POST", base + "/resume"): (204, None),
            ("POST", base + "/allocations"): (200, {"balance": 1250}),
            ("POST", base + "/keys"): (200, {"id": KEY_ID, "name": "Kianda", "key": "cb_live_full_secret"}),
            ("DELETE", f"{base}/keys/{KEY_ID}"): (204, None),
            ("POST", base + "/portal"): (200, {"token": "newtoken"}),
            ("DELETE", base + "/portal"): (204, None),
            ("PUT", f"/partner/keys/{KEY_ID}/client"): (204, None),
            ("PUT", f"/partner/senders/{SENDER_ID}/client"): (204, None),
            ("GET", "/sms"): (200, {"items": [{"id": "m1", "recipientPhone": "+244923000000", "message": "Olá",
                "status": "Delivered", "retryCount": 0, "partnerClientId": CLIENT_ID}],
                "totalCount": 1, "pageNumber": 1, "totalPages": 1, "hasNextPage": False, "hasPreviousPage": False}),
        }
        if (m, path) == ("GET", base + "/statement"):
            fmt = query.get("format", "json")
            if fmt == "xlsx":
                return self._send(200, b"PK\x03\x04statement", "application/octet-stream")
            if fmt == "html":
                return self._send(200, b"<!DOCTYPE html><html></html>", "text/html; charset=utf-8")
            return self._send(200, STATEMENT)
        if (m, path) in routes:
            status, payload = routes[(m, path)]
            ct = "application/octet-stream" if isinstance(payload, bytes) else "application/json"
            return self._send(status, payload, ct)
        return self._send(404, {"title": "NotFound"})

    do_GET = do_POST = do_PUT = do_DELETE = _handle


class TestPartnerResource(unittest.TestCase):
    server = None

    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), _Handler)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_address[1]}/v1"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        _Handler.log.clear()
        self.cb = CastBrick(api_key="test_api_key", base_url=self.base_url)

    def last(self):
        return _Handler.log[-1]

    def test_resource_initialized(self):
        self.assertIsNotNone(self.cb.partner)

    def test_list_clients(self):
        rep = self.cb.partner.list_clients(from_date="2026-12-01T00:00:00Z", search="kianda")
        self.assertIsInstance(rep, PartnerClientsReport)
        self.assertEqual(rep.totals.clients, 1)
        c = rep.items[0]
        self.assertEqual(c.id, CLIENT_ID)
        self.assertEqual(c.allocation_balance, 750)
        self.assertEqual(c.resale_price_per_sms, 12.5)
        self.assertEqual(self.last()["query"], {"from": "2026-12-01T00:00:00Z", "search": "kianda"})

    def test_export_clients(self):
        data = self.cb.partner.export_clients()
        self.assertTrue(data.startswith(b"PK"))

    def test_get_client(self):
        d = self.cb.partner.get_client(CLIENT_ID, months=3)
        self.assertIsInstance(d, PartnerClientDetail)
        self.assertEqual(self.last()["query"], {"months": "3"})
        self.assertEqual(d.keys[0].permission, "SmsOnly")
        self.assertEqual(d.senders[0].sender_id, "KIANDA")
        self.assertEqual(d.months[0].margin_kz, 780.0)
        self.assertEqual(d.allocations[0].amount, 1000)
        self.assertEqual(d.portal_token, "tok123")
        self.assertTrue(d.notify_contact)

    def test_create_client(self):
        cid = self.cb.partner.create_client(name="Loja Kianda", monthly_sms_limit=1000, uses_allocation=True)
        self.assertEqual(cid, CLIENT_ID)
        body = self.last()["body"]
        self.assertEqual(body["name"], "Loja Kianda")
        self.assertEqual(body["monthlySmsLimit"], 1000)
        self.assertTrue(body["usesAllocation"])
        self.assertNotIn("resalePricePerSms", body)
        self.assertNotIn("clearResalePrice", body)

    def test_update_client(self):
        self.cb.partner.update_client(CLIENT_ID, name="Kianda 2", clear_resale_price=True, notify_contact=False)
        req = self.last()
        self.assertEqual(req["method"], "PUT")
        self.assertTrue(req["body"]["clearResalePrice"])
        self.assertFalse(req["body"]["notifyContact"])
        self.assertNotIn("usesAllocation", req["body"])

    def test_delete_suspend_resume(self):
        self.cb.partner.suspend_client(CLIENT_ID, reason="Pagamento em atraso")
        self.assertEqual(self.last()["body"], {"reason": "Pagamento em atraso"})
        self.cb.partner.resume_client(CLIENT_ID)
        self.assertEqual(self.last()["path"], f"/partner/clients/{CLIENT_ID}/resume")
        self.cb.partner.delete_client(CLIENT_ID)
        self.assertEqual(self.last()["method"], "DELETE")

    def test_allocate(self):
        balance = self.cb.partner.allocate(CLIENT_ID, 500, note="Pack Dezembro")
        self.assertEqual(balance, 1250)
        self.assertEqual(self.last()["body"], {"amount": 500, "note": "Pack Dezembro"})

    def test_client_keys(self):
        k = self.cb.partner.create_client_key(CLIENT_ID, name="Kianda")
        self.assertIsInstance(k, CreatedClientKey)
        self.assertEqual(k.key, "cb_live_full_secret")
        self.cb.partner.revoke_client_key(CLIENT_ID, KEY_ID)
        self.assertEqual(self.last()["path"], f"/partner/clients/{CLIENT_ID}/keys/{KEY_ID}")

    def test_assign_key_and_sender(self):
        self.cb.partner.assign_key(KEY_ID, CLIENT_ID)
        self.assertEqual(self.last()["body"], {"clientId": CLIENT_ID})
        self.cb.partner.assign_sender(SENDER_ID, None)
        self.assertEqual(self.last()["body"], {"clientId": None})

    def test_portal(self):
        self.assertEqual(self.cb.partner.enable_portal(CLIENT_ID), "newtoken")
        self.cb.partner.disable_portal(CLIENT_ID)
        self.assertEqual(self.last()["method"], "DELETE")

    def test_statement(self):
        s = self.cb.partner.get_statement(CLIENT_ID, period="2026-11")
        self.assertIsInstance(s, PartnerClientStatement)
        self.assertEqual(s.billable, 98)
        self.assertEqual(s.days[0].sms, 50)
        self.assertEqual(s.senders[0].sender_id, "KIANDA")
        self.assertEqual(self.last()["query"], {"period": "2026-11", "format": "json"})
        self.assertTrue(self.cb.partner.get_statement_file(CLIENT_ID, format="xlsx").startswith(b"PK"))
        self.assertIn(b"<html", self.cb.partner.get_statement_file(CLIENT_ID, "2026-11", format="html"))

    def test_import_clients(self):
        csv = "name;email;limite\nLoja A;a@a.ao;500\nLoja B;;\n"
        res = self.cb.partner.import_clients(csv)
        self.assertIsInstance(res, PartnerClientImportResult)
        self.assertEqual((res.created, res.skipped), (2, 1))
        self.assertEqual(res.errors[0].line, 4)
        req = self.last()
        self.assertTrue(req["ctype"].startswith("multipart/form-data; boundary="))
        self.assertIn(b'name="file"; filename="clients.csv"', req["body"])
        self.assertIn(csv.encode(), req["body"])

    def test_forbidden_key(self):
        cb = CastBrick(api_key="forbidden_key", base_url=self.base_url)
        with self.assertRaises(CastBrickApiError) as ctx:
            cb.partner.list_clients()
        self.assertEqual(ctx.exception.status_code, 403)
        self.assertIn("Partner.ApiKeyNotAllowed", ctx.exception.body)

    def test_sms_list_partner_client(self):
        page = self.cb.sms.list(partner_client_id=CLIENT_ID)
        self.assertEqual(self.last()["query"]["partnerClientId"], CLIENT_ID)
        self.assertIsInstance(page.items[0], SmsMessage)
        self.assertEqual(page.items[0].partner_client_id, CLIENT_ID)

    def test_sms_message_without_partner_client(self):
        msg = SmsMessage._from_dict({"id": "m", "recipientPhone": "+244", "message": "x", "status": "Sent"})
        self.assertIsNone(msg.partner_client_id)


class TestWebhookEvents(unittest.TestCase):
    def test_event_type_constant(self):
        self.assertEqual(WebhookEventType.PARTNER_CLIENT_LIMIT_REACHED, "PartnerClientLimitReached")

    def test_parse_sms_event_with_partner_client(self):
        body = json.dumps({"event": "SmsDelivered", "timestamp": "2026-12-01T10:00:00Z",
                           "data": {"messageId": "m1", "to": "+244923000000", "partnerClientId": CLIENT_ID}})
        ev = CastBrick(api_key="x").webhooks.parse_event(body.encode())
        self.assertIsInstance(ev, WebhookEvent)
        self.assertEqual(ev.event, "SmsDelivered")
        self.assertEqual(ev.partner_client_id, CLIENT_ID)

    def test_parse_sms_event_without_partner_client(self):
        ev = CastBrick(api_key="x").webhooks.parse_event(
            {"event": "SmsSent", "timestamp": "t", "data": {"messageId": "m1"}})
        self.assertIsNone(ev.partner_client_id)

    def test_parse_limit_reached(self):
        envelope = {"event": "PartnerClientLimitReached", "timestamp": "t", "data": {
            "partnerClientId": CLIENT_ID, "name": "Loja Kianda", "reason": "allocation_exhausted",
            "used": None, "limit": None, "period": "2026-12"}}
        wh = CastBrick(api_key="x").webhooks
        ev = wh.parse_partner_client_limit_reached(json.dumps(envelope))
        self.assertIsInstance(ev, PartnerClientLimitReachedEvent)
        self.assertEqual(ev.reason, "allocation_exhausted")
        self.assertIsNone(ev.used)
        ev2 = wh.parse_partner_client_limit_reached(wh.parse_event(envelope))
        self.assertEqual(ev2.partner_client_id, CLIENT_ID)


if __name__ == "__main__":
    unittest.main()
