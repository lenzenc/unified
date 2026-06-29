from datetime import date, datetime
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import TIMESTAMP, Column, ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.sql import func, text
from sqlmodel import Field, SQLModel

from app.models.enums import AdvisorRole


class AdvisorAssignment(SQLModel, table=True):
    __tablename__ = "advisor_assignment"
    __table_args__ = (
        Index("idx_assignment_advisor", "advisor_id"),
        Index("idx_assignment_household", "household_id"),
        Index("idx_assignment_client", "client_id"),
        Index("idx_assignment_role", "role"),
    )

    id: Optional[UUID] = Field(
        default=None,
        sa_column=Column(PGUUID(as_uuid=True), server_default=text("gen_random_uuid()"), primary_key=True),
    )
    advisor_id: UUID = Field(
        sa_column=Column(
            PGUUID(as_uuid=True),
            ForeignKey("advisor.id", ondelete="CASCADE"),
            nullable=False,
        )
    )
    household_id: Optional[UUID] = Field(
        default=None,
        sa_column=Column(
            PGUUID(as_uuid=True),
            ForeignKey("household.id", ondelete="CASCADE"),
            nullable=True,
        ),
    )
    client_id: Optional[UUID] = Field(
        default=None,
        sa_column=Column(
            PGUUID(as_uuid=True),
            ForeignKey("client.id", ondelete="CASCADE"),
            nullable=True,
        ),
    )
    role: AdvisorRole = Field(sa_column=Column(String(50), nullable=False))
    is_primary: Optional[bool] = Field(default=False)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    notes: Optional[str] = Field(default=None, sa_column=Column(Text))
    firm_id: UUID = Field(
        sa_column=Column(
            PGUUID(as_uuid=True),
            ForeignKey("firm.id", ondelete="CASCADE"),
            nullable=False,
        )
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

class AdvisorAssignmentCreate(SQLModel):
    advisor_id: UUID
    role: AdvisorRole
    firm_id: Optional[UUID] = None
    household_id: Optional[UUID] = None
    client_id: Optional[UUID] = None
    is_primary: Optional[bool] = False
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    notes: Optional[str] = None
    custom_attributes: Optional[Any] = None


class AdvisorAssignmentUpdate(SQLModel):
    role: Optional[AdvisorRole] = None
    household_id: Optional[UUID] = None
    client_id: Optional[UUID] = None
    is_primary: Optional[bool] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    notes: Optional[str] = None
    custom_attributes: Optional[Any] = None


class AdvisorAssignmentRead(SQLModel):
    id: UUID
    advisor_id: UUID
    role: AdvisorRole
    firm_id: UUID
    household_id: Optional[UUID] = None
    client_id: Optional[UUID] = None
    is_primary: Optional[bool] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    notes: Optional[str] = None
    custom_attributes: Optional[Any] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
