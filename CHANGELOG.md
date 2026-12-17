# Changelog

## 0.5.0 — 2026-12-17

Additive release — no breaking changes.

### New Features
- **Sender IDs** (`cb.senders`): `list`, `get`, `create` (with optional `partner_client_id` for resellers), `update`, `delete`, and documents `upload_document`, `list_documents`, `download_document`, `delete_document`.
- New types: `Sender`, `SenderDocument`, `SenderStatus` (constants), `SenderReviewedEvent`.
- **Webhooks** — new `WebhookEventType` constants `SENDER_APPROVED`, `SENDER_REJECTED` and helper `webhooks.parse_sender_reviewed()`.

### Changes
- `User-Agent` is now `castbrick-python/0.5.0`.

## 0.4.0 — 2026-12-10

Additive release — no breaking changes.

### New Features
- **Live interactions** (`cb.live`): `list_sessions`, `create_session`, `get_session`, `update_session`, `delete_session`, `start_session`, `end_session`, `get_results`, `create_activity`, `update_activity`, `delete_activity`, `open_activity`, `close_activity`, `approve_response`, `reject_response` and `set_word_hidden`.
- New types: `LiveActivityType` (constants), `LiveSession`, `LiveSessionListItem`, `LiveActivity`, `LiveOption`, `LiveSessionResults`, `LiveActivityResults`, `LiveOptionResult`, `LiveWordResult`, `LiveTextResult`, `LiveLeaderboardEntry`.
- **Webhooks** — new `WebhookEventType` constants `LIVE_SESSION_STARTED`, `LIVE_SESSION_ENDED`, `LIVE_ACTIVITY_CLOSED`.

### Changes
- `User-Agent` is now `castbrick-python/0.4.0`.

## 0.3.0 — 2026-12-07

Additive release — no breaking changes.

### New Features
- **Partner clients** (`cb.partner`): `list_clients`, `export_clients`, `get_client`, `create_client`, `update_client`, `delete_client`, `suspend_client`, `resume_client`, `allocate`, `create_client_key`, `revoke_client_key`, `assign_key`, `assign_sender`, `enable_portal`, `disable_portal`, `get_statement`, `get_statement_file` (xlsx/html) and `import_clients` (CSV upload).
- New types: `PartnerClient`, `PartnerClientsReport`, `PartnerClientsTotals`, `PartnerClientDetail`, `PartnerClientKey`, `PartnerClientSender`, `PartnerClientMonth`, `PartnerClientAllocation`, `CreatedClientKey`, `PartnerClientImportResult`, `PartnerClientImportError`, `PartnerClientStatement`, `StatementDay`, `StatementSender`.
- **`sms.list()`** — new optional `partner_client_id` filter.
- **`SmsMessage.partner_client_id`** — new optional field (defaults to `None`).
- **Webhooks** — `WebhookEventType` constants (incl. new `PARTNER_CLIENT_LIMIT_REACHED`), `WebhookEvent` (with optional `partner_client_id`), `PartnerClientLimitReachedEvent`, and helpers `webhooks.parse_event()` / `webhooks.parse_partner_client_limit_reached()`.
- `_Client` gains `get_bytes()` and `post_multipart()` for file downloads/uploads.

### Changes
- `User-Agent` is now `castbrick-python/0.3.0`.

## 0.2.4 — 2026-10-20

### Bug Fixes
- Added `User-Agent: castbrick-python/0.2.4` header to prevent Cloudflare WAF Error 1010 from blocking default `Python-urllib` signatures.
- Fixed missing module files (`_billing.py`, `_segments.py`, `_templates.py`, `_webhooks.py`) in published PyPI package caused by `.gitignore` wildcard.
- Added `from __future__ import annotations` and fixed `list` method shadowing for Python 3.8-3.14 compatibility.

## 0.2.0 — 2026-07-18

### New Features
- Added support for `Billing` API (`castbrick.billing`)
- Added support for `Segments` API (`castbrick.segments`)
- Added support for `Templates` API (`castbrick.templates`)
- Added support for `Webhooks` API (`castbrick.webhooks`)

---

## 0.1.3 — 2026-06-01

### Bug Fixes
- **`sms.cancel_scheduled()`** — fixed endpoint from `POST /sms/cancel-scheduled` to `DELETE /sms/{id}` (was completely broken)
- **`contacts.create_list()`** — now correctly returns `str` (the new list ID) instead of trying to deserialize a `ContactList` object
- **`contacts.create()`** — removed unsupported `emails` parameter; API only accepts `phone_numbers`
- **`CastBrick` default `base_url`** — corrected to `https://api.castbrick.co` (was incorrectly including `/v1` path prefix causing all requests to 404)

### New Features
- **`sms.send()`** — added `fallback: bool | None` parameter to control sender ID fallback behaviour
- **`sms.list()`** — added `status`, `phone`, `from_date` and `to_date` filter parameters
- **`_Client.get()`** — now accepts an optional `params: dict` argument, building the query string with proper URL encoding

### Breaking Changes
- `contacts.create(emails=..., phone_numbers=...)` → `contacts.create(phone_numbers=...)`

---

## 0.1.2

- Initial release.
