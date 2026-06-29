from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.authz import Scope, get_advisor_scope
from app.common.pagination import PaginatedResponse, PaginationParams
from app.crud.interaction import interaction_crud
from app.database import get_session
from app.models.interaction import InteractionCreate, InteractionRead, InteractionUpdate

router = APIRouter(prefix="/interactions", tags=["Interactions"])

# Interactions contain internal advisor notes — advisor-only access this pass.


@router.get("/", response_model=PaginatedResponse[InteractionRead])
async def list_interactions(
    pagination: PaginationParams = Depends(),
    household_id: Optional[UUID] = None,
    client_id: Optional[UUID] = None,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> PaginatedResponse[InteractionRead]:
    filters = {"household_id": household_id, "client_id": client_id}
    items, total = await interaction_crud.list(
        session, offset=pagination.offset, limit=pagination.limit, filters=filters, scope=scope
    )
    return PaginatedResponse(
        items=[InteractionRead.model_validate(i, from_attributes=True) for i in items],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@router.post("/", response_model=InteractionRead, status_code=status.HTTP_201_CREATED)
async def create_interaction(
    interaction_in: InteractionCreate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> InteractionRead:
    try:
        obj = await interaction_crud.create(session, obj_in=interaction_in, scope=scope)
        return InteractionRead.model_validate(obj, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.get("/{interaction_id}", response_model=InteractionRead)
async def get_interaction(
    interaction_id: UUID,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> InteractionRead:
    obj = await interaction_crud.get(session, interaction_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return InteractionRead.model_validate(obj, from_attributes=True)


@router.patch("/{interaction_id}", response_model=InteractionRead)
async def update_interaction(
    interaction_id: UUID,
    interaction_in: InteractionUpdate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> InteractionRead:
    obj = await interaction_crud.get(session, interaction_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Interaction not found")
    try:
        updated = await interaction_crud.update(session, db_obj=obj, obj_in=interaction_in)
        return InteractionRead.model_validate(updated, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.delete("/{interaction_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_interaction(
    interaction_id: UUID,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> None:
    obj = await interaction_crud.delete(session, id=interaction_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Interaction not found")
