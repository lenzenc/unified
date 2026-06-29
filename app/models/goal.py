from datetime import date, datetime
from decimal import Decimal
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import TIMESTAMP, Column, ForeignKey, Index, Numeric, SmallInteger, String
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.sql import func, text
from sqlmodel import Field, SQLModel

from app.models.enums import GoalStatus, GoalType


class Goal(SQLModel, table=True):
    __tablename__ = "goal"
    __table_args__ = (
        Index("idx_goal_client", "client_id"),
        Index("idx_goal_household", "household_id"),
    )

    id: Optional[UUID] = Field(
        default=None,
        sa_column=Column(PGUUID(as_uuid=True), server_default=text("gen_random_uuid()"), primary_key=True),
    )
    client_id: Optional[UUID] = Field(
        default=None,
        sa_column=Column(PGUUID(as_uuid=True), ForeignKey("client.id", ondelete="CASCADE"), nullable=True),
    )
    household_id: Optional[UUID] = Field(
        default=None,
        sa_column=Column(PGUUID(as_uuid=True), ForeignKey("household.id", ondelete="CASCADE"), nullable=True),
    )
    external_ids: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    goal_name: str = Field(max_length=255)
    goal_type: Optional[GoalType] = Field(default=None, sa_column=Column(String(50)))
    target_amount: Decimal = Field(sa_column=Column(Numeric(19, 4), nullable=False))
    target_date: Optional[date] = None
    current_progress_amount: Optional[Decimal] = Field(default=None, sa_column=Column(Numeric(19, 4)))
    priority: Optional[int] = Field(default=None, sa_column=Column(SmallInteger))
    risk_level: Optional[str] = Field(default=None, max_length=50)
    assumptions: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    linked_account_ids: Optional[list] = Field(
        default=None, sa_column=Column(ARRAY(PGUUID(as_uuid=True)))
    )
    status: Optional[GoalStatus] = Field(default=GoalStatus.on_track, sa_column=Column(String(30), server_default=GoalStatus.on_track.value))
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


class GoalCreate(SQLModel):
    goal_name: str
    target_amount: Decimal
    firm_id: Optional[UUID] = None
    client_id: Optional[UUID] = None
    household_id: Optional[UUID] = None
    goal_type: Optional[GoalType] = None
    target_date: Optional[date] = None
    current_progress_amount: Optional[Decimal] = None
    priority: Optional[int] = None
    risk_level: Optional[str] = None
    assumptions: Optional[Any] = None
    linked_account_ids: Optional[list] = None
    status: Optional[GoalStatus] = GoalStatus.on_track
    created_by: Optional[UUID] = None
    source_system: Optional[str] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None


class GoalUpdate(SQLModel):
    goal_name: Optional[str] = None
    target_amount: Optional[Decimal] = None
    client_id: Optional[UUID] = None
    household_id: Optional[UUID] = None
    goal_type: Optional[GoalType] = None
    target_date: Optional[date] = None
    current_progress_amount: Optional[Decimal] = None
    priority: Optional[int] = None
    risk_level: Optional[str] = None
    assumptions: Optional[Any] = None
    linked_account_ids: Optional[list] = None
    status: Optional[GoalStatus] = None
    source_system: Optional[str] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None


class GoalRead(SQLModel):
    id: UUID
    goal_name: str
    target_amount: Decimal
    firm_id: UUID
    client_id: Optional[UUID] = None
    household_id: Optional[UUID] = None
    goal_type: Optional[GoalType] = None
    target_date: Optional[date] = None
    current_progress_amount: Optional[Decimal] = None
    priority: Optional[int] = None
    risk_level: Optional[str] = None
    assumptions: Optional[Any] = None
    linked_account_ids: Optional[list] = None
    status: Optional[GoalStatus] = None
    created_by: Optional[UUID] = None
    source_system: Optional[str] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
