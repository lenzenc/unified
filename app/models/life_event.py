from datetime import date, datetime
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import TIMESTAMP, Column, ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.sql import func, text
from sqlmodel import Field, SQLModel

from app.models.enums import LifeEventType


class LifeEvent(SQLModel, table=True):
    __tablename__ = "life_event"
    __table_args__ = (
        Index("idx_life_event_client", "client_id"),
        Index("idx_life_event_date", "event_date"),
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
    event_type: LifeEventType = Field(sa_column=Column(String(50), nullable=False))
    event_date: date
    description: Optional[str] = Field(default=None, sa_column=Column(Text))
    impact_notes: Optional[str] = Field(default=None, sa_column=Column(Text))
    linked_goal_ids: Optional[list] = Field(
        default=None, sa_column=Column(ARRAY(PGUUID(as_uuid=True)))
    )
    linked_document_ids: Optional[list] = Field(
        default=None, sa_column=Column(ARRAY(PGUUID(as_uuid=True)))
    )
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


class LifeEventCreate(SQLModel):
    event_type: LifeEventType
    event_date: date
    firm_id: Optional[UUID] = None
    client_id: Optional[UUID] = None
    household_id: Optional[UUID] = None
    description: Optional[str] = None
    impact_notes: Optional[str] = None
    linked_goal_ids: Optional[list] = None
    linked_document_ids: Optional[list] = None
    created_by: Optional[UUID] = None
    source_system: Optional[str] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None


class LifeEventUpdate(SQLModel):
    event_type: Optional[LifeEventType] = None
    event_date: Optional[date] = None
    client_id: Optional[UUID] = None
    household_id: Optional[UUID] = None
    description: Optional[str] = None
    impact_notes: Optional[str] = None
    linked_goal_ids: Optional[list] = None
    linked_document_ids: Optional[list] = None
    source_system: Optional[str] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None


class LifeEventRead(SQLModel):
    id: UUID
    event_type: LifeEventType
    event_date: date
    firm_id: UUID
    client_id: Optional[UUID] = None
    household_id: Optional[UUID] = None
    description: Optional[str] = None
    impact_notes: Optional[str] = None
    linked_goal_ids: Optional[list] = None
    linked_document_ids: Optional[list] = None
    created_by: Optional[UUID] = None
    source_system: Optional[str] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
