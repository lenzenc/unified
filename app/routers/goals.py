from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.authz import Scope, get_advisor_scope, get_scope
from app.common.pagination import PaginatedResponse, PaginationParams
from app.crud.goal import goal_crud
from app.database import get_session
from app.models.goal import GoalCreate, GoalRead, GoalUpdate

router = APIRouter(prefix="/goals", tags=["Goals"])


@router.get("/", response_model=PaginatedResponse[GoalRead])
async def list_goals(
    pagination: PaginationParams = Depends(),
    household_id: Optional[UUID] = None,
    client_id: Optional[UUID] = None,
    status: Optional[str] = None,
    scope: Scope = Depends(get_scope),
    session: AsyncSession = Depends(get_session),
) -> PaginatedResponse[GoalRead]:
    filters = {"household_id": household_id, "client_id": client_id, "status": status}
    items, total = await goal_crud.list(
        session, offset=pagination.offset, limit=pagination.limit, filters=filters, scope=scope
    )
    return PaginatedResponse(
        items=[GoalRead.model_validate(i, from_attributes=True) for i in items],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@router.post("/", response_model=GoalRead, status_code=status.HTTP_201_CREATED)
async def create_goal(
    goal_in: GoalCreate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> GoalRead:
    try:
        obj = await goal_crud.create(session, obj_in=goal_in, scope=scope)
        return GoalRead.model_validate(obj, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.get("/{goal_id}", response_model=GoalRead)
async def get_goal(
    goal_id: UUID,
    scope: Scope = Depends(get_scope),
    session: AsyncSession = Depends(get_session),
) -> GoalRead:
    obj = await goal_crud.get(session, goal_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Goal not found")
    return GoalRead.model_validate(obj, from_attributes=True)


@router.patch("/{goal_id}", response_model=GoalRead)
async def update_goal(
    goal_id: UUID,
    goal_in: GoalUpdate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> GoalRead:
    obj = await goal_crud.get(session, goal_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Goal not found")
    try:
        updated = await goal_crud.update(session, db_obj=obj, obj_in=goal_in)
        return GoalRead.model_validate(updated, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.delete("/{goal_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_goal(
    goal_id: UUID,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> None:
    obj = await goal_crud.delete(session, id=goal_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Goal not found")
