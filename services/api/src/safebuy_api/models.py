"""Database tables. Explained in docs/data-model.md; change them through a migration."""

import uuid
from datetime import datetime
from decimal import Decimal
from enum import StrEnum

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Identity,
    Index,
    MetaData,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from safebuy_api.orders.machine import ActorRole, OrderAction, OrderStatus
from safebuy_api.payments.provider import PaymentStatus


class UserRole(StrEnum):
    MEMBER = "member"  # can both buy and sell
    ADMIN = "admin"


class VendorStatus(StrEnum):
    UNCLAIMED = "unclaimed"
    CLAIMED = "claimed"
    VERIFIED = "verified"
    SUSPENDED = "suspended"


class Platform(StrEnum):
    INSTAGRAM = "instagram"
    FACEBOOK = "facebook"
    WHATSAPP = "whatsapp"


class ReportKind(StrEnum):
    NOT_RECEIVED = "not_received"
    WRONG_ITEM = "wrong_item"
    OTHER = "other"


class ReportStatus(StrEnum):
    PENDING = "pending"
    PUBLISHED = "published"
    REJECTED = "rejected"


class MediaPurpose(StrEnum):
    LISTING = "listing"
    DELIVERY = "delivery"
    EVIDENCE = "evidence"


class MatchStatus(StrEnum):
    NOT_EVALUATED = "not_evaluated"
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"


class DisputeKind(StrEnum):
    NOT_RECEIVED = "not_received"
    WRONG_ITEM = "wrong_item"


class DisputeOutcome(StrEnum):
    RELEASE = "release"
    REFUND = "refund"


def _enum(kind: type[StrEnum], name: str) -> Enum:
    """Store the value as text with a CHECK, so adding a value is an ordinary migration."""
    return Enum(
        kind,
        name=name,
        native_enum=False,
        create_constraint=True,
        length=32,
        values_callable=lambda members: [member.value for member in members],
    )


class Base(DeclarativeBase):
    metadata = MetaData(
        naming_convention={
            "ix": "ix_%(table_name)s_%(column_0_N_name)s",
            "uq": "uq_%(table_name)s_%(column_0_N_name)s",
            "ck": "ck_%(table_name)s_%(constraint_name)s",
            "fk": "fk_%(table_name)s_%(column_0_name)s",
            "pk": "pk_%(table_name)s",
        }
    )
    type_annotation_map = {  # noqa: RUF012 - SQLAlchemy reads this as a plain class attribute
        datetime: DateTime(timezone=True),
        int: BigInteger(),
        str: Text(),
    }


def _pk() -> Mapped[uuid.UUID]:
    return mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))


def _now() -> Mapped[datetime]:
    return mapped_column(server_default=func.now())


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = _pk()
    phone_e164: Mapped[str] = mapped_column(String(16), unique=True)
    email: Mapped[str | None] = mapped_column(String(254), unique=True)
    display_name: Mapped[str] = mapped_column(String(80))
    role: Mapped[UserRole] = mapped_column(_enum(UserRole, "role"), server_default="member")
    created_at: Mapped[datetime] = _now()


class Vendor(Base):
    __tablename__ = "vendors"

    id: Mapped[uuid.UUID] = _pk()
    # Empty until the vendor claims the profile that a buyer's lookup or report created.
    owner_user_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"), index=True)
    display_name: Mapped[str] = mapped_column(String(120))
    status: Mapped[VendorStatus] = mapped_column(
        _enum(VendorStatus, "status"), server_default="unclaimed"
    )
    created_at: Mapped[datetime] = _now()


class VendorHandle(Base):
    __tablename__ = "vendor_handles"
    __table_args__ = (UniqueConstraint("platform", "normalized_handle"),)

    id: Mapped[uuid.UUID] = _pk()
    vendor_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("vendors.id"), index=True)
    platform: Mapped[Platform] = mapped_column(_enum(Platform, "platform"))
    handle: Mapped[str] = mapped_column(String(120))
    # Lower case, no @ or link prefix; E.164 for WhatsApp. This is what lookups match on.
    normalized_handle: Mapped[str] = mapped_column(String(120))
    # Set once the vendor proves control of the account.
    confirmed_at: Mapped[datetime | None]
    created_at: Mapped[datetime] = _now()


class ScamReport(Base):
    __tablename__ = "scam_reports"
    __table_args__ = (Index(None, "vendor_id", "status"),)

    id: Mapped[uuid.UUID] = _pk()
    vendor_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("vendors.id"))
    reporter_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), index=True)
    kind: Mapped[ReportKind] = mapped_column(_enum(ReportKind, "kind"))
    description: Mapped[str]
    # Nothing is public until a moderator publishes it.
    status: Mapped[ReportStatus] = mapped_column(
        _enum(ReportStatus, "status"), server_default="pending"
    )
    moderated_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    moderated_at: Mapped[datetime | None]
    created_at: Mapped[datetime] = _now()


class ListingSnapshot(Base):
    """What the vendor promised. Never edited: a changed listing is a new snapshot."""

    __tablename__ = "listing_snapshots"
    __table_args__ = (CheckConstraint("price_minor > 0", name="price_positive"),)

    id: Mapped[uuid.UUID] = _pk()
    vendor_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("vendors.id"), index=True)
    created_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    source_url: Mapped[str | None]
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str]
    price_minor: Mapped[int]
    currency: Mapped[str] = mapped_column(String(3), server_default="GHS")
    content_sha256: Mapped[str] = mapped_column(String(64))
    captured_at: Mapped[datetime] = _now()


class Order(Base):
    __tablename__ = "orders"
    __table_args__ = (
        CheckConstraint("amount_minor > 0", name="amount_positive"),
        CheckConstraint("created_by_role IN ('buyer', 'vendor')", name="created_by_party"),
        Index(None, "status", "offer_expires_at"),
        Index(None, "status", "inspection_ends_at"),
    )

    id: Mapped[uuid.UUID] = _pk()
    # Random code in the shareable SafeBuy link. Never derived from the ID.
    public_code: Mapped[str] = mapped_column(String(32), unique=True)
    vendor_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("vendors.id"), index=True)
    # Empty while a vendor's link waits for a buyer to accept.
    buyer_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"), index=True)
    snapshot_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("listing_snapshots.id"))
    created_by_role: Mapped[ActorRole] = mapped_column(_enum(ActorRole, "created_by_role"))
    status: Mapped[OrderStatus] = mapped_column(
        _enum(OrderStatus, "status"), server_default="draft"
    )
    amount_minor: Mapped[int]
    currency: Mapped[str] = mapped_column(String(3), server_default="GHS")
    offer_expires_at: Mapped[datetime | None]
    delivery_due_at: Mapped[datetime | None]
    inspection_ends_at: Mapped[datetime | None]
    created_at: Mapped[datetime] = _now()
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(), onupdate=func.now())


class OrderEvent(Base):
    """Append-only history. A database trigger rejects updates and deletes."""

    __tablename__ = "order_events"

    id: Mapped[int] = mapped_column(Identity(always=True), primary_key=True)
    order_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("orders.id"), index=True)
    action: Mapped[OrderAction] = mapped_column(_enum(OrderAction, "action"))
    from_status: Mapped[OrderStatus] = mapped_column(_enum(OrderStatus, "from_status"))
    to_status: Mapped[OrderStatus] = mapped_column(_enum(OrderStatus, "to_status"))
    actor_role: Mapped[ActorRole] = mapped_column(_enum(ActorRole, "actor_role"))
    # Empty when the system acted.
    actor_user_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    reason: Mapped[str | None]
    occurred_at: Mapped[datetime]


class PaymentRecord(Base):
    __tablename__ = "payments"
    __table_args__ = (
        UniqueConstraint("provider", "provider_reference"),
        CheckConstraint("amount_minor > 0", name="amount_positive"),
    )

    id: Mapped[uuid.UUID] = _pk()
    order_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("orders.id"), unique=True)
    provider: Mapped[str] = mapped_column(String(32))
    provider_reference: Mapped[str] = mapped_column(String(120))
    status: Mapped[PaymentStatus] = mapped_column(_enum(PaymentStatus, "status"))
    amount_minor: Mapped[int]
    currency: Mapped[str] = mapped_column(String(3), server_default="GHS")
    created_at: Mapped[datetime] = _now()
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(), onupdate=func.now())


class Delivery(Base):
    __tablename__ = "deliveries"
    __table_args__ = (CheckConstraint("match_score BETWEEN 0 AND 1", name="match_score_range"),)

    id: Mapped[uuid.UUID] = _pk()
    order_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("orders.id"), unique=True)
    dispatched_at: Mapped[datetime]
    delivered_at: Mapped[datetime | None]
    match_status: Mapped[MatchStatus] = mapped_column(
        _enum(MatchStatus, "match_status"), server_default="not_evaluated"
    )
    match_score: Mapped[Decimal | None] = mapped_column(Numeric(4, 3))


class Media(Base):
    """An uploaded image. The file is in object storage; this row says what it belongs to."""

    __tablename__ = "media"

    id: Mapped[uuid.UUID] = _pk()
    uploaded_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), index=True)
    purpose: Mapped[MediaPurpose] = mapped_column(_enum(MediaPurpose, "purpose"))
    snapshot_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("listing_snapshots.id"), index=True
    )
    delivery_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("deliveries.id"), index=True)
    storage_key: Mapped[str] = mapped_column(String(255), unique=True)
    content_type: Mapped[str] = mapped_column(String(100))
    size_bytes: Mapped[int]
    sha256: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[datetime] = _now()


class Dispute(Base):
    __tablename__ = "disputes"
    __table_args__ = (
        CheckConstraint(
            "(resolved_at IS NULL) = (outcome IS NULL)"
            " AND (resolved_at IS NULL) = (resolved_by IS NULL)",
            name="resolution_complete",
        ),
    )

    id: Mapped[uuid.UUID] = _pk()
    order_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("orders.id"), unique=True)
    kind: Mapped[DisputeKind] = mapped_column(_enum(DisputeKind, "kind"))
    opened_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    opened_at: Mapped[datetime] = _now()
    outcome: Mapped[DisputeOutcome | None] = mapped_column(_enum(DisputeOutcome, "outcome"))
    resolved_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    resolved_at: Mapped[datetime | None]


class DisputeEvidence(Base):
    __tablename__ = "dispute_evidence"
    __table_args__ = (
        CheckConstraint("media_id IS NOT NULL OR note IS NOT NULL", name="has_content"),
    )

    id: Mapped[uuid.UUID] = _pk()
    dispute_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("disputes.id"), index=True)
    submitted_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    media_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("media.id"))
    note: Mapped[str | None]
    created_at: Mapped[datetime] = _now()
