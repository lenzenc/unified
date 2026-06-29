from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.authz import Scope, get_advisor_scope
from app.common.pagination import PaginatedResponse, PaginationParams
from app.crud.advisor import advisor_crud
from app.database import get_session
from app.models.advisor import Advisor, AdvisorCreate, AdvisorRead, AdvisorUpdate
from app.models.advisor_assignment import AdvisorAssignment, AdvisorAssignmentRead
from app.models.enums import RecordStatus

router = APIRouter(prefix="/advisors", tags=["Advisors"])


@router.get("/", response_model=PaginatedResponse[AdvisorRead])
async def list_advisors(
    pagination: PaginationParams = Depends(),
    practice_id: Optional[UUID] = None,
    status: Optional[RecordStatus] = None,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> PaginatedResponse[AdvisorRead]:
    filters = {"practice_id": practice_id, "status": status}
    items, total = await advisor_crud.list(
        session, offset=pagination.offset, limit=pagination.limit, filters=filters, scope=scope
    )
    return PaginatedResponse(
        items=[AdvisorRead.model_validate(i, from_attributes=True) for i in items],
        total=total, limit=pagination.limit, offset=pagination.offset,
    )


@router.post("/", response_model=AdvisorRead, status_code=status.HTTP_201_CREATED)
async def create_advisor(
    advisor_in: AdvisorCreate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> AdvisorRead:
    try:
        obj = await advisor_crud.create(session, obj_in=advisor_in, scope=scope)
        return AdvisorRead.model_validate(obj, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.get("/{advisor_id}", response_model=AdvisorRead)
async def get_advisor(
    advisor_id: UUID,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> AdvisorRead:
    obj = await advisor_crud.get(session, advisor_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Advisor not found")
    return AdvisorRead.model_validate(obj, from_attributes=True)


@router.patch("/{advisor_id}", response_model=AdvisorRead)
async def update_advisor(
    advisor_id: UUID,
    advisor_in: AdvisorUpdate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> AdvisorRead:
    obj = await advisor_crud.get(session, advisor_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Advisor not found")
    try:
        updated = await advisor_crud.update(session, db_obj=obj, obj_in=advisor_in)
        return AdvisorRead.model_validate(updated, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.delete("/{advisor_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_advisor(
    advisor_id: UUID,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> None:
    obj = await advisor_crud.delete(session, id=advisor_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Advisor not found")


# Nested reads

@router.get("/{advisor_id}/assignments", response_model=PaginatedResponse[AdvisorAssignmentRead])
async def list_advisor_assignments(
    advisor_id: UUID,
    pagination: PaginationParams = Depends(),
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> PaginatedResponse[AdvisorAssignmentRead]:
    # Verify the advisor exists and is in the same firm
    parent = await advisor_crud.get(session, advisor_id, scope=scope)
    if parent is None:
        raise HTTPException(status_code=404, detail="Advisor not found")
    stmt = select(AdvisorAssignment).where(
        AdvisorAssignment.advisor_id == advisor_id,
        AdvisorAssignment.firm_id == scope.firm_id,
    )
    total: int = (await session.execute(select(func.count()).select_from(stmt.subquery()))).scalar_one()
    rows = (await session.execute(stmt.offset(pagination.offset).limit(pagination.limit))).scalars().all()
    return PaginatedResponse(
        items=[AdvisorAssignmentRead.model_validate(r, from_attributes=True) for r in rows],
        total=total, limit=pagination.limit, offset=pagination.offset,
    )
