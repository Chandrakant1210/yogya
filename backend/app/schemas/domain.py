from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class StrictRequest(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )


class WorkerCreate(StrictRequest):
    external_reference: str = Field(
        min_length=6,
        max_length=100,
        pattern=r"^DEMO-[A-Za-z0-9_-]+$"
    )

    preferred_language: str = Field(
        default="en",
        min_length=2,
        max_length=20
    )


class WorkerRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    external_reference: str
    preferred_language: str
    created_at: datetime


class AssessmentCreate(StrictRequest):
    worker_id: UUID
    trade_package_id: UUID


class AssessmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    worker_id: UUID
    trade_package_id: UUID
    status: str
    certification_issued: bool
    created_at: datetime


class EvidenceCreate(StrictRequest):
    client_evidence_id: UUID

    requirement_id: str = Field(
        min_length=1,
        max_length=100
    )

    media_type: str = Field(
        min_length=1,
        max_length=100
    )

    sha256: str = Field(
        pattern=r"^[0-9a-f]{64}$"
    )

    size_bytes: int = Field(
        ge=1,
        le=2147483647,
        strict=True
    )


class EvidenceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    session_id: UUID
    client_evidence_id: UUID
    requirement_id: str
    media_type: str
    sha256: str
    size_bytes: int
    status: str
    created_at: datetime


class TradeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    trade_id: str
    version: str
    display_name: str
    status: str
    approved_for_assessment: bool
    certification_enabled: bool


class TradeDetail(TradeRead):
    configuration: dict


class AuditRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    session_id: UUID | None
    event_type: str
    actor_reference: str
    payload: dict
    created_at: datetime
