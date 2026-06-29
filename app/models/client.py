from datetime import date, datetime
from decimal import Decimal
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import TIMESTAMP, Column, ForeignKey, Index, Numeric, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.sql import func, text
from sqlmodel import Field, SQLModel

from app.models.enums import KycStatus, MaritalStatus


class Client(SQLModel, table=True):
    __tablename__ = "client"
    __table_args__ = (
        Index("idx_client_household", "household_id"),
        Index("idx_client_name", "last_name", "first_name"),
        Index("idx_client_firm", "firm_id"),
        Index("idx_client_dob", "date_of_birth"),
    )

    id: Optional[UUID] = Field(
        default=None,
        sa_column=Column(PGUUID(as_uuid=True), server_default=text("gen_random_uuid()"), primary_key=True),
    )
    household_id: Optional[UUID] = Field(
        default=None,
        sa_column=Column(
            PGUUID(as_uuid=True),
            ForeignKey("household.id", ondelete="CASCADE"),
            nullable=True,
        ),
    )
    external_ids: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    first_name: str = Field(max_length=100)
    last_name: str = Field(max_length=100)
    middle_name: Optional[str] = Field(default=None, max_length=100)
    preferred_name: Optional[str] = Field(default=None, max_length=100)
    date_of_birth: date
    ssn_tax_id: Optional[str] = Field(default=None, sa_column=Column(Text))  # store encrypted
    email_primary: Optional[str] = Field(default=None, max_length=255)
    emails: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    phone_primary: Optional[str] = Field(default=None, max_length=50)
    phones: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    addresses: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    marital_status: Optional[MaritalStatus] = Field(default=None, sa_column=Column(String(30)))
    employment_status: Optional[str] = Field(default=None, max_length=100)
    occupation: Optional[str] = Field(default=None, max_length=150)
    employer: Optional[str] = Field(default=None, max_length=200)
    citizenship: Optional[str] = Field(default=None, max_length=100)
    gender: Optional[str] = Field(default=None, max_length=50)
    net_worth_estimated: Optional[Decimal] = Field(default=None, sa_column=Column(Numeric(19, 4)))
    annual_income: Optional[Decimal] = Field(default=None, sa_column=Column(Numeric(19, 4)))
    communication_preferences: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    consent_flags: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    kyc_status: Optional[KycStatus] = Field(default=KycStatus.pending, sa_column=Column(String(30), server_default=KycStatus.pending.value))
    kyc_last_reviewed: Optional[datetime] = Field(
        default=None,
        sa_column=Column(TIMESTAMP(timezone=True), nullable=True),
    )
    is_pii_sensitive: Optional[bool] = Field(default=True)
    firm_id: UUID = Field(sa_column=Column(PGUUID(as_uuid=True), nullable=False))
    practice_id: Optional[UUID] = Field(default=None, sa_column=Column(PGUUID(as_uuid=True), nullable=True))
    status: Optional[str] = Field(default="Active", max_length=20)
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
    tags: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    custom_attributes: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    password_hash: Optional[str] = Field(default=None, sa_column=Column(String(255)))


class ClientCreate(SQLModel):
    first_name: str
    last_name: str
    date_of_birth: date
    firm_id: Optional[UUID] = None
    password: str = ""  # virtual — hashed before storage; not exposed on ClientRead
    household_id: Optional[UUID] = None
    middle_name: Optional[str] = None
    preferred_name: Optional[str] = None
    ssn_tax_id: Optional[str] = None
    email_primary: Optional[str] = None
    emails: Optional[Any] = None
    phone_primary: Optional[str] = None
    phones: Optional[Any] = None
    addresses: Optional[Any] = None
    marital_status: Optional[MaritalStatus] = None
    employment_status: Optional[str] = None
    occupation: Optional[str] = None
    employer: Optional[str] = None
    citizenship: Optional[str] = None
    gender: Optional[str] = None
    net_worth_estimated: Optional[Decimal] = None
    annual_income: Optional[Decimal] = None
    communication_preferences: Optional[Any] = None
    consent_flags: Optional[Any] = None
    kyc_status: Optional[KycStatus] = KycStatus.pending
    is_pii_sensitive: Optional[bool] = True
    practice_id: Optional[UUID] = None
    status: Optional[str] = "Active"
    created_by: Optional[UUID] = None
    source_system: Optional[str] = None
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None
    tags: Optional[Any] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None


class ClientUpdate(SQLModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    middle_name: Optional[str] = None
    preferred_name: Optional[str] = None
    date_of_birth: Optional[date] = None
    household_id: Optional[UUID] = None
    email_primary: Optional[str] = None
    emails: Optional[Any] = None
    phone_primary: Optional[str] = None
    phones: Optional[Any] = None
    addresses: Optional[Any] = None
    marital_status: Optional[MaritalStatus] = None
    employment_status: Optional[str] = None
    occupation: Optional[str] = None
    employer: Optional[str] = None
    citizenship: Optional[str] = None
    gender: Optional[str] = None
    net_worth_estimated: Optional[Decimal] = None
    annual_income: Optional[Decimal] = None
    communication_preferences: Optional[Any] = None
    consent_flags: Optional[Any] = None
    kyc_status: Optional[KycStatus] = None
    is_pii_sensitive: Optional[bool] = None
    practice_id: Optional[UUID] = None
    status: Optional[str] = None
    source_system: Optional[str] = None
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None
    tags: Optional[Any] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None


class ClientRead(SQLModel):
    id: UUID
    first_name: str
    last_name: str
    date_of_birth: date
    firm_id: UUID
    household_id: Optional[UUID] = None
    middle_name: Optional[str] = None
    preferred_name: Optional[str] = None
    email_primary: Optional[str] = None
    emails: Optional[Any] = None
    phone_primary: Optional[str] = None
    phones: Optional[Any] = None
    addresses: Optional[Any] = None
    marital_status: Optional[MaritalStatus] = None
    employment_status: Optional[str] = None
    occupation: Optional[str] = None
    employer: Optional[str] = None
    citizenship: Optional[str] = None
    gender: Optional[str] = None
    net_worth_estimated: Optional[Decimal] = None
    annual_income: Optional[Decimal] = None
    communication_preferences: Optional[Any] = None
    consent_flags: Optional[Any] = None
    kyc_status: Optional[KycStatus] = None
    kyc_last_reviewed: Optional[datetime] = None
    is_pii_sensitive: Optional[bool] = None
    practice_id: Optional[UUID] = None
    status: Optional[str] = None
    created_by: Optional[UUID] = None
    source_system: Optional[str] = None
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None
    tags: Optional[Any] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


# ---------------------------------------------------------------------------
# Auth schemas
# ---------------------------------------------------------------------------

class ClientLoginRequest(SQLModel):
    email: str
    password: str


class ClientTokenResponse(SQLModel):
    access_token: str
    token_type: str = "bearer"
    client: ClientRead
