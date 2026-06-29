from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.authz import Scope, get_advisor_scope
from app.common.pagination import PaginatedResponse, PaginationParams
from app.crud.advisor_assignment import advisor_assignment_crud
from app.database import get_session
from app.models.advisor_assignment import (
    AdvisorAssignmentCreate,
    AdvisorAssignmentRead,
    AdvisorAssignmentUpdate,
)
from app.models.enums import AdvisorRole

router = APIRouter(prefix="/advisor-assignments", tags=["Advisor Assignments"])


@router.get("/", response_model=PaginatedResponse[AdvisorAssignmentRead])
async def list_assignments(
    pagination: PaginationParams = Depends(),
    advisor_id: Optional[UUID] = None,
    household_id: Optional[UUID] = None,
    client_id: Optional[UUID] = None,
    role: Optional[AdvisorRole] = None,
    is_primary: Optional[bool] = None,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> PaginatedResponse[AdvisorAssignmentRead]:
    filters = {
        "advisor_id": advisor_id,
        "household_id": household_id,
        "client_id": client_id,
        "role": role,
        "is_primary": is_primary,
    }
    items, total = await advisor_assignment_crud.list(
        session, offset=pagination.offset, limit=pagination.limit, filters=filters, scope=scope
    )
    return PaginatedResponse(
        items=[AdvisorAssignmentRead.model_validate(i, from_attributes=True) for i in items],
        total=total, limit=pagination.limit, offset=pagination.offset,
    )


@router.post("/", response_model=AdvisorAssignmentRead, status_code=status.HTTP_201_CREATED)
async def create_assignment(
    assignment_in: AdvisorAssignmentCreate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> AdvisorAssignmentRead:
    try:
        obj = await advisor_assignment_crud.create(session, obj_in=assignment_in, scope=scope)
        return AdvisorAssignmentRead.model_validate(obj, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.get("/{assignment_id}", response_model=AdvisorAssignmentRead)
async def get_assignment(
    assignment_id: UUID,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> AdvisorAssignmentRead:
    obj = await advisor_assignment_crud.get(session, assignment_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Advisor assignment not found")
    return AdvisorAssignmentRead.model_validate(obj, from_attributes=True)


@router.patch("/{assignment_id}", response_model=AdvisorAssignmentRead)
async def update_assignment(
    assignment_id: UUID,
    assignment_in: AdvisorAssignmentUpdate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> AdvisorAssignmentRead:
    obj = await advisor_assignment_crud.get(session, assignment_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Advisor assignment not found")
    try:
        updated = await advisor_assignment_crud.update(session, db_obj=obj, obj_in=assignment_in)
        return AdvisorAssignmentRead.model_validate(updated, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.delete("/{assignment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_assignment(
    assignment_id: UUID,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> None:
    obj = await advisor_assignment_crud.delete(session, id=assignment_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Advisor assignment not found")
