from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import TIMESTAMP, Column, ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.sql import func, text
from sqlmodel import Field, SQLModel

from app.models.enums import RecordStatus


class Advisor(SQLModel, table=True):
    __tablename__ = "advisor"
    __table_args__ = (
        Index("idx_advisor_firm", "firm_id"),
        Index("idx_advisor_practice", "practice_id"),
        Index("idx_advisor_name", "last_name", "first_name"),
    )

    id: Optional[UUID] = Field(
        default=None,
        sa_column=Column(PGUUID(as_uuid=True), server_default=text("gen_random_uuid()"), primary_key=True),
    )
    firm_id: UUID = Field(
        sa_column=Column(
            PGUUID(as_uuid=True),
            ForeignKey("firm.id", ondelete="CASCADE"),
            nullable=False,
        )
    )
    practice_id: Optional[UUID] = Field(
        default=None,
        sa_column=Column(
            PGUUID(as_uuid=True),
            ForeignKey("practice.id", ondelete="SET NULL"),
            nullable=True,
        ),
    )
    first_name: str = Field(max_length=100)
    last_name: str = Field(max_length=100)
    email: Optional[str] = Field(default=None, max_length=255)
    phone: Optional[str] = Field(default=None, max_length=50)
    title: Optional[str] = Field(default=None, max_length=150)
    crd_number: Optional[str] = Field(default=None, max_length=50)
    # Array of AdvisorSpecialty values stored as TEXT[]
    specialties: Optional[list] = Field(default=None, sa_column=Column(ARRAY(Text())))
    bio: Optional[str] = Field(default=None, sa_column=Column(Text))
    status: Optional[RecordStatus] = Field(
        default=RecordStatus.active,
        sa_column=Column(String(20), server_default=RecordStatus.active.value),
    )
    created_at: Optional[datetime] = Field(
        default=None,
        sa_column=Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False),
    )
    updated_at: Optional[datetime] = Field(
        default=None,
        sa_column=Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now()),
    )
    custom_attributes: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    password_hash: Optional[str] = Field(default=None, sa_column=Column(String(255)))


# ---------------------------------------------------------------------------
# API schemas
# ---------------------------------------------------------------------------

class AdvisorCreate(SQLModel):
    first_name: str
    last_name: str
    firm_id: Optional[UUID] = None
    password: str = ""  # required for login; hashed before storage; defaults to empty for backward compat
    practice_id: Optional[UUID] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    title: Optional[str] = None
    crd_number: Optional[str] = None
    specialties: Optional[list] = None
    bio: Optional[str] = None
    status: Optional[RecordStatus] = RecordStatus.active
    custom_attributes: Optional[Any] = None


class AdvisorUpdate(SQLModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    practice_id: Optional[UUID] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    title: Optional[str] = None
    crd_number: Optional[str] = None
    specialties: Optional[list] = None
    bio: Optional[str] = None
    status: Optional[RecordStatus] = None
    custom_attributes: Optional[Any] = None


class AdvisorRead(SQLModel):
    id: UUID
    firm_id: UUID
    first_name: str
    last_name: str
    practice_id: Optional[UUID] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    title: Optional[str] = None
    crd_number: Optional[str] = None
    specialties: Optional[list] = None
    bio: Optional[str] = None
    status: Optional[RecordStatus] = None
    custom_attributes: Optional[Any] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


# ---------------------------------------------------------------------------
# Auth schemas
# ---------------------------------------------------------------------------

class LoginRequest(SQLModel):
    email: str
    password: str


class TokenResponse(SQLModel):
    access_token: str
    token_type: str = "bearer"
    advisor: AdvisorRead
