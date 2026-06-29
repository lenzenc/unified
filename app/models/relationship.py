from datetime import date, datetime
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import TIMESTAMP, Column, ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.sql import func, text
from sqlmodel import Field, SQLModel

from app.models.enums import RelationshipType


class Relationship(SQLModel, table=True):
    __tablename__ = "relationship"
    __table_args__ = (
        Index("idx_relationship_from", "from_client_id"),
        Index("idx_relationship_to", "to_client_id"),
        Index("idx_relationship_household", "household_id"),
    )

    id: Optional[UUID] = Field(
        default=None,
        sa_column=Column(PGUUID(as_uuid=True), server_default=text("gen_random_uuid()"), primary_key=True),
    )
    household_id: Optional[UUID] = Field(
        default=None,
        sa_column=Column(PGUUID(as_uuid=True), ForeignKey("household.id", ondelete="CASCADE"), nullable=True),
    )
    from_client_id: Optional[UUID] = Field(
        default=None,
        sa_column=Column(PGUUID(as_uuid=True), ForeignKey("client.id", ondelete="CASCADE"), nullable=True),
    )
    to_client_id: Optional[UUID] = Field(
        default=None,
        sa_column=Column(PGUUID(as_uuid=True), ForeignKey("client.id", ondelete="CASCADE"), nullable=True),
    )
    to_external_party_id: Optional[UUID] = Field(
        default=None, sa_column=Column(PGUUID(as_uuid=True), nullable=True)
    )
    relationship_type: RelationshipType = Field(sa_column=Column(String(50), nullable=False))
    role_details: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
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


class RelationshipCreate(SQLModel):
    relationship_type: RelationshipType
    firm_id: Optional[UUID] = None
    household_id: Optional[UUID] = None
    from_client_id: Optional[UUID] = None
    to_client_id: Optional[UUID] = None
    to_external_party_id: Optional[UUID] = None
    role_details: Optional[Any] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    notes: Optional[str] = None
    created_by: Optional[UUID] = None
    source_system: Optional[str] = None
    custom_attributes: Optional[Any] = None


class RelationshipUpdate(SQLModel):
    relationship_type: Optional[RelationshipType] = None
    household_id: Optional[UUID] = None
    from_client_id: Optional[UUID] = None
    to_client_id: Optional[UUID] = None
    to_external_party_id: Optional[UUID] = None
    role_details: Optional[Any] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    notes: Optional[str] = None
    source_system: Optional[str] = None
    custom_attributes: Optional[Any] = None


class RelationshipRead(SQLModel):
    id: UUID
    relationship_type: RelationshipType
    firm_id: UUID
    household_id: Optional[UUID] = None
    from_client_id: Optional[UUID] = None
    to_client_id: Optional[UUID] = None
    to_external_party_id: Optional[UUID] = None
    role_details: Optional[Any] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    notes: Optional[str] = None
    created_by: Optional[UUID] = None
    source_system: Optional[str] = None
    custom_attributes: Optional[Any] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
