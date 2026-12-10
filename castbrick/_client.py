from __future__ import annotations

import json
import uuid
import urllib.request
import urllib.error
import urllib.parse
from typing import Any, Optional


class CastBrickApiError(Exception):
    def __init__(self, status_code: int, body: str) -> None:
        self.status_code = status_code
        self.body = body
        super().__init__(f"CastBrick API error {status_code}: {body}")


class _Client:
    def __init__(self, api_key: str, base_url: str) -> None:
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")

    def _request(self, method: str, path: str, body: Any = None) -> Any:
        url = self._base_url + path
        data = json.dumps(body).encode() if body is not None else None
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Accept": "application/json",
            "User-Agent": "castbrick-python/0.4.0",
        }
        if data is not None:
            headers["Content-Type"] = "application/json"

        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req) as resp:
                raw = resp.read()
                if not raw:
                    return None
                return json.loads(raw)
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")
            raise CastBrickApiError(e.code, body) from e

    def get(self, path: str, params: Optional[dict] = None) -> Any:
        if params:
            filtered = {k: str(v) for k, v in params.items() if v is not None}
            if filtered:
                path = path + "?" + urllib.parse.urlencode(filtered)
        return self._request("GET", path)

    def post(self, path: str, body: Any = None) -> Any:
        return self._request("POST", path, body)

    def put(self, path: str, body: Any) -> Any:
        return self._request("PUT", path, body)

    def delete(self, path: str) -> None:
        self._request("DELETE", path)

    # ── Additive helpers (0.3.0): raw downloads and multipart uploads ────────

    def _raw(self, method: str, path: str, data: Optional[bytes] = None,
             content_type: Optional[str] = None, accept: str = "*/*") -> bytes:
        url = self._base_url + path
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Accept": accept,
            "User-Agent": "castbrick-python/0.4.0",
        }
        if content_type is not None:
            headers["Content-Type"] = content_type
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req) as resp:
                return resp.read()
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")
            raise CastBrickApiError(e.code, body) from e

    def get_bytes(self, path: str, params: Optional[dict] = None) -> bytes:
        """GET returning the raw response body (file downloads: xlsx, html, documents)."""
        if params:
            filtered = {k: str(v) for k, v in params.items() if v is not None}
            if filtered:
                path = path + "?" + urllib.parse.urlencode(filtered)
        return self._raw("GET", path)

    def post_multipart(self, path: str, field: str, filename: str, content: bytes,
                       content_type: str = "application/octet-stream") -> Any:
        """POST a single file as multipart/form-data and decode the JSON response."""
        boundary = "----castbrick" + uuid.uuid4().hex
        safe_name = filename.replace('"', "").replace("\r", "").replace("\n", "")
        body = b"".join([
            f"--{boundary}\r\n".encode(),
            f'Content-Disposition: form-data; name="{field}"; filename="{safe_name}"\r\n'.encode(),
            f"Content-Type: {content_type}\r\n\r\n".encode(),
            content,
            f"\r\n--{boundary}--\r\n".encode(),
        ])
        raw = self._raw("POST", path, body, f"multipart/form-data; boundary={boundary}", "application/json")
        return json.loads(raw) if raw else None
