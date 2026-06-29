from datetime import date, datetime
from decimal import Decimal
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import TIMESTAMP, Column, ForeignKey, Index, Numeric, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.sql import func, text
from sqlmodel import Field, SQLModel

from app.models.enums import SecurityType


class Position(SQLModel, table=True):
    __tablename__ = "position"
    __table_args__ = (
        Index("idx_position_account", "financial_account_id"),
        Index("idx_position_symbol", "symbol"),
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
    external_ids: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    symbol: str = Field(max_length=20)
    cusip: Optional[str] = Field(default=None, max_length=20)
    isin: Optional[str] = Field(default=None, max_length=20)
    security_name: Optional[str] = Field(default=None, max_length=255)
    security_type: Optional[SecurityType] = Field(default=None, sa_column=Column(String(50)))
    asset_class: Optional[str] = Field(default=None, max_length=100)
    quantity: Decimal = Field(sa_column=Column(Numeric(19, 6), nullable=False))
    unit_price: Optional[Decimal] = Field(default=None, sa_column=Column(Numeric(19, 4)))
    market_value: Optional[Decimal] = Field(default=None, sa_column=Column(Numeric(19, 4)))
    cost_basis: Optional[Decimal] = Field(default=None, sa_column=Column(Numeric(19, 4)))
    acquired_date: Optional[date] = None
    lot_details: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    income_ytd: Optional[Decimal] = Field(default=None, sa_column=Column(Numeric(19, 4)))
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


class PositionCreate(SQLModel):
    financial_account_id: UUID
    symbol: str
    quantity: Decimal
    firm_id: Optional[UUID] = None
    cusip: Optional[str] = None
    isin: Optional[str] = None
    security_name: Optional[str] = None
    security_type: Optional[SecurityType] = None
    asset_class: Optional[str] = None
    unit_price: Optional[Decimal] = None
    market_value: Optional[Decimal] = None
    cost_basis: Optional[Decimal] = None
    acquired_date: Optional[date] = None
    lot_details: Optional[Any] = None
    income_ytd: Optional[Decimal] = None
    created_by: Optional[UUID] = None
    source_system: Optional[str] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None


class PositionUpdate(SQLModel):
    symbol: Optional[str] = None
    quantity: Optional[Decimal] = None
    cusip: Optional[str] = None
    isin: Optional[str] = None
    security_name: Optional[str] = None
    security_type: Optional[SecurityType] = None
    asset_class: Optional[str] = None
    unit_price: Optional[Decimal] = None
    market_value: Optional[Decimal] = None
    cost_basis: Optional[Decimal] = None
    acquired_date: Optional[date] = None
    lot_details: Optional[Any] = None
    income_ytd: Optional[Decimal] = None
    source_system: Optional[str] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None


class PositionRead(SQLModel):
    id: UUID
    financial_account_id: UUID
    symbol: str
    quantity: Decimal
    firm_id: UUID
    cusip: Optional[str] = None
    isin: Optional[str] = None
    security_name: Optional[str] = None
    security_type: Optional[SecurityType] = None
    asset_class: Optional[str] = None
    unit_price: Optional[Decimal] = None
    market_value: Optional[Decimal] = None
    cost_basis: Optional[Decimal] = None
    acquired_date: Optional[date] = None
    lot_details: Optional[Any] = None
    income_ytd: Optional[Decimal] = None
    created_by: Optional[UUID] = None
    source_system: Optional[str] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
