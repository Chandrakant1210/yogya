import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    Uuid,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class TradePackage(Base):
    __tablename__ = "trade_packages"

    __table_args__ = (
        UniqueConstraint("trade_id", "version"),
        CheckConstraint(
            "certification_enabled = false",
            name="ck_trade_certification_disabled"
        ),
        CheckConstraint(
            "approved_for_assessment = false",
            name="ck_trade_assessment_disabled"
        )
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4
    )

    trade_id: Mapped[str] = mapped_column(String(100))
    version: Mapped[str] = mapped_column(String(30))
    display_name: Mapped[str] = mapped_column(String(200))

    status: Mapped[str] = mapped_column(
        String(50),
        default="draft_demo_only"
    )

    configuration: Mapped[dict] = mapped_column(JSONB)

    approved_for_assessment: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default="false"
    )

    certification_enabled: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default="false"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class Worker(Base):
    __tablename__ = "workers"

    __table_args__ = (UniqueConstraint("identity_subject", name="uq_workers_identity_subject"),)

    # Legacy demo workers remain unbound until explicitly reviewed.
    identity_subject: Mapped[str | None] = mapped_column(String(100), nullable=True)

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4
    )

    external_reference: Mapped[str] = mapped_column(
        String(100),
        unique=True
    )

    preferred_language: Mapped[str] = mapped_column(
        String(20),
        default="en"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class AssessmentSession(Base):
    __tablename__ = "assessment_sessions"

    __table_args__ = (
        CheckConstraint(
            "status IN ('draft', 'in_progress', 'submitted', 'demo_reviewed')",
            name="ck_assessment_status"
        ),
        CheckConstraint(
            "certification_issued = false",
            name="ck_session_certification_disabled"
        )
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4
    )

    worker_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("workers.id"),
        index=True
    )

    trade_package_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("trade_packages.id"),
        index=True
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="draft",
        server_default="draft"
    )

    certification_issued: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default="false"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class AssessmentAccess(Base):
    __tablename__ = "assessment_access"

    __table_args__ = (
        CheckConstraint(
            "role IN ('assessor', 'senior_assessor', 'auditor')",
            name="ck_assessment_access_role",
        ),
    )

    session_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("assessment_sessions.id", ondelete="CASCADE"),
        primary_key=True,
    )
    subject: Mapped[str] = mapped_column(String(100), primary_key=True)
    role: Mapped[str] = mapped_column(String(30), primary_key=True)


class EvidenceRecord(Base):
    __tablename__ = "evidence_records"

    __table_args__ = (
        UniqueConstraint(
            "session_id",
            "client_evidence_id"
        ),
        CheckConstraint(
            "size_bytes >= 0",
            name="ck_evidence_size"
        ),
        CheckConstraint(
            "sha256 ~ '^[0-9a-f]{64}$'",
            name="ck_evidence_sha256"
        )
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4
    )

    session_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("assessment_sessions.id"),
        index=True
    )

    client_evidence_id: Mapped[uuid.UUID] = mapped_column(Uuid)

    requirement_id: Mapped[str] = mapped_column(String(100))
    media_type: Mapped[str] = mapped_column(String(100))
    sha256: Mapped[str] = mapped_column(String(64))

    size_bytes: Mapped[int] = mapped_column(Integer)

    storage_key: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="metadata_only",
        server_default="metadata_only"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class RubricScore(Base):
    __tablename__ = "rubric_scores"

    __table_args__ = (
        UniqueConstraint(
            "session_id",
            "rubric_id",
            "assessor_reference",
            "revision"
        ),
        CheckConstraint(
            "score >= 0 AND score <= 2",
            name="ck_demo_score_range"
        ),
        CheckConstraint(
            "revision >= 0",
            name="ck_score_revision"
        ),
        CheckConstraint(
            "revision = 0 OR "
            "(justification IS NOT NULL AND length(trim(justification)) > 0)",
            name="ck_revision_justification"
        )
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4
    )

    session_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("assessment_sessions.id"),
        index=True
    )

    rubric_id: Mapped[str] = mapped_column(String(100))
    assessor_reference: Mapped[str] = mapped_column(String(100))

    score: Mapped[int] = mapped_column(Integer)

    revision: Mapped[int] = mapped_column(
        Integer,
        default=0,
        server_default="0"
    )

    justification: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class AuditEvent(Base):
    __tablename__ = "audit_events"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4
    )

    session_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("assessment_sessions.id"),
        nullable=True,
        index=True
    )

    event_type: Mapped[str] = mapped_column(String(100))
    actor_reference: Mapped[str] = mapped_column(String(100))
    payload: Mapped[dict] = mapped_column(JSONB)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )
