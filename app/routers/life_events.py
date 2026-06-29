from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.authz import Scope, get_advisor_scope, get_scope
from app.common.pagination import PaginatedResponse, PaginationParams
from app.crud.life_event import life_event_crud
from app.database import get_session
from app.models.life_event import LifeEventCreate, LifeEventRead, LifeEventUpdate

router = APIRouter(prefix="/life-events", tags=["Life Events"])


@router.get("/", response_model=PaginatedResponse[LifeEventRead])
async def list_life_events(
    pagination: PaginationParams = Depends(),
    household_id: Optional[UUID] = None,
    client_id: Optional[UUID] = None,
    scope: Scope = Depends(get_scope),
    session: AsyncSession = Depends(get_session),
) -> PaginatedResponse[LifeEventRead]:
    filters = {"household_id": household_id, "client_id": client_id}
    items, total = await life_event_crud.list(
        session, offset=pagination.offset, limit=pagination.limit, filters=filters, scope=scope
    )
    return PaginatedResponse(
        items=[LifeEventRead.model_validate(i, from_attributes=True) for i in items],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@router.post("/", response_model=LifeEventRead, status_code=status.HTTP_201_CREATED)
async def create_life_event(
    event_in: LifeEventCreate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> LifeEventRead:
    try:
        obj = await life_event_crud.create(session, obj_in=event_in, scope=scope)
        return LifeEventRead.model_validate(obj, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.get("/{life_event_id}", response_model=LifeEventRead)
async def get_life_event(
    life_event_id: UUID,
    scope: Scope = Depends(get_scope),
    session: AsyncSession = Depends(get_session),
) -> LifeEventRead:
    obj = await life_event_crud.get(session, life_event_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Life event not found")
    return LifeEventRead.model_validate(obj, from_attributes=True)


@router.patch("/{life_event_id}", response_model=LifeEventRead)
async def update_life_event(
    life_event_id: UUID,
    event_in: LifeEventUpdate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> LifeEventRead:
    obj = await life_event_crud.get(session, life_event_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Life event not found")
    try:
        updated = await life_event_crud.update(session, db_obj=obj, obj_in=event_in)
        return LifeEventRead.model_validate(updated, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.delete("/{life_event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_life_event(
    life_event_id: UUID,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> None:
    obj = await life_event_crud.delete(session, id=life_event_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Life event not found")
