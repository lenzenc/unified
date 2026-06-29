from datetime import date, datetime
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import TIMESTAMP, Column, ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.sql import func, text
from sqlmodel import Field, SQLModel

from app.models.enums import DocumentType


class Document(SQLModel, table=True):
    __tablename__ = "document"
    __table_args__ = (
        Index("idx_document_client", "client_id"),
        Index("idx_document_type", "document_type"),
        Index("idx_document_account", "financial_account_id"),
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
    financial_account_id: Optional[UUID] = Field(
        default=None,
        sa_column=Column(
            PGUUID(as_uuid=True),
            ForeignKey("financial_account.id", ondelete="SET NULL"),
            nullable=True,
        ),
    )
    external_ids: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    document_type: DocumentType = Field(sa_column=Column(String(100), nullable=False))
    title: str = Field(max_length=255)
    file_storage_path: str = Field(sa_column=Column(Text, nullable=False))
    file_hash: Optional[str] = Field(default=None, max_length=128)
    upload_date: Optional[datetime] = Field(
        default=None,
        sa_column=Column(TIMESTAMP(timezone=True), server_default=func.now()),
    )
    effective_date: Optional[date] = None
    expiration_date: Optional[date] = None
    version: Optional[str] = Field(default=None, max_length=50)
    is_signed: Optional[bool] = Field(default=False)
    e_signature_details: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
    access_log: Optional[Any] = Field(default=None, sa_column=Column(JSONB))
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


class DocumentCreate(SQLModel):
    document_type: DocumentType
    title: str
    file_storage_path: str
    firm_id: Optional[UUID] = None
    client_id: Optional[UUID] = None
    household_id: Optional[UUID] = None
    financial_account_id: Optional[UUID] = None
    file_hash: Optional[str] = None
    effective_date: Optional[date] = None
    expiration_date: Optional[date] = None
    version: Optional[str] = None
    is_signed: Optional[bool] = False
    e_signature_details: Optional[Any] = None
    created_by: Optional[UUID] = None
    source_system: Optional[str] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None


class DocumentUpdate(SQLModel):
    document_type: Optional[DocumentType] = None
    title: Optional[str] = None
    file_storage_path: Optional[str] = None
    client_id: Optional[UUID] = None
    household_id: Optional[UUID] = None
    financial_account_id: Optional[UUID] = None
    file_hash: Optional[str] = None
    effective_date: Optional[date] = None
    expiration_date: Optional[date] = None
    version: Optional[str] = None
    is_signed: Optional[bool] = None
    e_signature_details: Optional[Any] = None
    access_log: Optional[Any] = None
    source_system: Optional[str] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None


class DocumentRead(SQLModel):
    id: UUID
    document_type: DocumentType
    title: str
    file_storage_path: str
    firm_id: UUID
    client_id: Optional[UUID] = None
    household_id: Optional[UUID] = None
    financial_account_id: Optional[UUID] = None
    file_hash: Optional[str] = None
    upload_date: Optional[datetime] = None
    effective_date: Optional[date] = None
    expiration_date: Optional[date] = None
    version: Optional[str] = None
    is_signed: Optional[bool] = None
    e_signature_details: Optional[Any] = None
    access_log: Optional[Any] = None
    created_by: Optional[UUID] = None
    source_system: Optional[str] = None
    external_ids: Optional[Any] = None
    custom_attributes: Optional[Any] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
