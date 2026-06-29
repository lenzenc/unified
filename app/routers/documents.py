from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.authz import Scope, get_advisor_scope
from app.common.pagination import PaginatedResponse, PaginationParams
from app.crud.document import document_crud
from app.database import get_session
from app.models.document import DocumentCreate, DocumentRead, DocumentUpdate

router = APIRouter(prefix="/documents", tags=["Documents"])

# Documents contain compliance/e-signature data — advisor-only access this pass.


@router.get("/", response_model=PaginatedResponse[DocumentRead])
async def list_documents(
    pagination: PaginationParams = Depends(),
    household_id: Optional[UUID] = None,
    client_id: Optional[UUID] = None,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> PaginatedResponse[DocumentRead]:
    filters = {"household_id": household_id, "client_id": client_id}
    items, total = await document_crud.list(
        session, offset=pagination.offset, limit=pagination.limit, filters=filters, scope=scope
    )
    return PaginatedResponse(
        items=[DocumentRead.model_validate(i, from_attributes=True) for i in items],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@router.post("/", response_model=DocumentRead, status_code=status.HTTP_201_CREATED)
async def create_document(
    doc_in: DocumentCreate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> DocumentRead:
    try:
        obj = await document_crud.create(session, obj_in=doc_in, scope=scope)
        return DocumentRead.model_validate(obj, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.get("/{document_id}", response_model=DocumentRead)
async def get_document(
    document_id: UUID,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> DocumentRead:
    obj = await document_crud.get(session, document_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return DocumentRead.model_validate(obj, from_attributes=True)


@router.patch("/{document_id}", response_model=DocumentRead)
async def update_document(
    document_id: UUID,
    doc_in: DocumentUpdate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> DocumentRead:
    obj = await document_crud.get(session, document_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Document not found")
    try:
        updated = await document_crud.update(session, db_obj=obj, obj_in=doc_in)
        return DocumentRead.model_validate(updated, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    document_id: UUID,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> None:
    obj = await document_crud.delete(session, id=document_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Document not found")
