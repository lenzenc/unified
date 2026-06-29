from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import TIMESTAMP, Column, ForeignKey, Index, Integer, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.sql import func, text
from sqlmodel import Field, SQLModel

from app.models.enums import InteractionType


class Interaction(SQLModel, table=True):
    __tablename__ = "interaction"
    __table_args__ = (
        Index("idx_interaction_client", "client_id"),
        Index("idx_interaction_date", "interaction_datetime"),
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
        sa_column=Column(PGUUID(as_uuid=True), ForeignKey("household.id", ondelete="SET NULL"), nullable=True),
    )
    external_ids: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    interaction_type: InteractionType = Field(sa_column=Column(String(50), nullable=False))
    subject: Optional[str] = Field(default=None, max_length=255)
    interaction_datetime: datetime = Field(
        sa_column=Column(TIMESTAMP(timezone=True), nullable=False)
    )
    duration_minutes: Optional[int] = Field(default=None, sa_column=Column(Integer))
    participants: Optional[list] = Field(
        default=None, sa_column=Column(ARRAY(PGUUID(as_uuid=True)))
    )
    location: Optional[str] = Field(default=None, max_length=255)
    summary: Optional[str] = Field(default=None, sa_column=Column(Text))
    outcome: Optional[str] = Field(default=None, sa_column=Column(Text))
    next_steps: Optional[str] = Field(default=None, sa_column=Column(Text))
    compliance_reviewed: Optional[bool] = Field(default=False)
    recording_url: Optional[str] = Field(default=None, sa_column=Column(Text))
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


class InteractionCreate(SQLModel):
    interaction_type: InteractionType
    interaction_datetime: datetime
    firm_id: Optional[UUID] = None
    client_id: Optional[UUID] = None
    household_id: Optional[UUID] = None
    subject: Optional[str] = None
    duration_minutes: Optional[int] = None
    participants: Optional[list] = None
    location: Optional[str] = None
    summary: Optional[str] = None
    outcome: Optional[str] = None
    next_steps: Optional[str] = None
    compliance_reviewed: Optional[bool] = False
    recording_url: Optional[str] = None
    created_by: Optional[UUID] = None
    source_system: Optional[str] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None


class InteractionUpdate(SQLModel):
    interaction_type: Optional[InteractionType] = None
    interaction_datetime: Optional[datetime] = None
    client_id: Optional[UUID] = None
    household_id: Optional[UUID] = None
    subject: Optional[str] = None
    duration_minutes: Optional[int] = None
    participants: Optional[list] = None
    location: Optional[str] = None
    summary: Optional[str] = None
    outcome: Optional[str] = None
    next_steps: Optional[str] = None
    compliance_reviewed: Optional[bool] = None
    recording_url: Optional[str] = None
    source_system: Optional[str] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None


class InteractionRead(SQLModel):
    id: UUID
    interaction_type: InteractionType
    interaction_datetime: datetime
    firm_id: UUID
    client_id: Optional[UUID] = None
    household_id: Optional[UUID] = None
    subject: Optional[str] = None
    duration_minutes: Optional[int] = None
    participants: Optional[list] = None
    location: Optional[str] = None
    summary: Optional[str] = None
    outcome: Optional[str] = None
    next_steps: Optional[str] = None
    compliance_reviewed: Optional[bool] = None
    recording_url: Optional[str] = None
    created_by: Optional[UUID] = None
    source_system: Optional[str] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
