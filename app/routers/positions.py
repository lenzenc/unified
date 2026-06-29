from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.authz import Scope, get_advisor_scope, get_scope
from app.common.pagination import PaginatedResponse, PaginationParams
from app.crud.position import position_crud
from app.database import get_session
from app.models.position import PositionCreate, PositionRead, PositionUpdate

router = APIRouter(prefix="/positions", tags=["Positions"])


@router.get("/", response_model=PaginatedResponse[PositionRead])
async def list_positions(
    pagination: PaginationParams = Depends(),
    financial_account_id: Optional[UUID] = None,
    scope: Scope = Depends(get_scope),
    session: AsyncSession = Depends(get_session),
) -> PaginatedResponse[PositionRead]:
    filters = {"financial_account_id": financial_account_id}
    items, total = await position_crud.list(
        session, offset=pagination.offset, limit=pagination.limit, filters=filters, scope=scope
    )
    return PaginatedResponse(
        items=[PositionRead.model_validate(i, from_attributes=True) for i in items],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@router.post("/", response_model=PositionRead, status_code=status.HTTP_201_CREATED)
async def create_position(
    pos_in: PositionCreate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> PositionRead:
    try:
        obj = await position_crud.create(session, obj_in=pos_in, scope=scope)
        return PositionRead.model_validate(obj, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.get("/{position_id}", response_model=PositionRead)
async def get_position(
    position_id: UUID,
    scope: Scope = Depends(get_scope),
    session: AsyncSession = Depends(get_session),
) -> PositionRead:
    obj = await position_crud.get(session, position_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Position not found")
    return PositionRead.model_validate(obj, from_attributes=True)


@router.patch("/{position_id}", response_model=PositionRead)
async def update_position(
    position_id: UUID,
    pos_in: PositionUpdate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> PositionRead:
    obj = await position_crud.get(session, position_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Position not found")
    try:
        updated = await position_crud.update(session, db_obj=obj, obj_in=pos_in)
        return PositionRead.model_validate(updated, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.delete("/{position_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_position(
    position_id: UUID,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> None:
    obj = await position_crud.delete(session, id=position_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Position not found")
