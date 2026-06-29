from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import TIMESTAMP, Column, Index, String
from sqlalchemy.dialects.postgresql import INET, JSONB
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.sql import func, text
from sqlmodel import Field, SQLModel

from app.models.enums import AuditAction


class UcrAuditLog(SQLModel, table=True):
    __tablename__ = "ucr_audit_log"
    __table_args__ = (
        Index("idx_audit_table_record", "table_name", "record_id"),
        Index("idx_audit_changed_at", "changed_at"),
    )

    id: Optional[UUID] = Field(
        default=None,
        sa_column=Column(PGUUID(as_uuid=True), server_default=text("gen_random_uuid()"), primary_key=True),
    )
    table_name: str = Field(max_length=100)
    record_id: UUID = Field(sa_column=Column(PGUUID(as_uuid=True), nullable=False))
    action: Optional[AuditAction] = Field(default=None, sa_column=Column(String(10)))
    changed_by: Optional[UUID] = Field(default=None, sa_column=Column(PGUUID(as_uuid=True), nullable=True))
    changed_at: Optional[datetime] = Field(
        default=None,
        sa_column=Column(TIMESTAMP(timezone=True), server_default=func.now()),
    )
    old_values: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    new_values: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    firm_id: Optional[UUID] = Field(default=None, sa_column=Column(PGUUID(as_uuid=True), nullable=True))
    source_ip: Optional[str] = Field(default=None, sa_column=Column(INET))
