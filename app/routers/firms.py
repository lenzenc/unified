from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.authz import Scope, get_advisor_scope
from app.common.pagination import PaginatedResponse, PaginationParams
from app.crud.firm import firm_crud
from app.database import get_session
from app.models.advisor import Advisor, AdvisorRead
from app.models.enums import FirmType, RecordStatus
from app.models.firm import Firm, FirmCreate, FirmRead, FirmUpdate
from app.models.household import Household, HouseholdRead
from app.models.practice import Practice, PracticeRead

router = APIRouter(prefix="/firms", tags=["Firms"])


@router.get("/", response_model=PaginatedResponse[FirmRead])
async def list_firms(
    pagination: PaginationParams = Depends(),
    status: Optional[RecordStatus] = None,
    firm_type: Optional[FirmType] = None,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> PaginatedResponse[FirmRead]:
    filters = {"status": status, "firm_type": firm_type}
    items, total = await firm_crud.list(
        session, offset=pagination.offset, limit=pagination.limit, filters=filters, scope=scope
    )
    return PaginatedResponse(
        items=[FirmRead.model_validate(i, from_attributes=True) for i in items],
        total=total, limit=pagination.limit, offset=pagination.offset,
    )


@router.post("/", response_model=FirmRead, status_code=status.HTTP_201_CREATED)
async def create_firm(
    firm_in: FirmCreate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> FirmRead:
    try:
        # Firm creation does not use scope stamping (firm has no firm_id column).
        obj = await firm_crud.create(session, obj_in=firm_in)
        return FirmRead.model_validate(obj, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.get("/{firm_id}", response_model=FirmRead)
async def get_firm(
    firm_id: UUID,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> FirmRead:
    obj = await firm_crud.get(session, firm_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Firm not found")
    return FirmRead.model_validate(obj, from_attributes=True)


@router.patch("/{firm_id}", response_model=FirmRead)
async def update_firm(
    firm_id: UUID,
    firm_in: FirmUpdate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> FirmRead:
    obj = await firm_crud.get(session, firm_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Firm not found")
    try:
        updated = await firm_crud.update(session, db_obj=obj, obj_in=firm_in)
        return FirmRead.model_validate(updated, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.delete("/{firm_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_firm(
    firm_id: UUID,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> None:
    obj = await firm_crud.delete(session, id=firm_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Firm not found")


# Nested reads — all advisor-only; firm must equal scope.firm_id

@router.get("/{firm_id}/practices", response_model=PaginatedResponse[PracticeRead])
async def list_firm_practices(
    firm_id: UUID,
    pagination: PaginationParams = Depends(),
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> PaginatedResponse[PracticeRead]:
    if firm_id != scope.firm_id:
        raise HTTPException(status_code=404, detail="Firm not found")
    stmt = select(Practice).where(Practice.firm_id == firm_id)
    total: int = (await session.execute(select(func.count()).select_from(stmt.subquery()))).scalar_one()
    rows = (await session.execute(stmt.offset(pagination.offset).limit(pagination.limit))).scalars().all()
    return PaginatedResponse(
        items=[PracticeRead.model_validate(r, from_attributes=True) for r in rows],
        total=total, limit=pagination.limit, offset=pagination.offset,
    )


@router.get("/{firm_id}/advisors", response_model=PaginatedResponse[AdvisorRead])
async def list_firm_advisors(
    firm_id: UUID,
    pagination: PaginationParams = Depends(),
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> PaginatedResponse[AdvisorRead]:
    if firm_id != scope.firm_id:
        raise HTTPException(status_code=404, detail="Firm not found")
    stmt = select(Advisor).where(Advisor.firm_id == firm_id)
    total: int = (await session.execute(select(func.count()).select_from(stmt.subquery()))).scalar_one()
    rows = (await session.execute(stmt.offset(pagination.offset).limit(pagination.limit))).scalars().all()
    return PaginatedResponse(
        items=[AdvisorRead.model_validate(r, from_attributes=True) for r in rows],
        total=total, limit=pagination.limit, offset=pagination.offset,
    )


@router.get("/{firm_id}/households", response_model=PaginatedResponse[HouseholdRead])
async def list_firm_households(
    firm_id: UUID,
    pagination: PaginationParams = Depends(),
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> PaginatedResponse[HouseholdRead]:
    if firm_id != scope.firm_id:
        raise HTTPException(status_code=404, detail="Firm not found")
    # Further filtered to only households in this advisor's assignment set
    stmt = select(Household).where(
        Household.firm_id == firm_id,
        Household.id.in_(scope.household_ids),
    )
    total: int = (await session.execute(select(func.count()).select_from(stmt.subquery()))).scalar_one()
    rows = (await session.execute(stmt.offset(pagination.offset).limit(pagination.limit))).scalars().all()
    return PaginatedResponse(
        items=[HouseholdRead.model_validate(r, from_attributes=True) for r in rows],
        total=total, limit=pagination.limit, offset=pagination.offset,
    )
