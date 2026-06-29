from typing import Annotated, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.authz import Scope, apply_scope, get_advisor_scope, get_scope
from app.common.pagination import PaginatedResponse, PaginationParams
from app.crud.base import ScopeStrategy
from app.crud.household import household_crud
from app.database import get_session
from app.models.advisor import Advisor, AdvisorRead
from app.models.advisor_assignment import AdvisorAssignment
from app.models.client import Client, ClientRead
from app.models.financial_account import FinancialAccount, FinancialAccountRead
from app.models.household import Household, HouseholdCreate, HouseholdRead, HouseholdUpdate

router = APIRouter(prefix="/households", tags=["Households"])


@router.get("/", response_model=PaginatedResponse[HouseholdRead])
async def list_households(
    pagination: PaginationParams = Depends(),
    status: Optional[str] = None,
    scope: Scope = Depends(get_scope),
    session: AsyncSession = Depends(get_session),
) -> PaginatedResponse[HouseholdRead]:
    filters = {"status": status}
    items, total = await household_crud.list(
        session, offset=pagination.offset, limit=pagination.limit, filters=filters, scope=scope
    )
    return PaginatedResponse(
        items=[HouseholdRead.model_validate(i, from_attributes=True) for i in items],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@router.post("/", response_model=HouseholdRead, status_code=status.HTTP_201_CREATED)
async def create_household(
    household_in: HouseholdCreate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> HouseholdRead:
    try:
        obj = await household_crud.create(session, obj_in=household_in, scope=scope)
        return HouseholdRead.model_validate(obj, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.get("/{household_id}", response_model=HouseholdRead)
async def get_household(
    household_id: UUID,
    scope: Scope = Depends(get_scope),
    session: AsyncSession = Depends(get_session),
) -> HouseholdRead:
    obj = await household_crud.get(session, household_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Household not found")
    return HouseholdRead.model_validate(obj, from_attributes=True)


@router.patch("/{household_id}", response_model=HouseholdRead)
async def update_household(
    household_id: UUID,
    household_in: HouseholdUpdate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> HouseholdRead:
    obj = await household_crud.get(session, household_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Household not found")
    try:
        updated = await household_crud.update(session, db_obj=obj, obj_in=household_in)
        return HouseholdRead.model_validate(updated, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.delete("/{household_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_household(
    household_id: UUID,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> None:
    obj = await household_crud.delete(session, id=household_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Household not found")


# Nested reads — parent checked in scope first, then child filtered

@router.get("/{household_id}/clients", response_model=PaginatedResponse[ClientRead])
async def list_household_clients(
    household_id: UUID,
    pagination: PaginationParams = Depends(),
    scope: Scope = Depends(get_scope),
    session: AsyncSession = Depends(get_session),
) -> PaginatedResponse[ClientRead]:
    parent = await household_crud.get(session, household_id, scope=scope)
    if parent is None:
        raise HTTPException(status_code=404, detail="Household not found")
    stmt = select(Client).where(Client.household_id == household_id)
    stmt = apply_scope(stmt, Client, ScopeStrategy.CLIENT, scope)
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total: int = (await session.execute(count_stmt)).scalar_one()
    rows = (await session.execute(stmt.offset(pagination.offset).limit(pagination.limit))).scalars().all()
    return PaginatedResponse(
        items=[ClientRead.model_validate(r, from_attributes=True) for r in rows],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@router.get("/{household_id}/financial-accounts", response_model=PaginatedResponse[FinancialAccountRead])
async def list_household_accounts(
    household_id: UUID,
    pagination: PaginationParams = Depends(),
    scope: Scope = Depends(get_scope),
    session: AsyncSession = Depends(get_session),
) -> PaginatedResponse[FinancialAccountRead]:
    parent = await household_crud.get(session, household_id, scope=scope)
    if parent is None:
        raise HTTPException(status_code=404, detail="Household not found")
    stmt = select(FinancialAccount).where(FinancialAccount.household_id == household_id)
    stmt = apply_scope(stmt, FinancialAccount, ScopeStrategy.HOUSEHOLD, scope)
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total: int = (await session.execute(count_stmt)).scalar_one()
    rows = (await session.execute(stmt.offset(pagination.offset).limit(pagination.limit))).scalars().all()
    return PaginatedResponse(
        items=[FinancialAccountRead.model_validate(r, from_attributes=True) for r in rows],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@router.get("/{household_id}/advisors", response_model=PaginatedResponse[AdvisorRead])
async def list_household_advisors(
    household_id: UUID,
    pagination: PaginationParams = Depends(),
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> PaginatedResponse[AdvisorRead]:
    """Return the advisor team assigned to this household (advisor-only)."""
    parent = await household_crud.get(session, household_id, scope=scope)
    if parent is None:
        raise HTTPException(status_code=404, detail="Household not found")
    stmt = (
        select(Advisor)
        .join(AdvisorAssignment, AdvisorAssignment.advisor_id == Advisor.id)
        .where(
            AdvisorAssignment.household_id == household_id,
            Advisor.firm_id == scope.firm_id,
        )
    )
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total: int = (await session.execute(count_stmt)).scalar_one()
    rows = (await session.execute(stmt.offset(pagination.offset).limit(pagination.limit))).scalars().all()
    return PaginatedResponse(
        items=[AdvisorRead.model_validate(r, from_attributes=True) for r in rows],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )
