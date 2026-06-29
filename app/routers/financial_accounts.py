from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.authz import Scope, get_advisor_scope, get_scope
from app.common.pagination import PaginatedResponse, PaginationParams
from app.crud.financial_account import financial_account_crud
from app.database import get_session
from app.models.financial_account import (
    FinancialAccount,
    FinancialAccountCreate,
    FinancialAccountRead,
    FinancialAccountUpdate,
)
from app.models.position import Position, PositionRead
from app.models.transaction import Transaction, TransactionRead

router = APIRouter(prefix="/financial-accounts", tags=["Financial Accounts"])


@router.get("/", response_model=PaginatedResponse[FinancialAccountRead])
async def list_financial_accounts(
    pagination: PaginationParams = Depends(),
    household_id: Optional[UUID] = None,
    account_type: Optional[str] = None,
    status: Optional[str] = None,
    scope: Scope = Depends(get_scope),
    session: AsyncSession = Depends(get_session),
) -> PaginatedResponse[FinancialAccountRead]:
    filters = {"household_id": household_id, "account_type": account_type, "status": status}
    items, total = await financial_account_crud.list(
        session, offset=pagination.offset, limit=pagination.limit, filters=filters, scope=scope
    )
    return PaginatedResponse(
        items=[FinancialAccountRead.model_validate(i, from_attributes=True) for i in items],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@router.post("/", response_model=FinancialAccountRead, status_code=status.HTTP_201_CREATED)
async def create_financial_account(
    acct_in: FinancialAccountCreate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> FinancialAccountRead:
    try:
        obj = await financial_account_crud.create(session, obj_in=acct_in, scope=scope)
        return FinancialAccountRead.model_validate(obj, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.get("/{account_id}", response_model=FinancialAccountRead)
async def get_financial_account(
    account_id: UUID,
    scope: Scope = Depends(get_scope),
    session: AsyncSession = Depends(get_session),
) -> FinancialAccountRead:
    obj = await financial_account_crud.get(session, account_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Financial account not found")
    return FinancialAccountRead.model_validate(obj, from_attributes=True)


@router.patch("/{account_id}", response_model=FinancialAccountRead)
async def update_financial_account(
    account_id: UUID,
    acct_in: FinancialAccountUpdate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> FinancialAccountRead:
    obj = await financial_account_crud.get(session, account_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Financial account not found")
    try:
        updated = await financial_account_crud.update(session, db_obj=obj, obj_in=acct_in)
        return FinancialAccountRead.model_validate(updated, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.delete("/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_financial_account(
    account_id: UUID,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> None:
    obj = await financial_account_crud.delete(session, id=account_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Financial account not found")


# Nested reads — parent account must be in scope first

@router.get("/{account_id}/positions", response_model=PaginatedResponse[PositionRead])
async def list_account_positions(
    account_id: UUID,
    pagination: PaginationParams = Depends(),
    scope: Scope = Depends(get_scope),
    session: AsyncSession = Depends(get_session),
) -> PaginatedResponse[PositionRead]:
    parent = await financial_account_crud.get(session, account_id, scope=scope)
    if parent is None:
        raise HTTPException(status_code=404, detail="Financial account not found")
    stmt = select(Position).where(
        Position.financial_account_id == account_id,
        Position.firm_id == scope.firm_id,
    )
    total: int = (await session.execute(select(func.count()).select_from(stmt.subquery()))).scalar_one()
    rows = (await session.execute(stmt.offset(pagination.offset).limit(pagination.limit))).scalars().all()
    return PaginatedResponse(
        items=[PositionRead.model_validate(r, from_attributes=True) for r in rows],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@router.get("/{account_id}/transactions", response_model=PaginatedResponse[TransactionRead])
async def list_account_transactions(
    account_id: UUID,
    pagination: PaginationParams = Depends(),
    scope: Scope = Depends(get_scope),
    session: AsyncSession = Depends(get_session),
) -> PaginatedResponse[TransactionRead]:
    parent = await financial_account_crud.get(session, account_id, scope=scope)
    if parent is None:
        raise HTTPException(status_code=404, detail="Financial account not found")
    stmt = select(Transaction).where(
        Transaction.financial_account_id == account_id,
        Transaction.firm_id == scope.firm_id,
    )
    total: int = (await session.execute(select(func.count()).select_from(stmt.subquery()))).scalar_one()
    rows = (await session.execute(stmt.offset(pagination.offset).limit(pagination.limit))).scalars().all()
    return PaginatedResponse(
        items=[TransactionRead.model_validate(r, from_attributes=True) for r in rows],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )
