from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.authz import Scope, get_advisor_scope, get_scope
from app.common.pagination import PaginatedResponse, PaginationParams
from app.crud.relationship import relationship_crud
from app.database import get_session
from app.models.relationship import RelationshipCreate, RelationshipRead, RelationshipUpdate

router = APIRouter(prefix="/relationships", tags=["Relationships"])


@router.get("/", response_model=PaginatedResponse[RelationshipRead])
async def list_relationships(
    pagination: PaginationParams = Depends(),
    household_id: Optional[UUID] = None,
    from_client_id: Optional[UUID] = None,
    scope: Scope = Depends(get_scope),
    session: AsyncSession = Depends(get_session),
) -> PaginatedResponse[RelationshipRead]:
    filters = {"household_id": household_id, "from_client_id": from_client_id}
    items, total = await relationship_crud.list(
        session, offset=pagination.offset, limit=pagination.limit, filters=filters, scope=scope
    )
    return PaginatedResponse(
        items=[RelationshipRead.model_validate(i, from_attributes=True) for i in items],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@router.post("/", response_model=RelationshipRead, status_code=status.HTTP_201_CREATED)
async def create_relationship(
    rel_in: RelationshipCreate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> RelationshipRead:
    try:
        obj = await relationship_crud.create(session, obj_in=rel_in, scope=scope)
        return RelationshipRead.model_validate(obj, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.get("/{relationship_id}", response_model=RelationshipRead)
async def get_relationship(
    relationship_id: UUID,
    scope: Scope = Depends(get_scope),
    session: AsyncSession = Depends(get_session),
) -> RelationshipRead:
    obj = await relationship_crud.get(session, relationship_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Relationship not found")
    return RelationshipRead.model_validate(obj, from_attributes=True)


@router.patch("/{relationship_id}", response_model=RelationshipRead)
async def update_relationship(
    relationship_id: UUID,
    rel_in: RelationshipUpdate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> RelationshipRead:
    obj = await relationship_crud.get(session, relationship_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Relationship not found")
    try:
        updated = await relationship_crud.update(session, db_obj=obj, obj_in=rel_in)
        return RelationshipRead.model_validate(updated, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.delete("/{relationship_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_relationship(
    relationship_id: UUID,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> None:
    obj = await relationship_crud.delete(session, id=relationship_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Relationship not found")
