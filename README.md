# castbrick

Official Python SDK for the [CastBrick](https://castbrick.co) API — send SMS, manage contacts and run broadcasts.

Zero dependencies. Works with Python 3.8+.

## Installation

```bash
pip install castbrick
```

## Quick start

```python
import os
from castbrick import CastBrick

cb = CastBrick(api_key=os.environ["CASTBRICK_API_KEY"])

result = cb.sms.send(
    to=["+244923000000"],
    content="Hello from CastBrick!",
)
print(result.message_id, result.status)
```

## SMS

```python
# Send
result = cb.sms.send(
    to=["+244923000000", "+244912000000"],
    content="Your OTP is 1234",
    sender_id="MyApp",                    # optional — your approved Sender ID
    scheduled_at="2026-11-28T09:00:00Z",  # optional — schedule for later
    fallback=True,                        # optional — fall back to CastBrick sender if senderId unavailable
)

# List (with optional filters)
page = cb.sms.list(
    page=1,
    page_size=20,
    status="delivered",           # pending | sent | delivered | failed | scheduled
    phone="+244923000000",
    from_date="2026-01-01T00:00:00Z",
    to_date="2026-06-01T00:00:00Z",
)
print(page.total_count)

# Cancel a scheduled SMS
cb.sms.cancel_scheduled("message-id")

# Partner accounts: only the messages of one of your clients
page = cb.sms.list(partner_client_id="client-id")
print(page.items[0].partner_client_id)  # None for messages without a partner client
```

## Contacts

```python
# List (with optional search)
page = cb.contacts.list(search="joão")

# Get
contact = cb.contacts.get("contact-id")

# Create — comma or newline-separated phone numbers
cb.contacts.create(phone_numbers="+244923000000\n+244912000000")

# Delete
cb.contacts.delete("contact-id")

# Contact lists
list_id = cb.contacts.create_list("VIP Customers")  # returns the new list ID (str)
cb.contacts.add_to_list(list_id, contact.id)
cb.contacts.remove_from_list(list_id, contact.id)
```

## Broadcasts

```python
# Create
broadcast_id = cb.broadcasts.create(
    name="Black Friday",
    message="50% off everything today!",
    contact_list_id="list-id",  # optional
    sender_id="MyApp",          # optional
)

# Send immediately
cb.broadcasts.send(broadcast_id)

# Update with schedule
cb.broadcasts.update(
    broadcast_id,
    name="Black Friday",
    message="50% off everything today!",
    schedule_at="2026-11-28T09:00:00Z",
)

# Other operations
cb.broadcasts.cancel(broadcast_id)
new_id = cb.broadcasts.duplicate(broadcast_id)
cb.broadcasts.delete(broadcast_id)
```

## Billing

```python
# Get current credit balance
balance = cb.billing.get_balance()

# List available credit packages
packages = cb.billing.list_packages()

# List credit consumption/transaction history
history = cb.billing.list_transactions()
```

## Segments, Templates & Webhooks

The SDK also provides native access to `cb.segments`, `cb.templates`, and `cb.webhooks`.

```python
# Example: Create a Webhook
cb.webhooks.create(
    url="https://yourapp.com/webhooks/castbrick",
    events=["sms.delivered", "sms.failed"]
)
```

## Partner clients (resellers)

Available to partner accounts. Use a dashboard session or a **Full**, non-sandbox API key that is
**not** linked to a client — otherwise the API returns `403 Partner.ApiKeyNotAllowed`.

```python
# Report for the period (defaults to the current month)
report = cb.partner.list_clients(from_date="2026-12-01T00:00:00Z", search="kianda")
for c in report.items:
    print(c.name, c.used_this_month, c.monthly_sms_limit, c.allocation_balance)

# Create / update / delete
client_id = cb.partner.create_client(
    name="Loja Kianda",
    contact_email="ana@kianda.ao",
    monthly_sms_limit=1000,       # None = no limit
    resale_price_per_sms=12.5,    # optional, Kz
    notify_contact=True,          # optional, contact also gets limit/balance alerts
)
cb.partner.update_client(client_id, name="Loja Kianda", monthly_sms_limit=2000)
# On update: name/contact/notes/limit are always sent (None clears them);
# resale_price_per_sms, uses_allocation and notify_contact keep their value when None.
cb.partner.update_client(client_id, name="Loja Kianda", clear_resale_price=True)

detail = cb.partner.get_client(client_id, months=6)   # keys, senders, months, allocations

# Pause / resume all sends of a client
cb.partner.suspend_client(client_id, reason="Late payment")
cb.partner.resume_client(client_id)

# Allocated SMS balance: positive gives, negative removes. Returns the new balance.
balance = cb.partner.allocate(client_id, 5000, note="December pack")

# SMS-only key for the client — the full key is only returned once
key = cb.partner.create_client_key(client_id, name="Kianda prod")
print(key.key)
cb.partner.revoke_client_key(client_id, key.id)

# Link existing keys / senders (by UUID) to a client, or unlink with None
cb.partner.assign_key("api-key-id", client_id)
cb.partner.assign_sender("sender-uuid", None)

# Read-only portal for the end client (public URL /public/partner-portal/{token})
token = cb.partner.enable_portal(client_id)
cb.partner.disable_portal(client_id)

# Monthly statement
statement = cb.partner.get_statement(client_id, period="2026-11")
print(statement.billable, statement.resale_amount_kz)
xlsx = cb.partner.get_statement_file(client_id, period="2026-11", format="xlsx")
html = cb.partner.get_statement_file(client_id, period="2026-11", format="html")  # print / save as PDF

# Excel export of the report
open("clients.xlsx", "wb").write(cb.partner.export_clients())

# Import from CSV (str, bytes, pathlib.Path or file object). Header needs name/nome;
# optional contactName, email, phone/telefone, limit/limite, notes/notas. Separator , or ;
from pathlib import Path
result = cb.partner.import_clients(Path("clients.csv"))
print(result.created, result.skipped, [(e.line, e.message) for e in result.errors])
```

Sends and Verify codes of a client can fail with `PartnerClient.Suspended`,
`PartnerClient.MonthlyLimitReached` or `PartnerClient.InsufficientBalance`.

### Webhooks for partners

```python
from castbrick import WebhookEventType

cb.webhooks.create(endpoint="https://yourapp.com/hooks", event_type=WebhookEventType.PARTNER_CLIENT_LIMIT_REACHED)

# In your webhook handler (signature verification not included)
event = cb.webhooks.parse_event(request_body)
print(event.event, event.partner_client_id)   # partner_client_id is None for non-partner messages

if event.event == WebhookEventType.PARTNER_CLIENT_LIMIT_REACHED:
    e = cb.webhooks.parse_partner_client_limit_reached(event)
    print(e.name, e.reason, e.used, e.limit, e.period)   # reason: monthly_limit | allocation_exhausted
```

## Sender IDs

Request and track SMS Sender IDs by API. New senders (and renamed ones) start as
`Pending` until CastBrick reviews them; then they become `Approved` or `Rejected`
(with `rejection_reason`). Partners (resellers) can request a sender on behalf of a
client with `partner_client_id`.

```python
from pathlib import Path
from castbrick import SenderStatus

# Request a Sender ID: 1-11 chars (letters, digits, space . - &, with a letter) or 3-15 digits
sender_uuid = cb.senders.create(sender_id="KIANDA", description="Loja Kianda",
                                partner_client_id=client_id)   # partner_client_id optional

# Supporting documents (PDF/PNG/JPEG, up to 5 MB, max 5 per sender):
# bytes, a path (str / pathlib.Path) or a binary file object
doc = cb.senders.upload_document(sender_uuid, Path("authorization.pdf"))
docs = cb.senders.list_documents(sender_uuid)
pdf = cb.senders.download_document(doc.id)
cb.senders.delete_document(doc.id)

# Track the request
s = cb.senders.get(sender_uuid)
if s.status == SenderStatus.REJECTED:
    print(s.rejection_reason, s.reviewed_at)

for s in cb.senders.list():
    print(s.sender_id, s.status, s.partner_client_name, s.is_default)

# Update (renaming sends it back to Pending) / delete
cb.senders.update(sender_uuid, sender_id="KIANDA", description="Loja Kianda", is_default=True)
cb.senders.delete(sender_uuid)
```

Errors on create (`CastBrickApiError`, status 400): `Sender.Required`,
`Sender.InvalidFormat`, `SenderIdAlreadyExists`, or a partner client error when
`partner_client_id` is not one of your clients. `get` returns 404 `Sender.NotFound`.

Get notified of the review with the `SenderApproved` / `SenderRejected` webhooks:

```python
cb.webhooks.create(endpoint="https://yourapp.com/hooks", event_type=WebhookEventType.SENDER_APPROVED)
cb.webhooks.create(endpoint="https://yourapp.com/hooks", event_type=WebhookEventType.SENDER_REJECTED)

event = cb.webhooks.parse_event(request_body)
if event.event in (WebhookEventType.SENDER_APPROVED, WebhookEventType.SENDER_REJECTED):
    e = cb.webhooks.parse_sender_reviewed(event)
    print(e.id, e.sender_id, e.status, e.rejection_reason, e.partner_client_id, e.reviewed_at)
```

## Live interactions

`cb.live` runs live polls, votes, word clouds, audience Q&A and quizzes. Participants answer
on the web (link or QR code) at `https://castbrick.co/e/{code}`; the presenter screen is
`https://castbrick.co/present/{presenter_token}` — treat the presenter token like a secret.
Needs an API key with full permission (SMS-only keys get `403`).

```python
from castbrick import LiveActivityType, WebhookEventType

session_id = cb.live.create_session(title="Town hall", show_results_to_audience=True)
session = cb.live.get_session(session_id)          # session.code, session.presenter_token, activities
page = cb.live.list_sessions(page=1, page_size=20, search="town")

poll_id = cb.live.create_activity(
    session_id, type=LiveActivityType.POLL, title="Which topic next?",
    options=["Pricing", "Roadmap", "Hiring"], allow_multiple=True, max_choices=2,
)
quiz_id = cb.live.create_activity(
    session_id, type=LiveActivityType.QUIZ, title="Capital of Angola?",
    options=[{"label": "Luanda", "is_correct": True}, "Benguela"],
)
cloud_id = cb.live.create_activity(session_id, type=LiveActivityType.WORD_CLOUD, title="One word for today")

cb.live.start_session(session_id)
cb.live.open_activity(poll_id)       # one open activity at a time
cb.live.close_activity(poll_id)

results = cb.live.get_results(session_id)
for a in results.activities:
    print(a.title, [(o.label, o.count, o.percent) for o in a.options], [(w.text, w.count) for w in a.words])
print(results.leaderboard)           # quiz ranking (None when there are no quizzes)

# Moderation
cb.live.approve_response(response_id)          # Q&A question → shown on screen
cb.live.reject_response(response_id)
cb.live.set_word_hidden(cloud_id, "spam")      # hide=False shows it again

cb.live.end_session(session_id)                # closes the open activity; cannot be undone
```

Webhook events `WebhookEventType.LIVE_SESSION_STARTED`, `LIVE_ACTIVITY_CLOSED` and
`LIVE_SESSION_ENDED` carry the session and its results (never one per vote); read them with
`cb.webhooks.parse_event(body).data`.

## Error handling

```python
from castbrick import CastBrickApiError

try:
    cb.sms.send(to=["+244923000000"], content="Hello!")
except CastBrickApiError as e:
    print(f"{e.status_code}: {e.body}")
    # 401 → invalid or revoked API key
    # 402 → insufficient credits
    # 422 → validation error
```

## License

MIT
