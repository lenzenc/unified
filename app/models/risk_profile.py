from datetime import date, datetime
from decimal import Decimal
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import TIMESTAMP, Column, ForeignKey, Index, Numeric, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.sql import func, text
from sqlmodel import Field, SQLModel

from app.models.enums import RiskTolerance


class RiskProfile(SQLModel, table=True):
    __tablename__ = "risk_profile"
    __table_args__ = (
        Index("idx_risk_profile_client", "client_id"),
        Index("idx_risk_profile_date", "assessment_date"),
    )

    id: Optional[UUID] = Field(
        default=None,
        sa_column=Column(PGUUID(as_uuid=True), server_default=text("gen_random_uuid()"), primary_key=True),
    )
    client_id: UUID = Field(
        sa_column=Column(
            PGUUID(as_uuid=True),
            ForeignKey("client.id", ondelete="CASCADE"),
            nullable=False,
        )
    )
    external_ids: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    assessment_date: datetime = Field(
        sa_column=Column(TIMESTAMP(timezone=True), nullable=False)
    )
    risk_tolerance: RiskTolerance = Field(sa_column=Column(String(30), nullable=False))
    risk_score: Optional[Decimal] = Field(default=None, sa_column=Column(Numeric(5, 2)))
    time_horizon_years: Optional[int] = None
    liquidity_needs: Optional[str] = Field(default=None, max_length=100)
    investment_objectives: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    knowledge_experience: Optional[str] = Field(default=None, max_length=100)
    suitability_notes: Optional[str] = Field(default=None, sa_column=Column(Text))
    last_reviewed: Optional[datetime] = Field(
        default=None, sa_column=Column(TIMESTAMP(timezone=True), nullable=True)
    )
    next_review_due: Optional[date] = None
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


class RiskProfileCreate(SQLModel):
    client_id: UUID
    assessment_date: datetime
    risk_tolerance: RiskTolerance
    firm_id: Optional[UUID] = None
    risk_score: Optional[Decimal] = None
    time_horizon_years: Optional[int] = None
    liquidity_needs: Optional[str] = None
    investment_objectives: Optional[Any] = None
    knowledge_experience: Optional[str] = None
    suitability_notes: Optional[str] = None
    last_reviewed: Optional[datetime] = None
    next_review_due: Optional[date] = None
    created_by: Optional[UUID] = None
    source_system: Optional[str] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None


class RiskProfileUpdate(SQLModel):
    assessment_date: Optional[datetime] = None
    risk_tolerance: Optional[RiskTolerance] = None
    risk_score: Optional[Decimal] = None
    time_horizon_years: Optional[int] = None
    liquidity_needs: Optional[str] = None
    investment_objectives: Optional[Any] = None
    knowledge_experience: Optional[str] = None
    suitability_notes: Optional[str] = None
    last_reviewed: Optional[datetime] = None
    next_review_due: Optional[date] = None
    source_system: Optional[str] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None


class RiskProfileRead(SQLModel):
    id: UUID
    client_id: UUID
    assessment_date: datetime
    risk_tolerance: RiskTolerance
    firm_id: UUID
    risk_score: Optional[Decimal] = None
    time_horizon_years: Optional[int] = None
    liquidity_needs: Optional[str] = None
    investment_objectives: Optional[Any] = None
    knowledge_experience: Optional[str] = None
    suitability_notes: Optional[str] = None
    last_reviewed: Optional[datetime] = None
    next_review_due: Optional[date] = None
    created_by: Optional[UUID] = None
    source_system: Optional[str] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
