from __future__ import annotations

import uuid
from datetime import date, datetime

from sqlalchemy import JSON, Boolean, CheckConstraint, Date, DateTime, Enum, ForeignKey, Numeric, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class Municipality(Base):
    __tablename__ = "municipalities"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name_pt: Mapped[str] = mapped_column(String(120), nullable=False)
    name_en: Mapped[str] = mapped_column(String(120), nullable=False)
    ine_code: Mapped[str] = mapped_column(String(10), unique=True, nullable=False)
    region: Mapped[str] = mapped_column(String(120), nullable=False)
    is_priority: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    indicator_values: Mapped[list["IndicatorValue"]] = relationship(back_populates="municipality")


class INEIndicator(Base):
    __tablename__ = "ine_indicators"

    code: Mapped[str] = mapped_column(String(16), primary_key=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    unit: Mapped[str] = mapped_column(String(32), nullable=False)
    cadence: Mapped[str] = mapped_column(String(32), nullable=False)

    values: Mapped[list["IndicatorValue"]] = relationship(back_populates="indicator")


class IndicatorValue(Base):
    __tablename__ = "indicator_values"
    __table_args__ = (
        UniqueConstraint("indicator_code", "municipality_id", "period_start", name="uq_indicator_period"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    indicator_code: Mapped[str] = mapped_column(ForeignKey("ine_indicators.code"), nullable=False)
    municipality_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("municipalities.id"), nullable=False)
    period_start: Mapped[date] = mapped_column(Date, nullable=False)
    period_end: Mapped[date | None] = mapped_column(Date, nullable=True)
    value: Mapped[float] = mapped_column(Numeric(16, 2), nullable=False)
    yoy_delta: Mapped[float | None] = mapped_column(Numeric(8, 2))
    source_release_date: Mapped[date | None] = mapped_column(Date)
    raw_payload_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    data_quality_status: Mapped[str] = mapped_column(String(32), default="verified", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    indicator: Mapped[INEIndicator] = relationship(back_populates="values")
    municipality: Mapped[Municipality] = relationship(back_populates="indicator_values")


class PublicationStatusEnum(str, Enum):
    pending = "pending"
    ingested = "ingested"
    delayed = "delayed"


class PublicationSchedule(Base):
    __tablename__ = "publication_schedule"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    indicator_code: Mapped[str] = mapped_column(ForeignKey("ine_indicators.code"), nullable=False)
    release_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default=PublicationStatusEnum.pending.value)
    notes: Mapped[str | None] = mapped_column(Text)


class Agent(Base):
    __tablename__ = "agents"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(String(256), unique=True, nullable=False)
    locale_pref: Mapped[str] = mapped_column(String(5), default="pt")
    primary_municipality_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("municipalities.id"), nullable=False)
    secondary_municipality_ids: Mapped[list[str] | None] = mapped_column(JSON)
    content_language: Mapped[str] = mapped_column(String(16), default="pt")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    is_paused: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class DigestStatusEnum(str, Enum):
    queued = "queued"
    sent = "sent"
    failed = "failed"
    skipped = "skipped"


class WeeklyDigestRun(Base):
    __tablename__ = "weekly_digest_runs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("agents.id"), nullable=False)
    reference_week: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default=DigestStatusEnum.queued.value)
    email_sent_at: Mapped[datetime | None] = mapped_column(DateTime)
    ses_message_id: Mapped[str | None] = mapped_column(String(120))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class AICopyVariant(Base):
    __tablename__ = "ai_copy_variants"
    __table_args__ = (
        UniqueConstraint("digest_run_id", "language", name="uq_digest_language"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    digest_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("weekly_digest_runs.id"), nullable=False)
    language: Mapped[str] = mapped_column(String(16), nullable=False)
    hook_text: Mapped[str] = mapped_column(Text, nullable=False)
    caption_text: Mapped[str] = mapped_column(Text, nullable=False)
    temperature_used: Mapped[float] = mapped_column(Numeric(3, 2), nullable=False)


class VisualAsset(Base):
    __tablename__ = "visual_assets"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    digest_run_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("weekly_digest_runs.id"), nullable=False)
    cloudinary_public_id: Mapped[str] = mapped_column(String(120), nullable=False)
    cdn_url: Mapped[str] = mapped_column(Text, nullable=False)
    theme_variant: Mapped[str] = mapped_column(String(16), default="pt")


class InteractionEvent(Base):
    __tablename__ = "interaction_events"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("agents.id"), nullable=False)
    digest_run_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("weekly_digest_runs.id"))
    event_type: Mapped[str] = mapped_column(String(32), nullable=False)
    metadata: Mapped[dict | None] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    __table_args__ = (CheckConstraint("event_type in ('open','click','bounce','complaint','copy_caption')", name="ck_event_type"),)
