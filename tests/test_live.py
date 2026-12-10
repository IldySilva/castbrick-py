"""
Tests for the live interactions resource (sessions, activities, results, moderation).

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
    LiveActivityType,
    LiveSession,
    LiveSessionListItem,
    LiveSessionResults,
    WebhookEventType,
)

SESSION_ID = "a1111111-1111-1111-1111-111111111111"
ACTIVITY_ID = "a2222222-2222-2222-2222-222222222222"
RESPONSE_ID = "a3333333-3333-3333-3333-333333333333"

LIST_ITEM = {
    "id": SESSION_ID, "title": "Town hall", "keyword": None, "code": "K7M2QX", "status": "Draft",
    "channels": ["Web"], "activities": 2, "participants": 0, "createdAt": "2026-12-01T10:00:00Z",
    "startedAt": None, "endedAt": None,
}

SESSION = {
    "id": SESSION_ID, "title": "Town hall", "keyword": None, "shortCode": "484", "code": "K7M2QX",
    "presenterToken": "a1b2c3", "status": "Live", "channels": ["Web"], "currentActivityId": ACTIVITY_ID,
    "showResultsToAudience": True, "createdAt": "2026-12-01T10:00:00Z", "startedAt": "2026-12-01T10:05:00Z",
    "endedAt": None, "participants": 42, "responses": 80,
    "activities": [{
        "id": ACTIVITY_ID, "type": "Quiz", "title": "Capital of Angola?", "order": 0, "status": "Open",
        "allowMultiple": False, "maxChoices": 1, "allowChange": False, "channels": [],
        "openedAt": "2026-12-01T10:06:00Z", "closedAt": None,
        "options": [
            {"id": "o1", "key": "A", "label": "Luanda", "order": 0, "isCorrect": True},
            {"id": "o2", "key": "B", "label": "Benguela", "order": 1, "isCorrect": False},
        ],
    }],
}

RESULTS = {
    "sessionId": SESSION_ID, "status": "Live", "currentActivityId": ACTIVITY_ID, "participants": 42,
    "activities": [
        {"id": ACTIVITY_ID, "type": "Quiz", "title": "Capital of Angola?", "status": "Closed", "participants": 40,
         "responses": 40, "options": [
             {"id": "o1", "key": "A", "label": "Luanda", "count": 30, "percent": 75.0, "isCorrect": True},
             {"id": "o2", "key": "B", "label": "Benguela", "count": 10, "percent": 25.0, "isCorrect": False}],
         "words": [], "texts": []},
        {"id": "w1", "type": "WordCloud", "title": "One word", "status": "Open", "participants": 3, "responses": 3,
         "options": [], "words": [{"text": "Inovação", "count": 2}],
         "texts": [{"id": RESPONSE_ID, "text": "Inovação", "status": "Accepted", "channel": "Web",
                    "createdAt": "2026-12-01T10:07:00Z"}]},
    ],
    "leaderboard": [{"rank": 1, "name": "Ana", "correct": 1, "answered": 1}],
}


class _Handler(BaseHTTPRequestHandler):
    log = []

    def log_message(self, *args):
        pass

    def _send(self, status, body=None):
        raw = b"" if body is None else json.dumps(body).encode()
        self.send_response(status)
        if raw:
            self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _handle(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path[3:] if parsed.path.startswith("/v1/") else parsed.path
        query = dict(urllib.parse.parse_qsl(parsed.query))
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b""
        body = json.loads(raw) if raw else None
        _Handler.log.append({"method": self.command, "path": path, "query": query, "body": body})

        if self.headers.get("Authorization") == "Bearer sms_only_key":
            return self._send(403, {"title": "Forbidden"})

        s, a = f"/live/sessions/{SESSION_ID}", f"/live/activities/{ACTIVITY_ID}"
        routes = {
            ("GET", "/live/sessions"): (200, {"items": [LIST_ITEM], "totalCount": 1, "pageNumber": 1,
                                              "totalPages": 1, "hasNextPage": False, "hasPreviousPage": False}),
            ("POST", "/live/sessions"): (200, {"id": SESSION_ID}),
            ("GET", s): (200, SESSION),
            ("PUT", s): (204, None),
            ("DELETE", s): (204, None),
            ("POST", s + "/start"): (204, None),
            ("POST", s + "/end"): (204, None),
            ("GET", s + "/results"): (200, RESULTS),
            ("POST", s + "/activities"): (200, {"id": ACTIVITY_ID}),
            ("PUT", f"{s}/activities/{ACTIVITY_ID}"): (200, {"id": ACTIVITY_ID}),
            ("DELETE", a): (204, None),
            ("POST", a + "/open"): (204, None),
            ("POST", a + "/close"): (204, None),
            ("POST", a + "/words"): (200, {"updated": 3}),
            ("POST", f"/live/responses/{RESPONSE_ID}/approve"): (204, None),
            ("POST", f"/live/responses/{RESPONSE_ID}/reject"): (204, None),
        }
        if (self.command, path) in routes:
            return self._send(*routes[(self.command, path)])
        return self._send(404, {"title": "NotFound"})

    do_GET = do_POST = do_PUT = do_DELETE = _handle


class TestLiveResource(unittest.TestCase):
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
        self.assertIsNotNone(self.cb.live)

    def test_list_sessions(self):
        page = self.cb.live.list_sessions(page=2, page_size=10, search="town")
        self.assertIsInstance(page.items[0], LiveSessionListItem)
        self.assertEqual(page.items[0].code, "K7M2QX")
        self.assertEqual(self.last()["query"], {"page": "2", "pageSize": "10", "search": "town"})

    def test_create_session(self):
        sid = self.cb.live.create_session(title="Town hall", show_results_to_audience=False)
        self.assertEqual(sid, SESSION_ID)
        self.assertEqual(self.last()["body"], {"title": "Town hall", "showResultsToAudience": False})

    def test_get_session(self):
        s = self.cb.live.get_session(SESSION_ID)
        self.assertIsInstance(s, LiveSession)
        self.assertEqual(s.presenter_token, "a1b2c3")
        self.assertEqual(s.activities[0].options[0].is_correct, True)
        self.assertEqual(s.current_activity_id, ACTIVITY_ID)

    def test_update_delete_start_end(self):
        self.cb.live.update_session(SESSION_ID, title="Town hall 2")
        self.assertEqual(self.last()["method"], "PUT")
        self.assertEqual(self.last()["body"], {"title": "Town hall 2"})
        self.cb.live.start_session(SESSION_ID)
        self.assertEqual(self.last()["path"], f"/live/sessions/{SESSION_ID}/start")
        self.cb.live.end_session(SESSION_ID)
        self.assertEqual(self.last()["path"], f"/live/sessions/{SESSION_ID}/end")
        self.cb.live.delete_session(SESSION_ID)
        self.assertEqual(self.last()["method"], "DELETE")

    def test_create_activity(self):
        aid = self.cb.live.create_activity(
            SESSION_ID, type=LiveActivityType.QUIZ, title="Capital of Angola?",
            options=[{"label": "Luanda", "is_correct": True}, "Benguela"])
        self.assertEqual(aid, ACTIVITY_ID)
        self.assertEqual(self.last()["body"], {
            "type": "Quiz", "title": "Capital of Angola?",
            "options": [{"label": "Luanda", "isCorrect": True}, {"label": "Benguela", "isCorrect": False}]})

    def test_update_activity(self):
        aid = self.cb.live.update_activity(SESSION_ID, ACTIVITY_ID, type="Poll", title="Pick two",
                                           options=["A", "B", "C"], allow_multiple=True, max_choices=2)
        self.assertEqual(aid, ACTIVITY_ID)
        body = self.last()["body"]
        self.assertTrue(body["allowMultiple"])
        self.assertEqual(body["maxChoices"], 2)
        self.assertNotIn("allowChange", body)

    def test_open_close_delete_activity(self):
        self.cb.live.open_activity(ACTIVITY_ID)
        self.assertEqual(self.last()["path"], f"/live/activities/{ACTIVITY_ID}/open")
        self.cb.live.close_activity(ACTIVITY_ID)
        self.assertEqual(self.last()["path"], f"/live/activities/{ACTIVITY_ID}/close")
        self.cb.live.delete_activity(ACTIVITY_ID)
        self.assertEqual(self.last()["method"], "DELETE")

    def test_results(self):
        r = self.cb.live.get_results(SESSION_ID)
        self.assertIsInstance(r, LiveSessionResults)
        self.assertEqual(r.activities[0].options[0].percent, 75.0)
        self.assertEqual(r.activities[1].words[0].text, "Inovação")
        self.assertEqual(r.activities[1].texts[0].id, RESPONSE_ID)
        self.assertEqual(r.leaderboard[0].name, "Ana")

    def test_results_without_leaderboard(self):
        r = LiveSessionResults._from_dict({"sessionId": SESSION_ID, "status": "Draft", "activities": []})
        self.assertIsNone(r.leaderboard)

    def test_moderation(self):
        self.cb.live.approve_response(RESPONSE_ID)
        self.assertEqual(self.last()["path"], f"/live/responses/{RESPONSE_ID}/approve")
        self.cb.live.reject_response(RESPONSE_ID)
        self.assertEqual(self.last()["path"], f"/live/responses/{RESPONSE_ID}/reject")
        self.assertEqual(self.cb.live.set_word_hidden(ACTIVITY_ID, "spam"), 3)
        self.assertEqual(self.last()["body"], {"text": "spam", "hide": True})
        self.cb.live.set_word_hidden(ACTIVITY_ID, "spam", hide=False)
        self.assertEqual(self.last()["body"], {"text": "spam", "hide": False})

    def test_sms_only_key_forbidden(self):
        cb = CastBrick(api_key="sms_only_key", base_url=self.base_url)
        with self.assertRaises(CastBrickApiError) as ctx:
            cb.live.list_sessions()
        self.assertEqual(ctx.exception.status_code, 403)

    def test_webhook_event_constants(self):
        self.assertEqual(WebhookEventType.LIVE_SESSION_STARTED, "LiveSessionStarted")
        self.assertEqual(WebhookEventType.LIVE_SESSION_ENDED, "LiveSessionEnded")
        self.assertEqual(WebhookEventType.LIVE_ACTIVITY_CLOSED, "LiveActivityClosed")


if __name__ == "__main__":
    unittest.main()
