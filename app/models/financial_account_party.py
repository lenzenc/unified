from datetime import date, datetime
from decimal import Decimal
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import TIMESTAMP, Column, ForeignKey, Index, Numeric, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.sql import func, text
from sqlmodel import Field, SQLModel

from app.models.enums import PartyRole


class FinancialAccountParty(SQLModel, table=True):
    __tablename__ = "financial_account_party"
    __table_args__ = (
        Index("idx_fap_account", "financial_account_id"),
        Index("idx_fap_client", "client_id"),
        Index("idx_fap_role", "role"),
    )

    id: Optional[UUID] = Field(
        default=None,
        sa_column=Column(PGUUID(as_uuid=True), server_default=text("gen_random_uuid()"), primary_key=True),
    )
    financial_account_id: UUID = Field(
        sa_column=Column(
            PGUUID(as_uuid=True),
            ForeignKey("financial_account.id", ondelete="CASCADE"),
            nullable=False,
        )
    )
    client_id: Optional[UUID] = Field(
        default=None,
        sa_column=Column(PGUUID(as_uuid=True), ForeignKey("client.id", ondelete="CASCADE"), nullable=True),
    )
    external_party_id: Optional[UUID] = Field(
        default=None, sa_column=Column(PGUUID(as_uuid=True), nullable=True)
    )
    role: PartyRole = Field(sa_column=Column(String(50), nullable=False))
    ownership_percentage: Optional[Decimal] = Field(default=None, sa_column=Column(Numeric(5, 2)))
    is_primary_contact: Optional[bool] = Field(default=False)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    notes: Optional[str] = Field(default=None, sa_column=Column(Text))
    firm_id: UUID = Field(sa_column=Column(PGUUID(as_uuid=True), nullable=False))
    created_at: Optional[datetime] = Field(
        default=None,
        sa_column=Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False),
    )
    updated_at: Optional[datetime] = Field(
        default=None,
        sa_column=Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now()),
    )
    created_by: Optional[UUID] = Field(default=None, sa_column=Column(PGUUID(as_uuid=True), nullable=True))
    source_system: Optional[str] = Field(default=None, max_length=100)
    custom_attributes: Optional[Any] = Field(default=None, sa_column=Column(JSONB))


class FinancialAccountPartyCreate(SQLModel):
    financial_account_id: UUID
    role: PartyRole
    firm_id: Optional[UUID] = None
    client_id: Optional[UUID] = None
    external_party_id: Optional[UUID] = None
    ownership_percentage: Optional[Decimal] = None
    is_primary_contact: Optional[bool] = False
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    notes: Optional[str] = None
    created_by: Optional[UUID] = None
    source_system: Optional[str] = None
    custom_attributes: Optional[Any] = None


class FinancialAccountPartyUpdate(SQLModel):
    role: Optional[PartyRole] = None
    client_id: Optional[UUID] = None
    external_party_id: Optional[UUID] = None
    ownership_percentage: Optional[Decimal] = None
    is_primary_contact: Optional[bool] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    notes: Optional[str] = None
    source_system: Optional[str] = None
    custom_attributes: Optional[Any] = None


class FinancialAccountPartyRead(SQLModel):
    id: UUID
    financial_account_id: UUID
    role: PartyRole
    firm_id: UUID
    client_id: Optional[UUID] = None
    external_party_id: Optional[UUID] = None
    ownership_percentage: Optional[Decimal] = None
    is_primary_contact: Optional[bool] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    notes: Optional[str] = None
    created_by: Optional[UUID] = None
    source_system: Optional[str] = None
    custom_attributes: Optional[Any] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
