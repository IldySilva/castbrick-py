from __future__ import annotations

from typing import List, Optional

from ._client import _Client
from ._models import LiveSession, LiveSessionListItem, LiveSessionResults, PagedResult


def _session_body(
    title: str,
    keyword: Optional[str],
    channels: Optional[List[str]],
    show_results_to_audience: Optional[bool],
) -> dict:
    body: dict = {"title": title}
    if keyword is not None:
        body["keyword"] = keyword
    if channels is not None:
        body["channels"] = channels
    if show_results_to_audience is not None:
        body["showResultsToAudience"] = show_results_to_audience
    return body


def _activity_body(
    type: str,
    title: str,
    options: Optional[List[dict]],
    allow_multiple: Optional[bool],
    max_choices: Optional[int],
    allow_change: Optional[bool],
) -> dict:
    body: dict = {"type": type, "title": title}
    if options is not None:
        body["options"] = [
            {"label": o, "isCorrect": False} if isinstance(o, str)
            else {"label": o["label"], "isCorrect": bool(o.get("is_correct", o.get("isCorrect", False)))}
            for o in options
        ]
    if allow_multiple is not None:
        body["allowMultiple"] = allow_multiple
    if max_choices is not None:
        body["maxChoices"] = max_choices
    if allow_change is not None:
        body["allowChange"] = allow_change
    return body


class LiveResource:
    """Live interactions: polls, votes, word clouds, audience Q&A and quizzes.

    Participants answer on the web at ``https://castbrick.co/e/{code}``; the presenter
    screen is ``https://castbrick.co/present/{presenter_token}``. Needs an API key with
    full permission (SMS-only keys get 403).
    """

    def __init__(self, client: _Client) -> None:
        self._c = client

    # ── Sessions ─────────────────────────────────────────────────────────────

    def list_sessions(
        self, page: int = 1, page_size: int = 20, search: Optional[str] = None
    ) -> PagedResult[LiveSessionListItem]:
        """List sessions, most recent first."""
        params = {"page": page, "pageSize": page_size, "search": search}
        return PagedResult._from_dict(self._c.get("/live/sessions", params), LiveSessionListItem)

    def create_session(
        self,
        *,
        title: str,
        keyword: Optional[str] = None,
        channels: Optional[List[str]] = None,
        show_results_to_audience: Optional[bool] = None,
    ) -> str:
        """Create a session (status ``Draft``). Returns the new session ID.

        ``channels`` currently only accepts ``["Web"]`` (the default); ``keyword`` is
        reserved for SMS voting, which is not available yet.
        """
        res = self._c.post("/live/sessions", _session_body(title, keyword, channels, show_results_to_audience))
        return str(res["id"]) if isinstance(res, dict) else str(res)

    def get_session(self, session_id: str) -> LiveSession:
        """Session with its activities, public ``code`` and ``presenter_token``."""
        return LiveSession._from_dict(self._c.get(f"/live/sessions/{session_id}"))

    def update_session(
        self,
        session_id: str,
        *,
        title: str,
        keyword: Optional[str] = None,
        channels: Optional[List[str]] = None,
        show_results_to_audience: Optional[bool] = None,
    ) -> None:
        """Update a session. ``channels`` and ``show_results_to_audience`` keep their value when ``None``.
        Ended sessions cannot be changed."""
        self._c.put(f"/live/sessions/{session_id}", _session_body(title, keyword, channels, show_results_to_audience))

    def delete_session(self, session_id: str) -> None:
        """Delete a session with all its activities and responses."""
        self._c.delete(f"/live/sessions/{session_id}")

    def start_session(self, session_id: str) -> None:
        """Put the session live (sends ``LiveSessionStarted`` the first time)."""
        self._c.post(f"/live/sessions/{session_id}/start")

    def end_session(self, session_id: str) -> None:
        """End the session: closes the open activity and sends ``LiveSessionEnded``. Cannot be undone."""
        self._c.post(f"/live/sessions/{session_id}/end")

    def get_results(self, session_id: str) -> LiveSessionResults:
        """Aggregated results of every activity (and the quiz leaderboard, if any)."""
        return LiveSessionResults._from_dict(self._c.get(f"/live/sessions/{session_id}/results"))

    # ── Activities ───────────────────────────────────────────────────────────

    def create_activity(
        self,
        session_id: str,
        *,
        type: str,
        title: str,
        options: Optional[List] = None,
        allow_multiple: Optional[bool] = None,
        max_choices: Optional[int] = None,
        allow_change: Optional[bool] = None,
    ) -> str:
        """Add an activity. ``type`` is ``Poll``, ``Vote``, ``WordCloud``, ``QnA`` or ``Quiz``
        (see :class:`LiveActivityType`). Poll, Vote and Quiz need 2–20 ``options``: each a label
        string or ``{"label": ..., "is_correct": True}`` (a Quiz needs exactly one correct option).
        Returns the new activity ID."""
        body = _activity_body(type, title, options, allow_multiple, max_choices, allow_change)
        res = self._c.post(f"/live/sessions/{session_id}/activities", body)
        return str(res["id"]) if isinstance(res, dict) else str(res)

    def update_activity(
        self,
        session_id: str,
        activity_id: str,
        *,
        type: str,
        title: str,
        options: Optional[List] = None,
        allow_multiple: Optional[bool] = None,
        max_choices: Optional[int] = None,
        allow_change: Optional[bool] = None,
    ) -> str:
        """Update an activity. Type and options cannot change once it has responses.
        Returns the activity ID."""
        body = _activity_body(type, title, options, allow_multiple, max_choices, allow_change)
        res = self._c.put(f"/live/sessions/{session_id}/activities/{activity_id}", body)
        return str(res["id"]) if isinstance(res, dict) else str(activity_id)

    def delete_activity(self, activity_id: str) -> None:
        """Delete an activity and its responses."""
        self._c.delete(f"/live/activities/{activity_id}")

    def open_activity(self, activity_id: str) -> None:
        """Open an activity for answers (closes the one that was open and puts the session live)."""
        self._c.post(f"/live/activities/{activity_id}/open")

    def close_activity(self, activity_id: str) -> None:
        """Close an activity (sends ``LiveActivityClosed`` with its final results)."""
        self._c.post(f"/live/activities/{activity_id}/close")

    # ── Moderation ───────────────────────────────────────────────────────────

    def approve_response(self, response_id: str) -> None:
        """Approve an audience question (or word) so it shows on the presenter screen."""
        self._c.post(f"/live/responses/{response_id}/approve")

    def reject_response(self, response_id: str) -> None:
        """Reject an audience question (or word)."""
        self._c.post(f"/live/responses/{response_id}/reject")

    def set_word_hidden(self, activity_id: str, text: str, hide: bool = True) -> int:
        """Hide (or show again with ``hide=False``) a word in a word cloud.
        Returns how many responses were updated."""
        res = self._c.post(f"/live/activities/{activity_id}/words", {"text": text, "hide": hide})
        return int(res["updated"]) if isinstance(res, dict) else int(res or 0)
