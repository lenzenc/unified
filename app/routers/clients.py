from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.authz import Scope, get_advisor_scope, get_scope
from app.common.pagination import PaginatedResponse, PaginationParams
from app.crud.client import client_crud
from app.database import get_session
from app.models.client import ClientCreate, ClientRead, ClientUpdate

router = APIRouter(prefix="/clients", tags=["Clients"])


@router.get("/", response_model=PaginatedResponse[ClientRead])
async def list_clients(
    pagination: PaginationParams = Depends(),
    household_id: Optional[UUID] = None,
    status: Optional[str] = None,
    scope: Scope = Depends(get_scope),
    session: AsyncSession = Depends(get_session),
) -> PaginatedResponse[ClientRead]:
    filters = {"household_id": household_id, "status": status}
    items, total = await client_crud.list(
        session, offset=pagination.offset, limit=pagination.limit, filters=filters, scope=scope
    )
    return PaginatedResponse(
        items=[ClientRead.model_validate(i, from_attributes=True) for i in items],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@router.post("/", response_model=ClientRead, status_code=status.HTTP_201_CREATED)
async def create_client(
    client_in: ClientCreate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> ClientRead:
    try:
        obj = await client_crud.create(session, obj_in=client_in, scope=scope)
        return ClientRead.model_validate(obj, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.get("/{client_id}", response_model=ClientRead)
async def get_client(
    client_id: UUID,
    scope: Scope = Depends(get_scope),
    session: AsyncSession = Depends(get_session),
) -> ClientRead:
    obj = await client_crud.get(session, client_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Client not found")
    return ClientRead.model_validate(obj, from_attributes=True)


@router.patch("/{client_id}", response_model=ClientRead)
async def update_client(
    client_id: UUID,
    client_in: ClientUpdate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> ClientRead:
    obj = await client_crud.get(session, client_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Client not found")
    try:
        updated = await client_crud.update(session, db_obj=obj, obj_in=client_in)
        return ClientRead.model_validate(updated, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_client(
    client_id: UUID,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> None:
    obj = await client_crud.delete(session, id=client_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Client not found")
