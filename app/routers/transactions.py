from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.authz import Scope, get_advisor_scope, get_scope
from app.common.pagination import PaginatedResponse, PaginationParams
from app.crud.transaction import transaction_crud
from app.database import get_session
from app.models.transaction import TransactionCreate, TransactionRead, TransactionUpdate

router = APIRouter(prefix="/transactions", tags=["Transactions"])


@router.get("/", response_model=PaginatedResponse[TransactionRead])
async def list_transactions(
    pagination: PaginationParams = Depends(),
    financial_account_id: Optional[UUID] = None,
    transaction_type: Optional[str] = None,
    scope: Scope = Depends(get_scope),
    session: AsyncSession = Depends(get_session),
) -> PaginatedResponse[TransactionRead]:
    filters = {
        "financial_account_id": financial_account_id,
        "transaction_type": transaction_type,
    }
    items, total = await transaction_crud.list(
        session, offset=pagination.offset, limit=pagination.limit, filters=filters, scope=scope
    )
    return PaginatedResponse(
        items=[TransactionRead.model_validate(i, from_attributes=True) for i in items],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@router.post("/", response_model=TransactionRead, status_code=status.HTTP_201_CREATED)
async def create_transaction(
    txn_in: TransactionCreate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> TransactionRead:
    try:
        obj = await transaction_crud.create(session, obj_in=txn_in, scope=scope)
        return TransactionRead.model_validate(obj, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.get("/{transaction_id}", response_model=TransactionRead)
async def get_transaction(
    transaction_id: UUID,
    scope: Scope = Depends(get_scope),
    session: AsyncSession = Depends(get_session),
) -> TransactionRead:
    obj = await transaction_crud.get(session, transaction_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return TransactionRead.model_validate(obj, from_attributes=True)


@router.patch("/{transaction_id}", response_model=TransactionRead)
async def update_transaction(
    transaction_id: UUID,
    txn_in: TransactionUpdate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> TransactionRead:
    obj = await transaction_crud.get(session, transaction_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
    try:
        updated = await transaction_crud.update(session, db_obj=obj, obj_in=txn_in)
        return TransactionRead.model_validate(updated, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.delete("/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_transaction(
    transaction_id: UUID,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> None:
    obj = await transaction_crud.delete(session, id=transaction_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Transaction not found")
