"""
Tests for the senders resource (Sender IDs + documents) and the
SenderApproved / SenderRejected webhook helpers.

Uses an in-process stdlib HTTP server that records each request and returns
canned responses shaped like the CastBrick API (camelCase JSON).
"""

import io
import json
import os
import tempfile
import threading
import unittest
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer

from castbrick import (
    CastBrick,
    CastBrickApiError,
    Sender,
    SenderDocument,
    SenderReviewedEvent,
    SenderStatus,
    WebhookEventType,
)

SENDER_UUID = "33333333-3333-3333-3333-333333333333"
CLIENT_ID = "11111111-1111-1111-1111-111111111111"
DOC_ID = "44444444-4444-4444-4444-444444444444"

SENDER = {
    "id": SENDER_UUID, "senderId": "KIANDA", "description": "Loja Kianda", "status": "Rejected",
    "isDefault": False, "createdAt": "2026-12-01T10:00:00Z", "partnerClientId": CLIENT_ID,
    "partnerClientName": "Loja Kianda", "rejectionReason": "Falta autorização da marca.",
    "reviewedAt": "2026-12-02T09:00:00Z",
}
MINIMAL_SENDER = {"id": "55555555-5555-5555-5555-555555555555", "senderId": "CASTBRICK",
                  "description": None, "status": "Approved", "isDefault": True,
                  "createdAt": "2026-11-01T10:00:00Z"}
DOC = {"id": DOC_ID, "fileName": "autorizacao.pdf", "contentType": "application/pdf",
       "size": 8, "uploadedAt": "2026-12-01T11:00:00Z"}
PDF = b"%PDF-1.4"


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
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b""
        ctype = self.headers.get("Content-Type") or ""
        body = json.loads(raw) if raw and ctype.startswith("application/json") else raw
        _Handler.log.append({"method": self.command, "path": path, "body": body, "ctype": ctype,
                             "auth": self.headers.get("Authorization")})

        m = self.command
        if (m, path) == ("POST", "/sms/senders") and isinstance(body, dict) and body.get("senderId") == "!!":
            return self._send(400, {"title": "Sender.InvalidFormat", "status": 400})
        routes = {
            ("GET", "/sms/senders"): (200, [SENDER, MINIMAL_SENDER]),
            ("GET", f"/sms/senders/{SENDER_UUID}"): (200, SENDER),
            ("POST", "/sms/senders"): (200, SENDER_UUID),
            ("PUT", f"/sms/senders/{SENDER_UUID}"): (200, True),
            ("DELETE", f"/sms/senders/{SENDER_UUID}"): (200, True),
            ("POST", f"/sms/senders/{SENDER_UUID}/documents"): (200, DOC),
            ("GET", f"/sms/senders/{SENDER_UUID}/documents"): (200, [DOC]),
            ("GET", f"/sms/senders/documents/{DOC_ID}"): (200, PDF),
            ("DELETE", f"/sms/senders/documents/{DOC_ID}"): (204, None),
        }
        if (m, path) in routes:
            status, payload = routes[(m, path)]
            ct = "application/pdf" if isinstance(payload, bytes) else "application/json"
            return self._send(status, payload, ct)
        return self._send(404, {"title": "Sender.NotFound", "status": 404})

    do_GET = do_POST = do_PUT = do_DELETE = _handle


class TestSendersResource(unittest.TestCase):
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
        self.assertIsNotNone(self.cb.senders)
        self.assertIsNotNone(self.cb.partner)

    def test_list(self):
        senders = self.cb.senders.list()
        self.assertEqual(len(senders), 2)
        s = senders[0]
        self.assertIsInstance(s, Sender)
        self.assertEqual((s.id, s.sender_id, s.status), (SENDER_UUID, "KIANDA", SenderStatus.REJECTED))
        self.assertEqual(s.partner_client_id, CLIENT_ID)
        self.assertEqual(s.partner_client_name, "Loja Kianda")
        self.assertEqual(s.rejection_reason, "Falta autorização da marca.")
        self.assertEqual(s.reviewed_at, "2026-12-02T09:00:00Z")
        m = senders[1]
        self.assertTrue(m.is_default)
        self.assertIsNone(m.description)
        self.assertIsNone(m.partner_client_id)
        self.assertIsNone(m.rejection_reason)
        self.assertIsNone(m.reviewed_at)
        self.assertEqual(self.last()["auth"], "Bearer test_api_key")
        self.assertEqual(self.last()["path"], "/sms/senders")

    def test_get(self):
        s = self.cb.senders.get(SENDER_UUID)
        self.assertEqual(s.sender_id, "KIANDA")
        self.assertEqual(self.last()["path"], f"/sms/senders/{SENDER_UUID}")

    def test_get_not_found(self):
        with self.assertRaises(CastBrickApiError) as ctx:
            self.cb.senders.get("00000000-0000-0000-0000-000000000000")
        self.assertEqual(ctx.exception.status_code, 404)
        self.assertIn("Sender.NotFound", ctx.exception.body)

    def test_create(self):
        new_id = self.cb.senders.create(sender_id="KIANDA", description="Loja", partner_client_id=CLIENT_ID)
        self.assertEqual(new_id, SENDER_UUID)
        req = self.last()
        self.assertEqual((req["method"], req["path"]), ("POST", "/sms/senders"))
        self.assertEqual(req["body"], {"senderId": "KIANDA", "description": "Loja", "partnerClientId": CLIENT_ID})

    def test_create_minimal_omits_partner_client(self):
        self.cb.senders.create(sender_id="KIANDA")
        self.assertEqual(self.last()["body"], {"senderId": "KIANDA", "description": None})

    def test_create_invalid(self):
        with self.assertRaises(CastBrickApiError) as ctx:
            self.cb.senders.create(sender_id="!!")
        self.assertEqual(ctx.exception.status_code, 400)
        self.assertIn("Sender.InvalidFormat", ctx.exception.body)

    def test_update(self):
        self.assertIsNone(self.cb.senders.update(SENDER_UUID, sender_id="KIANDA2", is_default=True))
        req = self.last()
        self.assertEqual((req["method"], req["path"]), ("PUT", f"/sms/senders/{SENDER_UUID}"))
        self.assertEqual(req["body"], {"senderId": "KIANDA2", "description": None, "isDefault": True})

    def test_delete(self):
        self.cb.senders.delete(SENDER_UUID)
        self.assertEqual((self.last()["method"], self.last()["path"]), ("DELETE", f"/sms/senders/{SENDER_UUID}"))

    def _assert_upload(self, filename, content_type):
        req = self.last()
        self.assertEqual((req["method"], req["path"]), ("POST", f"/sms/senders/{SENDER_UUID}/documents"))
        self.assertTrue(req["ctype"].startswith("multipart/form-data; boundary="))
        self.assertIn(f'name="file"; filename="{filename}"'.encode(), req["body"])
        self.assertIn(f"Content-Type: {content_type}".encode(), req["body"])
        self.assertIn(PDF, req["body"])

    def test_upload_document_bytes(self):
        doc = self.cb.senders.upload_document(SENDER_UUID, PDF, file_name="autorizacao.pdf")
        self.assertIsInstance(doc, SenderDocument)
        self.assertEqual((doc.id, doc.file_name, doc.content_type, doc.size), (DOC_ID, "autorizacao.pdf", "application/pdf", 8))
        self._assert_upload("autorizacao.pdf", "application/pdf")

    def test_upload_document_bytes_sniffs_type(self):
        self.cb.senders.upload_document(SENDER_UUID, PDF)
        self._assert_upload("document", "application/pdf")

    def test_upload_document_path_and_file_object(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "logo.JPG")
            with open(path, "wb") as fh:
                fh.write(PDF)
            self.cb.senders.upload_document(SENDER_UUID, path)
            self._assert_upload("logo.JPG", "image/jpeg")
            with open(path, "rb") as fh:
                self.cb.senders.upload_document(SENDER_UUID, fh, file_name="carta.png")
            self._assert_upload("carta.png", "image/png")
        self.cb.senders.upload_document(SENDER_UUID, io.BytesIO(PDF), file_name="x.pdf")
        self._assert_upload("x.pdf", "application/pdf")

    def test_upload_document_rejects_text(self):
        with self.assertRaises(TypeError):
            self.cb.senders.upload_document(SENDER_UUID, io.StringIO("texto"))

    def test_list_documents(self):
        docs = self.cb.senders.list_documents(SENDER_UUID)
        self.assertEqual(len(docs), 1)
        self.assertEqual(docs[0].uploaded_at, "2026-12-01T11:00:00Z")

    def test_download_and_delete_document(self):
        self.assertEqual(self.cb.senders.download_document(DOC_ID), PDF)
        self.assertEqual(self.last()["path"], f"/sms/senders/documents/{DOC_ID}")
        self.cb.senders.delete_document(DOC_ID)
        self.assertEqual((self.last()["method"], self.last()["path"]), ("DELETE", f"/sms/senders/documents/{DOC_ID}"))


class TestSenderWebhooks(unittest.TestCase):
    def test_event_constants(self):
        self.assertEqual(WebhookEventType.SENDER_APPROVED, "SenderApproved")
        self.assertEqual(WebhookEventType.SENDER_REJECTED, "SenderRejected")

    def test_parse_sender_rejected(self):
        envelope = {"event": "SenderRejected", "timestamp": "2026-12-02T09:00:00Z", "data": {
            "id": SENDER_UUID, "senderId": "KIANDA", "status": "Rejected",
            "rejectionReason": "Falta autorização.", "partnerClientId": CLIENT_ID,
            "reviewedAt": "2026-12-02T09:00:00Z"}}
        wh = CastBrick(api_key="x").webhooks
        ev = wh.parse_sender_reviewed(json.dumps(envelope).encode())
        self.assertIsInstance(ev, SenderReviewedEvent)
        self.assertEqual((ev.id, ev.sender_id, ev.status), (SENDER_UUID, "KIANDA", "Rejected"))
        self.assertEqual(ev.rejection_reason, "Falta autorização.")
        parsed = wh.parse_event(envelope)
        self.assertEqual(parsed.partner_client_id, CLIENT_ID)
        self.assertEqual(wh.parse_sender_reviewed(parsed).partner_client_id, CLIENT_ID)

    def test_parse_sender_approved_data_only(self):
        ev = CastBrick(api_key="x").webhooks.parse_sender_reviewed({
            "id": SENDER_UUID, "senderId": "KIANDA", "status": "Approved",
            "rejectionReason": None, "partnerClientId": None, "reviewedAt": "t"})
        self.assertEqual(ev.status, SenderStatus.APPROVED)
        self.assertIsNone(ev.rejection_reason)
        self.assertIsNone(ev.partner_client_id)


if __name__ == "__main__":
    unittest.main()
