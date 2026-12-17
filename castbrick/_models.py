from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Dict, Generic, List, Optional, TypeVar

T = TypeVar("T")


@dataclass
class PagedResult(Generic[T]):
    items: List[T]
    total_count: int
    page_number: int
    total_pages: int
    has_next_page: bool
    has_previous_page: bool

    @classmethod
    def _from_dict(cls, data: dict, item_cls):
        return cls(
            items=[item_cls._from_dict(i) for i in data.get("items", [])],
            total_count=data.get("totalCount", 0),
            page_number=data.get("pageNumber", 1),
            total_pages=data.get("totalPages", 1),
            has_next_page=data.get("hasNextPage", False),
            has_previous_page=data.get("hasPreviousPage", False),
        )


# ── SMS ──────────────────────────────────────────────────────────────────────

@dataclass
class SendSmsResponse:
    message_id: str
    status: str
    recipient_count: int
    timestamp: str
    error: Optional[str] = None

    @classmethod
    def _from_dict(cls, d: dict) -> "SendSmsResponse":
        return cls(
            message_id=d["messageId"],
            status=d["status"],
            recipient_count=d["recipientCount"],
            timestamp=d["timestamp"],
            error=d.get("error"),
        )


@dataclass
class SmsMessage:
    id: str
    recipient_phone: str
    message: str
    status: str
    retry_count: int
    contact_name: Optional[str] = None
    campaign_name: Optional[str] = None
    campaign_id: Optional[str] = None
    sender_id: Optional[str] = None
    error_message: Optional[str] = None
    scheduled_at: Optional[str] = None
    sent_at: Optional[str] = None
    delivered_at: Optional[str] = None
    partner_client_id: Optional[str] = None

    @classmethod
    def _from_dict(cls, d: dict) -> "SmsMessage":
        return cls(
            id=d["id"],
            recipient_phone=d["recipientPhone"],
            message=d["message"],
            status=d["status"],
            retry_count=d.get("retryCount", 0),
            contact_name=d.get("contactName"),
            campaign_name=d.get("campaignName"),
            campaign_id=d.get("campaignId"),
            sender_id=d.get("senderId"),
            error_message=d.get("errorMessage"),
            scheduled_at=d.get("scheduledAt"),
            sent_at=d.get("sentAt"),
            delivered_at=d.get("deliveredAt"),
            partner_client_id=d.get("partnerClientId"),
        )


# ── Contacts ─────────────────────────────────────────────────────────────────

@dataclass
class Contact:
    id: str
    tenant_id: str
    created_at: str
    name: Optional[str] = None
    phone_number: Optional[str] = None
    email: Optional[str] = None

    @classmethod
    def _from_dict(cls, d: dict) -> "Contact":
        return cls(
            id=d["id"],
            tenant_id=d["tenantId"],
            created_at=d["createdAt"],
            name=d.get("name"),
            phone_number=d.get("phoneNumber"),
            email=d.get("email"),
        )


@dataclass
class ContactList:
    id: str
    name: str
    tenant_id: str
    contact_count: int
    created_at: str

    @classmethod
    def _from_dict(cls, d: dict) -> "ContactList":
        return cls(
            id=d["id"],
            name=d["name"],
            tenant_id=d["tenantId"],
            contact_count=d["contactCount"],
            created_at=d["createdAt"],
        )


# ── Broadcasts ───────────────────────────────────────────────────────────────

@dataclass
class Broadcast:
    id: str
    name: str
    status: str
    message: str
    created_at: str
    sender_id: Optional[str] = None
    contact_list_id: Optional[str] = None
    scheduled_at: Optional[str] = None

    @classmethod
    def _from_dict(cls, d: dict) -> "Broadcast":
        return cls(
            id=d["id"],
            name=d["name"],
            status=d["status"],
            message=d["message"],
            created_at=d["createdAt"],
            sender_id=d.get("senderId"),
            contact_list_id=d.get("contactListId"),
            scheduled_at=d.get("scheduledAt"),
        )


# ── Templates ────────────────────────────────────────────────────────────────

@dataclass
class Template:
    id: str
    name: str
    content: str
    created_at: str
    subject: Optional[str] = None

    @classmethod
    def _from_dict(cls, d: dict) -> "Template":
        return cls(
            id=d["id"],
            name=d["name"],
            content=d["content"],
            created_at=d["createdAt"],
            subject=d.get("subject"),
        )


# ── Webhooks ─────────────────────────────────────────────────────────────────

@dataclass
class Webhook:
    id: str
    endpoint: str
    event_type: str
    is_active: bool
    created_at: str

    @classmethod
    def _from_dict(cls, d: dict) -> "Webhook":
        return cls(
            id=d["id"],
            endpoint=d["endpoint"],
            event_type=d["eventType"],
            is_active=d["isActive"],
            created_at=d["createdAt"],
        )


@dataclass
class WebhookLog:
    id: str
    webhook_id: str
    event_type: str
    status_code: int
    attempt: int
    delivered_at: str

    @classmethod
    def _from_dict(cls, d: dict) -> "WebhookLog":
        return cls(
            id=d["id"],
            webhook_id=d["webhookId"],
            event_type=d["eventType"],
            status_code=d["statusCode"],
            attempt=d["attempt"],
            delivered_at=d["deliveredAt"],
        )


# ── Segments ─────────────────────────────────────────────────────────────────

@dataclass
class Segment:
    id: str
    name: str
    contact_count: int
    created_at: str
    description: Optional[str] = None
    rules_operator: Optional[str] = None

    @classmethod
    def _from_dict(cls, d: dict) -> "Segment":
        return cls(
            id=d["id"],
            name=d["name"],
            contact_count=d["contactCount"],
            created_at=d["createdAt"],
            description=d.get("description"),
            rules_operator=d.get("rulesOperator"),
        )


# ── Billing ──────────────────────────────────────────────────────────────────

@dataclass
class BillingBalance:
    balance: float
    low_balance_threshold: float
    alert_email: str
    last_alert_sent_at: Optional[str] = None

    @classmethod
    def _from_dict(cls, d: dict) -> "BillingBalance":
        return cls(
            balance=d["balance"],
            low_balance_threshold=d["lowBalanceThreshold"],
            alert_email=d["alertEmail"],
            last_alert_sent_at=d.get("lastAlertSentAt"),
        )


@dataclass
class CreditPack:
    id: str
    name: str
    credits: int
    price: float
    currency: str
    price_per_sms: float

    @classmethod
    def _from_dict(cls, d: dict) -> "CreditPack":
        return cls(
            id=d["id"],
            name=d["name"],
            credits=d["credits"],
            price=d["price"],
            currency=d["currency"],
            price_per_sms=d["pricePerSms"],
        )


@dataclass
class InitiatePaymentResponse:
    payment_url: str
    provider_ref: str
    payment_id: str

    @classmethod
    def _from_dict(cls, d: dict) -> "InitiatePaymentResponse":
        return cls(
            payment_url=d["paymentUrl"],
            provider_ref=d["providerRef"],
            payment_id=d["paymentId"],
        )


@dataclass
class PaymentInfo:
    id: str
    amount: float
    currency: str
    status: str
    provider_ref: str
    credits_granted: int
    created_at: str

    @classmethod
    def _from_dict(cls, d: dict) -> "PaymentInfo":
        return cls(
            id=d["id"],
            amount=d["amount"],
            currency=d["currency"],
            status=d["status"],
            provider_ref=d["providerRef"],
            credits_granted=d["creditsGranted"],
            created_at=d["createdAt"],
        )


@dataclass
class CreditLedgerEntry:
    id: str
    amount: float
    type: str
    description: str
    created_at: str

    @classmethod
    def _from_dict(cls, d: dict) -> "CreditLedgerEntry":
        return cls(
            id=d["id"],
            amount=d["amount"],
            type=d["type"],
            description=d["description"],
            created_at=d["createdAt"],
        )


# ── Partner clients (0.3.0) ──────────────────────────────────────────────────

@dataclass
class PartnerClient:
    """A partner's client, as returned in the partner clients report."""
    id: str
    name: str
    created_at: str
    used_this_month: int = 0
    sent: int = 0
    delivered: int = 0
    failed: int = 0
    cost: float = 0.0
    keys: int = 0
    senders: int = 0
    contact_name: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    monthly_sms_limit: Optional[int] = None
    last_sent_at: Optional[str] = None
    verifications_sent: int = 0
    suspended_at: Optional[str] = None
    uses_allocation: bool = False
    allocation_balance: Optional[int] = None
    resale_price_per_sms: Optional[float] = None

    @classmethod
    def _from_dict(cls, d: dict) -> "PartnerClient":
        return cls(
            id=d["id"],
            name=d["name"],
            created_at=d.get("createdAt", ""),
            used_this_month=d.get("usedThisMonth", 0),
            sent=d.get("sent", 0),
            delivered=d.get("delivered", 0),
            failed=d.get("failed", 0),
            cost=d.get("cost", 0.0),
            keys=d.get("keys", 0),
            senders=d.get("senders", 0),
            contact_name=d.get("contactName"),
            contact_email=d.get("contactEmail"),
            contact_phone=d.get("contactPhone"),
            monthly_sms_limit=d.get("monthlySmsLimit"),
            last_sent_at=d.get("lastSentAt"),
            verifications_sent=d.get("verificationsSent", 0),
            suspended_at=d.get("suspendedAt"),
            uses_allocation=d.get("usesAllocation", False),
            allocation_balance=d.get("allocationBalance"),
            resale_price_per_sms=d.get("resalePricePerSms"),
        )


@dataclass
class PartnerClientsTotals:
    clients: int = 0
    sent: int = 0
    delivered: int = 0
    failed: int = 0
    cost: float = 0.0
    at_limit: int = 0

    @classmethod
    def _from_dict(cls, d: dict) -> "PartnerClientsTotals":
        return cls(
            clients=d.get("clients", 0),
            sent=d.get("sent", 0),
            delivered=d.get("delivered", 0),
            failed=d.get("failed", 0),
            cost=d.get("cost", 0.0),
            at_limit=d.get("atLimit", 0),
        )


@dataclass
class PartnerClientsReport:
    from_date: str
    to_date: str
    totals: PartnerClientsTotals
    items: List[PartnerClient]

    @classmethod
    def _from_dict(cls, d: dict) -> "PartnerClientsReport":
        return cls(
            from_date=d.get("from", ""),
            to_date=d.get("to", ""),
            totals=PartnerClientsTotals._from_dict(d.get("totals") or {}),
            items=[PartnerClient._from_dict(i) for i in d.get("items", [])],
        )


@dataclass
class PartnerClientKey:
    id: str
    name: str
    key: str
    permission: str
    is_active: bool
    created_at: str
    last_used_at: Optional[str] = None

    @classmethod
    def _from_dict(cls, d: dict) -> "PartnerClientKey":
        return cls(
            id=d["id"],
            name=d.get("name", ""),
            key=d.get("key", ""),
            permission=d.get("permission", ""),
            is_active=d.get("isActive", False),
            created_at=d.get("createdAt", ""),
            last_used_at=d.get("lastUsedAt"),
        )


@dataclass
class PartnerClientSender:
    id: str
    sender_id: str
    status: str
    is_default: bool = False

    @classmethod
    def _from_dict(cls, d: dict) -> "PartnerClientSender":
        return cls(
            id=d["id"],
            sender_id=d.get("senderId", ""),
            status=d.get("status", ""),
            is_default=d.get("isDefault", False),
        )


@dataclass
class PartnerClientMonth:
    period: str
    sent: int = 0
    delivered: int = 0
    failed: int = 0
    cost: float = 0.0
    amount_kz: Optional[float] = None
    verifications_sent: int = 0
    resale_amount_kz: Optional[float] = None
    margin_kz: Optional[float] = None

    @classmethod
    def _from_dict(cls, d: dict) -> "PartnerClientMonth":
        return cls(
            period=d.get("period", ""),
            sent=d.get("sent", 0),
            delivered=d.get("delivered", 0),
            failed=d.get("failed", 0),
            cost=d.get("cost", 0.0),
            amount_kz=d.get("amountKz"),
            verifications_sent=d.get("verificationsSent", 0),
            resale_amount_kz=d.get("resaleAmountKz"),
            margin_kz=d.get("marginKz"),
        )


@dataclass
class PartnerClientAllocation:
    id: str
    amount: int
    created_at: str
    note: Optional[str] = None

    @classmethod
    def _from_dict(cls, d: dict) -> "PartnerClientAllocation":
        return cls(
            id=d["id"],
            amount=d.get("amount", 0),
            created_at=d.get("createdAt", ""),
            note=d.get("note"),
        )


@dataclass
class PartnerClientDetail:
    id: str
    name: str
    created_at: str
    used_this_month: int = 0
    contact_name: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    notes: Optional[str] = None
    monthly_sms_limit: Optional[int] = None
    last_sent_at: Optional[str] = None
    unit_price_kz: Optional[float] = None
    keys: List[PartnerClientKey] = field(default_factory=list)
    senders: List[PartnerClientSender] = field(default_factory=list)
    months: List[PartnerClientMonth] = field(default_factory=list)
    suspended_at: Optional[str] = None
    suspended_reason: Optional[str] = None
    resale_price_per_sms: Optional[float] = None
    uses_allocation: bool = False
    allocated_total: Optional[int] = None
    allocation_balance: Optional[int] = None
    allocations: List[PartnerClientAllocation] = field(default_factory=list)
    notify_contact: bool = False
    portal_token: Optional[str] = None

    @classmethod
    def _from_dict(cls, d: dict) -> "PartnerClientDetail":
        return cls(
            id=d["id"],
            name=d["name"],
            created_at=d.get("createdAt", ""),
            used_this_month=d.get("usedThisMonth", 0),
            contact_name=d.get("contactName"),
            contact_email=d.get("contactEmail"),
            contact_phone=d.get("contactPhone"),
            notes=d.get("notes"),
            monthly_sms_limit=d.get("monthlySmsLimit"),
            last_sent_at=d.get("lastSentAt"),
            unit_price_kz=d.get("unitPriceKz"),
            keys=[PartnerClientKey._from_dict(k) for k in d.get("keys") or []],
            senders=[PartnerClientSender._from_dict(s) for s in d.get("senders") or []],
            months=[PartnerClientMonth._from_dict(m) for m in d.get("months") or []],
            suspended_at=d.get("suspendedAt"),
            suspended_reason=d.get("suspendedReason"),
            resale_price_per_sms=d.get("resalePricePerSms"),
            uses_allocation=d.get("usesAllocation", False),
            allocated_total=d.get("allocatedTotal"),
            allocation_balance=d.get("allocationBalance"),
            allocations=[PartnerClientAllocation._from_dict(a) for a in d.get("allocations") or []],
            notify_contact=d.get("notifyContact", False),
            portal_token=d.get("portalToken"),
        )


@dataclass
class CreatedClientKey:
    """A newly created client API key. ``key`` is only returned once — store it."""
    id: str
    name: str
    key: str

    @classmethod
    def _from_dict(cls, d: dict) -> "CreatedClientKey":
        return cls(id=d["id"], name=d.get("name", ""), key=d["key"])


@dataclass
class PartnerClientImportError:
    line: int
    message: str

    @classmethod
    def _from_dict(cls, d: dict) -> "PartnerClientImportError":
        return cls(line=d.get("line", 0), message=d.get("message", ""))


@dataclass
class PartnerClientImportResult:
    created: int
    skipped: int
    errors: List[PartnerClientImportError] = field(default_factory=list)

    @classmethod
    def _from_dict(cls, d: dict) -> "PartnerClientImportResult":
        return cls(
            created=d.get("created", 0),
            skipped=d.get("skipped", 0),
            errors=[PartnerClientImportError._from_dict(e) for e in d.get("errors") or []],
        )


@dataclass
class StatementDay:
    date: str
    sms: int = 0
    verifications_sent: int = 0

    @classmethod
    def _from_dict(cls, d: dict) -> "StatementDay":
        return cls(date=d.get("date", ""), sms=d.get("sms", 0), verifications_sent=d.get("verificationsSent", 0))


@dataclass
class StatementSender:
    sender_id: str
    sms: int = 0

    @classmethod
    def _from_dict(cls, d: dict) -> "StatementSender":
        return cls(sender_id=d.get("senderId", ""), sms=d.get("sms", 0))


@dataclass
class PartnerClientStatement:
    partner_name: str
    client_id: str
    client_name: str
    period: str
    sent: int = 0
    delivered: int = 0
    failed: int = 0
    verifications_sent: int = 0
    billable: int = 0
    partner_logo_url: Optional[str] = None
    contact_name: Optional[str] = None
    contact_email: Optional[str] = None
    resale_price_per_sms: Optional[float] = None
    resale_amount_kz: Optional[float] = None
    days: List[StatementDay] = field(default_factory=list)
    senders: List[StatementSender] = field(default_factory=list)

    @classmethod
    def _from_dict(cls, d: dict) -> "PartnerClientStatement":
        return cls(
            partner_name=d.get("partnerName", ""),
            client_id=d.get("clientId", ""),
            client_name=d.get("clientName", ""),
            period=d.get("period", ""),
            sent=d.get("sent", 0),
            delivered=d.get("delivered", 0),
            failed=d.get("failed", 0),
            verifications_sent=d.get("verificationsSent", 0),
            billable=d.get("billable", 0),
            partner_logo_url=d.get("partnerLogoUrl"),
            contact_name=d.get("contactName"),
            contact_email=d.get("contactEmail"),
            resale_price_per_sms=d.get("resalePricePerSms"),
            resale_amount_kz=d.get("resaleAmountKz"),
            days=[StatementDay._from_dict(x) for x in d.get("days") or []],
            senders=[StatementSender._from_dict(x) for x in d.get("senders") or []],
        )


# ── Webhook events (0.3.0) ───────────────────────────────────────────────────

class WebhookEventType:
    """Webhook event type names accepted by ``webhooks.create(event_type=...)``
    and sent as ``event`` in delivered payloads."""
    SMS_SENT = "SmsSent"
    SMS_DELIVERED = "SmsDelivered"
    SMS_FAILED = "SmsFailed"
    CONTACT_CREATED = "ContactCreated"
    CONTACT_UPDATED = "ContactUpdated"
    CONTACT_DELETED = "ContactDeleted"
    CAMPAIGN_CREATED = "CampaignCreated"
    CAMPAIGN_UPDATED = "CampaignUpdated"
    CAMPAIGN_DELETED = "CampaignDeleted"
    INBOUND_MESSAGE = "InboundMessage"
    DELIVERY_RECEIPT = "DeliveryReceipt"
    OPT_OUT = "OptOut"
    LOW_BALANCE = "LowBalance"
    WHATSAPP_SENT = "WhatsAppSent"
    WHATSAPP_DELIVERED = "WhatsAppDelivered"
    WHATSAPP_FAILED = "WhatsAppFailed"
    WHATSAPP_READ = "WhatsAppRead"
    WHATSAPP_RECEIVED = "WhatsAppReceived"
    PARTNER_CLIENT_LIMIT_REACHED = "PartnerClientLimitReached"
    LIVE_SESSION_STARTED = "LiveSessionStarted"
    LIVE_SESSION_ENDED = "LiveSessionEnded"
    LIVE_ACTIVITY_CLOSED = "LiveActivityClosed"
    SENDER_APPROVED = "SenderApproved"
    SENDER_REJECTED = "SenderRejected"


@dataclass
class WebhookEvent:
    """Envelope of a delivered webhook: ``{"event", "timestamp", "data"}``.

    ``partner_client_id`` is set only when the event belongs to a partner client
    (SMS events of a partner client and ``PartnerClientLimitReached``).
    """
    event: str
    timestamp: str
    data: Dict[str, Any] = field(default_factory=dict)
    partner_client_id: Optional[str] = None

    @classmethod
    def _from_dict(cls, d: dict) -> "WebhookEvent":
        data = d.get("data") or {}
        return cls(
            event=d.get("event", ""),
            timestamp=d.get("timestamp", ""),
            data=data,
            partner_client_id=data.get("partnerClientId") if isinstance(data, dict) else None,
        )


@dataclass
class PartnerClientLimitReachedEvent:
    """``data`` of a ``PartnerClientLimitReached`` webhook.

    ``reason`` is ``"monthly_limit"`` or ``"allocation_exhausted"``; ``used`` and
    ``limit`` are ``None`` when the allocation was exhausted.
    """
    partner_client_id: str
    name: str
    reason: str
    period: str
    used: Optional[int] = None
    limit: Optional[int] = None

    @classmethod
    def _from_dict(cls, d: dict) -> "PartnerClientLimitReachedEvent":
        return cls(
            partner_client_id=str(d.get("partnerClientId", "")),
            name=d.get("name", ""),
            reason=d.get("reason", ""),
            period=d.get("period", ""),
            used=d.get("used"),
            limit=d.get("limit"),
        )



# ── Sender IDs (0.5.0) ───────────────────────────────────────────────────────

class SenderStatus:
    """Values of ``Sender.status``."""
    PENDING = "Pending"
    APPROVED = "Approved"
    REJECTED = "Rejected"


@dataclass
class Sender:
    """An SMS Sender ID request of the account (``GET /sms/senders``).

    ``status`` is ``"Pending"``, ``"Approved"`` or ``"Rejected"`` (see ``SenderStatus``);
    ``rejection_reason`` and ``reviewed_at`` are set once an admin reviews it.
    """
    id: str
    sender_id: str
    status: str
    is_default: bool = False
    created_at: str = ""
    description: Optional[str] = None
    partner_client_id: Optional[str] = None
    partner_client_name: Optional[str] = None
    rejection_reason: Optional[str] = None
    reviewed_at: Optional[str] = None

    @classmethod
    def _from_dict(cls, d: dict) -> "Sender":
        return cls(
            id=str(d["id"]),
            sender_id=d.get("senderId", ""),
            status=d.get("status", ""),
            is_default=d.get("isDefault", False),
            created_at=d.get("createdAt", ""),
            description=d.get("description"),
            partner_client_id=d.get("partnerClientId"),
            partner_client_name=d.get("partnerClientName"),
            rejection_reason=d.get("rejectionReason"),
            reviewed_at=d.get("reviewedAt"),
        )


@dataclass
class SenderDocument:
    """A supporting document attached to a Sender ID request (PDF/PNG/JPEG)."""
    id: str
    file_name: str
    content_type: str
    size: int = 0
    uploaded_at: str = ""

    @classmethod
    def _from_dict(cls, d: dict) -> "SenderDocument":
        return cls(
            id=str(d["id"]),
            file_name=d.get("fileName", ""),
            content_type=d.get("contentType", ""),
            size=d.get("size", 0),
            uploaded_at=d.get("uploadedAt", ""),
        )


@dataclass
class SenderReviewedEvent:
    """``data`` of a ``SenderApproved`` / ``SenderRejected`` webhook.

    ``rejection_reason`` is only set on rejections; ``partner_client_id`` only when
    the sender belongs to a partner client.
    """
    id: str
    sender_id: str
    status: str
    rejection_reason: Optional[str] = None
    partner_client_id: Optional[str] = None
    reviewed_at: Optional[str] = None

    @classmethod
    def _from_dict(cls, d: dict) -> "SenderReviewedEvent":
        return cls(
            id=str(d.get("id", "")),
            sender_id=d.get("senderId", ""),
            status=d.get("status", ""),
            rejection_reason=d.get("rejectionReason"),
            partner_client_id=d.get("partnerClientId"),
            reviewed_at=d.get("reviewedAt"),
        )


# ── Live interactions ────────────────────────────────────────────────────────

class LiveActivityType:
    """Activity types accepted by ``live.create_activity(type=...)``."""
    POLL = "Poll"
    VOTE = "Vote"
    WORD_CLOUD = "WordCloud"
    QNA = "QnA"
    QUIZ = "Quiz"


@dataclass
class LiveSessionListItem:
    id: str
    title: str
    code: str
    status: str
    created_at: str
    keyword: Optional[str] = None
    channels: List[str] = field(default_factory=list)
    activities: int = 0
    participants: int = 0
    started_at: Optional[str] = None
    ended_at: Optional[str] = None

    @classmethod
    def _from_dict(cls, d: dict) -> "LiveSessionListItem":
        return cls(
            id=d["id"],
            title=d.get("title", ""),
            code=d.get("code", ""),
            status=d.get("status", ""),
            created_at=d.get("createdAt", ""),
            keyword=d.get("keyword"),
            channels=list(d.get("channels") or []),
            activities=d.get("activities", 0),
            participants=d.get("participants", 0),
            started_at=d.get("startedAt"),
            ended_at=d.get("endedAt"),
        )


@dataclass
class LiveOption:
    id: str
    key: str
    label: str
    order: int = 0
    is_correct: bool = False

    @classmethod
    def _from_dict(cls, d: dict) -> "LiveOption":
        return cls(
            id=d["id"],
            key=d.get("key", ""),
            label=d.get("label", ""),
            order=d.get("order", 0),
            is_correct=d.get("isCorrect", False),
        )


@dataclass
class LiveActivity:
    id: str
    type: str
    title: str
    status: str
    order: int = 0
    allow_multiple: bool = False
    max_choices: int = 1
    allow_change: bool = False
    channels: List[str] = field(default_factory=list)
    opened_at: Optional[str] = None
    closed_at: Optional[str] = None
    options: List[LiveOption] = field(default_factory=list)

    @classmethod
    def _from_dict(cls, d: dict) -> "LiveActivity":
        return cls(
            id=d["id"],
            type=d.get("type", ""),
            title=d.get("title", ""),
            status=d.get("status", ""),
            order=d.get("order", 0),
            allow_multiple=d.get("allowMultiple", False),
            max_choices=d.get("maxChoices", 1),
            allow_change=d.get("allowChange", False),
            channels=list(d.get("channels") or []),
            opened_at=d.get("openedAt"),
            closed_at=d.get("closedAt"),
            options=[LiveOption._from_dict(o) for o in d.get("options") or []],
        )


@dataclass
class LiveSession:
    """A live session. Participants join at ``https://castbrick.co/e/{code}``; the presenter
    screen is ``https://castbrick.co/present/{presenter_token}`` (treat the token like a secret)."""
    id: str
    title: str
    code: str
    presenter_token: str
    status: str
    created_at: str
    keyword: Optional[str] = None
    short_code: str = ""
    channels: List[str] = field(default_factory=list)
    current_activity_id: Optional[str] = None
    show_results_to_audience: bool = True
    started_at: Optional[str] = None
    ended_at: Optional[str] = None
    participants: int = 0
    responses: int = 0
    activities: List[LiveActivity] = field(default_factory=list)

    @classmethod
    def _from_dict(cls, d: dict) -> "LiveSession":
        return cls(
            id=d["id"],
            title=d.get("title", ""),
            code=d.get("code", ""),
            presenter_token=d.get("presenterToken", ""),
            status=d.get("status", ""),
            created_at=d.get("createdAt", ""),
            keyword=d.get("keyword"),
            short_code=d.get("shortCode", ""),
            channels=list(d.get("channels") or []),
            current_activity_id=d.get("currentActivityId"),
            show_results_to_audience=d.get("showResultsToAudience", True),
            started_at=d.get("startedAt"),
            ended_at=d.get("endedAt"),
            participants=d.get("participants", 0),
            responses=d.get("responses", 0),
            activities=[LiveActivity._from_dict(a) for a in d.get("activities") or []],
        )


@dataclass
class LiveOptionResult:
    id: str
    key: str
    label: str
    count: int = 0
    percent: float = 0.0
    is_correct: bool = False

    @classmethod
    def _from_dict(cls, d: dict) -> "LiveOptionResult":
        return cls(
            id=d["id"],
            key=d.get("key", ""),
            label=d.get("label", ""),
            count=d.get("count", 0),
            percent=d.get("percent", 0.0),
            is_correct=d.get("isCorrect", False),
        )


@dataclass
class LiveWordResult:
    text: str
    count: int = 0

    @classmethod
    def _from_dict(cls, d: dict) -> "LiveWordResult":
        return cls(text=d.get("text", ""), count=d.get("count", 0))


@dataclass
class LiveTextResult:
    """A text answer (Q&A question or word). ``id`` is the response ID used for moderation;
    ``status`` is ``Accepted``, ``PendingModeration``, ``Approved`` or ``Rejected``."""
    id: str
    text: str
    status: str
    channel: str = ""
    created_at: str = ""

    @classmethod
    def _from_dict(cls, d: dict) -> "LiveTextResult":
        return cls(
            id=d["id"],
            text=d.get("text", ""),
            status=d.get("status", ""),
            channel=d.get("channel", ""),
            created_at=d.get("createdAt", ""),
        )


@dataclass
class LiveActivityResults:
    id: str
    type: str
    title: str
    status: str
    participants: int = 0
    responses: int = 0
    options: List[LiveOptionResult] = field(default_factory=list)
    words: List[LiveWordResult] = field(default_factory=list)
    texts: List[LiveTextResult] = field(default_factory=list)

    @classmethod
    def _from_dict(cls, d: dict) -> "LiveActivityResults":
        return cls(
            id=d["id"],
            type=d.get("type", ""),
            title=d.get("title", ""),
            status=d.get("status", ""),
            participants=d.get("participants", 0),
            responses=d.get("responses", 0),
            options=[LiveOptionResult._from_dict(o) for o in d.get("options") or []],
            words=[LiveWordResult._from_dict(w) for w in d.get("words") or []],
            texts=[LiveTextResult._from_dict(t) for t in d.get("texts") or []],
        )


@dataclass
class LiveLeaderboardEntry:
    rank: int
    name: str
    correct: int = 0
    answered: int = 0

    @classmethod
    def _from_dict(cls, d: dict) -> "LiveLeaderboardEntry":
        return cls(rank=d.get("rank", 0), name=d.get("name", ""), correct=d.get("correct", 0),
                   answered=d.get("answered", 0))


@dataclass
class LiveSessionResults:
    """Aggregated results. ``leaderboard`` is ``None`` unless the session has quiz activities."""
    session_id: str
    status: str
    current_activity_id: Optional[str] = None
    participants: int = 0
    activities: List[LiveActivityResults] = field(default_factory=list)
    leaderboard: Optional[List[LiveLeaderboardEntry]] = None

    @classmethod
    def _from_dict(cls, d: dict) -> "LiveSessionResults":
        lb = d.get("leaderboard")
        return cls(
            session_id=d.get("sessionId", ""),
            status=d.get("status", ""),
            current_activity_id=d.get("currentActivityId"),
            participants=d.get("participants", 0),
            activities=[LiveActivityResults._from_dict(a) for a in d.get("activities") or []],
            leaderboard=[LiveLeaderboardEntry._from_dict(e) for e in lb] if lb is not None else None,
        )
