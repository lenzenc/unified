from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.authz import Scope, get_advisor_scope
from app.common.pagination import PaginatedResponse, PaginationParams
from app.crud.practice import practice_crud
from app.database import get_session
from app.models.advisor import Advisor, AdvisorRead
from app.models.enums import RecordStatus
from app.models.practice import Practice, PracticeCreate, PracticeRead, PracticeUpdate

router = APIRouter(prefix="/practices", tags=["Practices"])


@router.get("/", response_model=PaginatedResponse[PracticeRead])
async def list_practices(
    pagination: PaginationParams = Depends(),
    status: Optional[RecordStatus] = None,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> PaginatedResponse[PracticeRead]:
    filters = {"status": status}
    items, total = await practice_crud.list(
        session, offset=pagination.offset, limit=pagination.limit, filters=filters, scope=scope
    )
    return PaginatedResponse(
        items=[PracticeRead.model_validate(i, from_attributes=True) for i in items],
        total=total, limit=pagination.limit, offset=pagination.offset,
    )


@router.post("/", response_model=PracticeRead, status_code=status.HTTP_201_CREATED)
async def create_practice(
    practice_in: PracticeCreate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> PracticeRead:
    try:
        obj = await practice_crud.create(session, obj_in=practice_in, scope=scope)
        return PracticeRead.model_validate(obj, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.get("/{practice_id}", response_model=PracticeRead)
async def get_practice(
    practice_id: UUID,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> PracticeRead:
    obj = await practice_crud.get(session, practice_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Practice not found")
    return PracticeRead.model_validate(obj, from_attributes=True)


@router.patch("/{practice_id}", response_model=PracticeRead)
async def update_practice(
    practice_id: UUID,
    practice_in: PracticeUpdate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> PracticeRead:
    obj = await practice_crud.get(session, practice_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Practice not found")
    try:
        updated = await practice_crud.update(session, db_obj=obj, obj_in=practice_in)
        return PracticeRead.model_validate(updated, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.delete("/{practice_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_practice(
    practice_id: UUID,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> None:
    obj = await practice_crud.delete(session, id=practice_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Practice not found")


# Nested reads

@router.get("/{practice_id}/advisors", response_model=PaginatedResponse[AdvisorRead])
async def list_practice_advisors(
    practice_id: UUID,
    pagination: PaginationParams = Depends(),
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> PaginatedResponse[AdvisorRead]:
    parent = await practice_crud.get(session, practice_id, scope=scope)
    if parent is None:
        raise HTTPException(status_code=404, detail="Practice not found")
    stmt = select(Advisor).where(
        Advisor.practice_id == practice_id,
        Advisor.firm_id == scope.firm_id,
    )
    total: int = (await session.execute(select(func.count()).select_from(stmt.subquery()))).scalar_one()
    rows = (await session.execute(stmt.offset(pagination.offset).limit(pagination.limit))).scalars().all()
    return PaginatedResponse(
        items=[AdvisorRead.model_validate(r, from_attributes=True) for r in rows],
        total=total, limit=pagination.limit, offset=pagination.offset,
    )
