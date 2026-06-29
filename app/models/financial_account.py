from datetime import date, datetime
from decimal import Decimal
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import TIMESTAMP, Column, ForeignKey, Index, Numeric, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.sql import func, text
from sqlmodel import Field, SQLModel

from app.models.enums import AccountStatus, AccountType


class FinancialAccount(SQLModel, table=True):
    __tablename__ = "financial_account"
    __table_args__ = (
        Index("idx_financial_account_household", "household_id"),
        Index("idx_financial_account_custodian", "custodian_or_institution"),
        Index("idx_financial_account_type", "account_type"),
        # Partial unique index is created in the migration (SQLAlchemy cannot
        # express postgresql_where on UniqueConstraint reliably with SQLModel)
    )

    id: Optional[UUID] = Field(
        default=None,
        sa_column=Column(PGUUID(as_uuid=True), server_default=text("gen_random_uuid()"), primary_key=True),
    )
    household_id: Optional[UUID] = Field(
        default=None,
        sa_column=Column(PGUUID(as_uuid=True), ForeignKey("household.id", ondelete="CASCADE"), nullable=True),
    )
    external_ids: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    account_number: str = Field(max_length=100)
    account_name: Optional[str] = Field(default=None, max_length=255)
    account_type: AccountType = Field(sa_column=Column(String(50), nullable=False))
    custodian_or_institution: str = Field(max_length=200)
    status: Optional[AccountStatus] = Field(default=AccountStatus.active, sa_column=Column(String(20), server_default=AccountStatus.active.value))
    opened_date: Optional[date] = None
    closed_date: Optional[date] = None
    current_market_value: Optional[Decimal] = Field(default=None, sa_column=Column(Numeric(19, 4)))
    cash_balance: Optional[Decimal] = Field(default=None, sa_column=Column(Numeric(19, 4)))
    cost_basis: Optional[Decimal] = Field(default=None, sa_column=Column(Numeric(19, 4)))
    managed_flag: Optional[bool] = Field(default=False)
    held_away: Optional[bool] = Field(default=False)
    tax_deferred: Optional[bool] = None
    registration_type: Optional[str] = Field(default=None, max_length=100)
    fee_details: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    performance_summary: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    firm_id: UUID = Field(sa_column=Column(PGUUID(as_uuid=True), nullable=False))
    practice_id: Optional[UUID] = Field(default=None, sa_column=Column(PGUUID(as_uuid=True), nullable=True))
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
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None
    tags: Optional[list] = Field(default=None, sa_column=Column(ARRAY(Text())))
    custom_attributes: Optional[Any] = Field(default=None, sa_column=Column(JSONB))


class FinancialAccountCreate(SQLModel):
    account_number: str
    account_type: AccountType
    custodian_or_institution: str
    firm_id: Optional[UUID] = None
    household_id: Optional[UUID] = None
    account_name: Optional[str] = None
    status: Optional[AccountStatus] = AccountStatus.active
    opened_date: Optional[date] = None
    closed_date: Optional[date] = None
    current_market_value: Optional[Decimal] = None
    cash_balance: Optional[Decimal] = None
    cost_basis: Optional[Decimal] = None
    managed_flag: Optional[bool] = False
    held_away: Optional[bool] = False
    tax_deferred: Optional[bool] = None
    registration_type: Optional[str] = None
    fee_details: Optional[Any] = None
    performance_summary: Optional[Any] = None
    practice_id: Optional[UUID] = None
    created_by: Optional[UUID] = None
    source_system: Optional[str] = None
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None
    tags: Optional[list] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None


class FinancialAccountUpdate(SQLModel):
    account_number: Optional[str] = None
    account_name: Optional[str] = None
    account_type: Optional[AccountType] = None
    custodian_or_institution: Optional[str] = None
    household_id: Optional[UUID] = None
    status: Optional[AccountStatus] = None
    opened_date: Optional[date] = None
    closed_date: Optional[date] = None
    current_market_value: Optional[Decimal] = None
    cash_balance: Optional[Decimal] = None
    cost_basis: Optional[Decimal] = None
    managed_flag: Optional[bool] = None
    held_away: Optional[bool] = None
    tax_deferred: Optional[bool] = None
    registration_type: Optional[str] = None
    fee_details: Optional[Any] = None
    performance_summary: Optional[Any] = None
    practice_id: Optional[UUID] = None
    source_system: Optional[str] = None
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None
    tags: Optional[list] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None


class FinancialAccountRead(SQLModel):
    id: UUID
    account_number: str
    account_type: AccountType
    custodian_or_institution: str
    firm_id: UUID
    household_id: Optional[UUID] = None
    account_name: Optional[str] = None
    status: Optional[AccountStatus] = None
    opened_date: Optional[date] = None
    closed_date: Optional[date] = None
    current_market_value: Optional[Decimal] = None
    cash_balance: Optional[Decimal] = None
    cost_basis: Optional[Decimal] = None
    managed_flag: Optional[bool] = None
    held_away: Optional[bool] = None
    tax_deferred: Optional[bool] = None
    registration_type: Optional[str] = None
    fee_details: Optional[Any] = None
    performance_summary: Optional[Any] = None
    practice_id: Optional[UUID] = None
    created_by: Optional[UUID] = None
    source_system: Optional[str] = None
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None
    tags: Optional[list] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
