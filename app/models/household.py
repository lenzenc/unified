from datetime import date, datetime
from decimal import Decimal
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import TIMESTAMP, Column, ForeignKey, Index, Numeric, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.sql import func, text
from sqlmodel import Field, SQLModel

from app.models.enums import HouseholdType, RecordStatus


class Household(SQLModel, table=True):
    __tablename__ = "household"
    __table_args__ = (
        Index("idx_household_firm", "firm_id"),
        Index(
            "idx_household_name_gin",
            text("to_tsvector('english', name)"),
            postgresql_using="gin",
        ),
    )

    id: Optional[UUID] = Field(
        default=None,
        sa_column=Column(PGUUID(as_uuid=True), server_default=text("gen_random_uuid()"), primary_key=True),
    )
    # Circular FK to client.id — created post-DDL via use_alter in the migration
    primary_client_id: Optional[UUID] = Field(
        default=None,
        sa_column=Column(
            PGUUID(as_uuid=True),
            ForeignKey("client.id", use_alter=True, name="fk_household_primary_client", ondelete="SET NULL"),
            nullable=True,
        ),
    )
    primary_advisor_id: Optional[UUID] = Field(
        default=None, sa_column=Column(PGUUID(as_uuid=True), nullable=True)
    )
    external_ids: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    name: str = Field(max_length=255)
    household_type: Optional[HouseholdType] = Field(default=None, sa_column=Column(String(50)))
    total_aum: Optional[Decimal] = Field(default=None, sa_column=Column(Numeric(19, 4)))
    total_net_worth_estimated: Optional[Decimal] = Field(default=None, sa_column=Column(Numeric(19, 4)))
    tax_filing_status: Optional[str] = Field(default=None, max_length=100)
    estate_notes: Optional[str] = Field(default=None, sa_column=Column(Text))
    relationship_summary: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    firm_id: UUID = Field(sa_column=Column(PGUUID(as_uuid=True), nullable=False))
    practice_id: Optional[UUID] = Field(default=None, sa_column=Column(PGUUID(as_uuid=True), nullable=True))
    status: Optional[RecordStatus] = Field(default=RecordStatus.active, sa_column=Column(String(20), server_default=RecordStatus.active.value))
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


# ---------------------------------------------------------------------------
# API schemas
# ---------------------------------------------------------------------------

class HouseholdCreate(SQLModel):
    name: str
    firm_id: Optional[UUID] = None
    household_type: Optional[HouseholdType] = None
    primary_advisor_id: Optional[UUID] = None
    primary_client_id: Optional[UUID] = None
    total_aum: Optional[Decimal] = None
    total_net_worth_estimated: Optional[Decimal] = None
    tax_filing_status: Optional[str] = None
    estate_notes: Optional[str] = None
    relationship_summary: Optional[Any] = None
    practice_id: Optional[UUID] = None
    status: Optional[RecordStatus] = RecordStatus.active
    created_by: Optional[UUID] = None
    source_system: Optional[str] = None
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None
    tags: Optional[list] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None


class HouseholdUpdate(SQLModel):
    name: Optional[str] = None
    household_type: Optional[HouseholdType] = None
    primary_advisor_id: Optional[UUID] = None
    primary_client_id: Optional[UUID] = None
    total_aum: Optional[Decimal] = None
    total_net_worth_estimated: Optional[Decimal] = None
    tax_filing_status: Optional[str] = None
    estate_notes: Optional[str] = None
    relationship_summary: Optional[Any] = None
    practice_id: Optional[UUID] = None
    status: Optional[RecordStatus] = None
    source_system: Optional[str] = None
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None
    tags: Optional[list] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None


class HouseholdRead(SQLModel):
    id: UUID
    name: str
    firm_id: UUID
    household_type: Optional[HouseholdType] = None
    primary_advisor_id: Optional[UUID] = None
    primary_client_id: Optional[UUID] = None
    total_aum: Optional[Decimal] = None
    total_net_worth_estimated: Optional[Decimal] = None
    tax_filing_status: Optional[str] = None
    estate_notes: Optional[str] = None
    relationship_summary: Optional[Any] = None
    practice_id: Optional[UUID] = None
    status: Optional[RecordStatus] = None
    created_by: Optional[UUID] = None
    source_system: Optional[str] = None
    effective_from: Optional[date] = None
    effective_to: Optional[date] = None
    tags: Optional[list] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
