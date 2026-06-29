from datetime import datetime
from decimal import Decimal
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import TIMESTAMP, Column, Index, Numeric, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.sql import func, text
from sqlmodel import Field, SQLModel

from app.models.enums import FirmType, RecordStatus


class Firm(SQLModel, table=True):
    __tablename__ = "firm"
    __table_args__ = (
        Index("idx_firm_name", "name"),
        Index("idx_firm_type", "firm_type"),
    )

    id: Optional[UUID] = Field(
        default=None,
        sa_column=Column(PGUUID(as_uuid=True), server_default=text("gen_random_uuid()"), primary_key=True),
    )
    name: str = Field(max_length=255)
    legal_name: Optional[str] = Field(default=None, max_length=255)
    firm_type: Optional[FirmType] = Field(default=None, sa_column=Column(String(50)))
    crd_number: Optional[str] = Field(default=None, max_length=50)
    email: Optional[str] = Field(default=None, max_length=255)
    phone: Optional[str] = Field(default=None, max_length=50)
    website: Optional[str] = Field(default=None, max_length=255)
    address: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    aum: Optional[Decimal] = Field(default=None, sa_column=Column(Numeric(19, 4)))
    status: Optional[RecordStatus] = Field(
        default=RecordStatus.active,
        sa_column=Column(String(20), server_default=RecordStatus.active.value),
    )
    external_ids: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    created_at: Optional[datetime] = Field(
        default=None,
        sa_column=Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False),
    )
    updated_at: Optional[datetime] = Field(
        default=None,
        sa_column=Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now()),
    )
    custom_attributes: Optional[Any] = Field(default=None, sa_column=Column(JSONB))


# ---------------------------------------------------------------------------
# API schemas
# ---------------------------------------------------------------------------

class FirmCreate(SQLModel):
    name: str
    legal_name: Optional[str] = None
    firm_type: Optional[FirmType] = None
    crd_number: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    address: Optional[Any] = None
    aum: Optional[Decimal] = None
    status: Optional[RecordStatus] = RecordStatus.active
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None


class FirmUpdate(SQLModel):
    name: Optional[str] = None
    legal_name: Optional[str] = None
    firm_type: Optional[FirmType] = None
    crd_number: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    address: Optional[Any] = None
    aum: Optional[Decimal] = None
    status: Optional[RecordStatus] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None


class FirmRead(SQLModel):
    id: UUID
    name: str
    legal_name: Optional[str] = None
    firm_type: Optional[FirmType] = None
    crd_number: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    address: Optional[Any] = None
    aum: Optional[Decimal] = None
    status: Optional[RecordStatus] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
