from datetime import date, datetime
from decimal import Decimal
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import TIMESTAMP, Column, ForeignKey, Index, Numeric, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.sql import func, text
from sqlmodel import Field, SQLModel

from app.models.enums import TransactionType


class Transaction(SQLModel, table=True):
    __tablename__ = "transaction"
    __table_args__ = (
        Index("idx_transaction_account", "financial_account_id"),
        Index("idx_transaction_date", "transaction_date"),
        Index("idx_transaction_type", "transaction_type"),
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
    position_id: Optional[UUID] = Field(
        default=None,
        sa_column=Column(
            PGUUID(as_uuid=True),
            ForeignKey("position.id", ondelete="SET NULL"),
            nullable=True,
        ),
    )
    external_ids: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    transaction_type: TransactionType = Field(sa_column=Column(String(50), nullable=False))
    transaction_date: datetime = Field(
        sa_column=Column(TIMESTAMP(timezone=True), nullable=False)
    )
    settlement_date: Optional[date] = None
    amount: Decimal = Field(sa_column=Column(Numeric(19, 4), nullable=False))
    quantity: Optional[Decimal] = Field(default=None, sa_column=Column(Numeric(19, 6)))
    price: Optional[Decimal] = Field(default=None, sa_column=Column(Numeric(19, 4)))
    description: Optional[str] = Field(default=None, sa_column=Column(Text))
    source: Optional[str] = Field(default=None, max_length=100)
    reconciled: Optional[bool] = Field(default=False)
    tax_relevant: Optional[bool] = Field(default=True)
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


class TransactionCreate(SQLModel):
    financial_account_id: UUID
    transaction_type: TransactionType
    transaction_date: datetime
    amount: Decimal
    firm_id: UUID
    position_id: Optional[UUID] = None
    settlement_date: Optional[date] = None
    quantity: Optional[Decimal] = None
    price: Optional[Decimal] = None
    description: Optional[str] = None
    source: Optional[str] = None
    reconciled: Optional[bool] = False
    tax_relevant: Optional[bool] = True
    created_by: Optional[UUID] = None
    source_system: Optional[str] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None


class TransactionUpdate(SQLModel):
    transaction_type: Optional[TransactionType] = None
    transaction_date: Optional[datetime] = None
    settlement_date: Optional[date] = None
    amount: Optional[Decimal] = None
    quantity: Optional[Decimal] = None
    price: Optional[Decimal] = None
    description: Optional[str] = None
    source: Optional[str] = None
    reconciled: Optional[bool] = None
    tax_relevant: Optional[bool] = None
    position_id: Optional[UUID] = None
    source_system: Optional[str] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None


class TransactionRead(SQLModel):
    id: UUID
    financial_account_id: UUID
    transaction_type: TransactionType
    transaction_date: datetime
    amount: Decimal
    firm_id: UUID
    position_id: Optional[UUID] = None
    settlement_date: Optional[date] = None
    quantity: Optional[Decimal] = None
    price: Optional[Decimal] = None
    description: Optional[str] = None
    source: Optional[str] = None
    reconciled: Optional[bool] = None
    tax_relevant: Optional[bool] = None
    created_by: Optional[UUID] = None
    source_system: Optional[str] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
