from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import TIMESTAMP, Column, ForeignKey, Index, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.sql import func, text
from sqlmodel import Field, SQLModel

from app.models.enums import RecordStatus


class Practice(SQLModel, table=True):
    __tablename__ = "practice"
    __table_args__ = (
        Index("idx_practice_firm", "firm_id"),
        Index("idx_practice_name", "name"),
    )

    id: Optional[UUID] = Field(
        default=None,
        sa_column=Column(PGUUID(as_uuid=True), server_default=text("gen_random_uuid()"), primary_key=True),
    )
    firm_id: UUID = Field(
        sa_column=Column(
            PGUUID(as_uuid=True),
            ForeignKey("firm.id", ondelete="CASCADE"),
            nullable=False,
        )
    )
    name: str = Field(max_length=255)
    description: Optional[str] = Field(default=None, max_length=1000)
    office_location: Optional[str] = Field(default=None, max_length=255)
    email: Optional[str] = Field(default=None, max_length=255)
    phone: Optional[str] = Field(default=None, max_length=50)
    status: Optional[RecordStatus] = Field(
        default=RecordStatus.active,
        sa_column=Column(String(20), server_default=RecordStatus.active.value),
    )
    created_at: Optional[datetime] = Field(
        default=None,
        sa_column=Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False),
    )
    updated_at: Optional[datetime] = Field(
        default=None,
        sa_column=Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now()),
    )
    custom_attributes: Optional[Any] = Field(default=None, sa_column=Column(JSONB))


# ---------------------------------------------------------------------------
# API schemas
# ---------------------------------------------------------------------------

class PracticeCreate(SQLModel):
    name: str
    firm_id: Optional[UUID] = None
    description: Optional[str] = None
    office_location: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    status: Optional[RecordStatus] = RecordStatus.active
    custom_attributes: Optional[Any] = None


class PracticeUpdate(SQLModel):
    name: Optional[str] = None
    description: Optional[str] = None
    office_location: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    status: Optional[RecordStatus] = None
    custom_attributes: Optional[Any] = None


class PracticeRead(SQLModel):
    id: UUID
    firm_id: UUID
    name: str
    description: Optional[str] = None
    office_location: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    status: Optional[RecordStatus] = None
    custom_attributes: Optional[Any] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
