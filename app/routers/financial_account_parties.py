from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.authz import Scope, get_advisor_scope, get_scope
from app.common.pagination import PaginatedResponse, PaginationParams
from app.crud.financial_account_party import financial_account_party_crud
from app.database import get_session
from app.models.financial_account_party import (
    FinancialAccountPartyCreate,
    FinancialAccountPartyRead,
    FinancialAccountPartyUpdate,
)

router = APIRouter(prefix="/financial-account-parties", tags=["Financial Account Parties"])


@router.get("/", response_model=PaginatedResponse[FinancialAccountPartyRead])
async def list_parties(
    pagination: PaginationParams = Depends(),
    financial_account_id: Optional[UUID] = None,
    client_id: Optional[UUID] = None,
    scope: Scope = Depends(get_scope),
    session: AsyncSession = Depends(get_session),
) -> PaginatedResponse[FinancialAccountPartyRead]:
    filters = {"financial_account_id": financial_account_id, "client_id": client_id}
    items, total = await financial_account_party_crud.list(
        session, offset=pagination.offset, limit=pagination.limit, filters=filters, scope=scope
    )
    return PaginatedResponse(
        items=[FinancialAccountPartyRead.model_validate(i, from_attributes=True) for i in items],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@router.post("/", response_model=FinancialAccountPartyRead, status_code=status.HTTP_201_CREATED)
async def create_party(
    party_in: FinancialAccountPartyCreate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> FinancialAccountPartyRead:
    try:
        obj = await financial_account_party_crud.create(session, obj_in=party_in, scope=scope)
        return FinancialAccountPartyRead.model_validate(obj, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.get("/{party_id}", response_model=FinancialAccountPartyRead)
async def get_party(
    party_id: UUID,
    scope: Scope = Depends(get_scope),
    session: AsyncSession = Depends(get_session),
) -> FinancialAccountPartyRead:
    obj = await financial_account_party_crud.get(session, party_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Account party not found")
    return FinancialAccountPartyRead.model_validate(obj, from_attributes=True)


@router.patch("/{party_id}", response_model=FinancialAccountPartyRead)
async def update_party(
    party_id: UUID,
    party_in: FinancialAccountPartyUpdate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> FinancialAccountPartyRead:
    obj = await financial_account_party_crud.get(session, party_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Account party not found")
    try:
        updated = await financial_account_party_crud.update(session, db_obj=obj, obj_in=party_in)
        return FinancialAccountPartyRead.model_validate(updated, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.delete("/{party_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_party(
    party_id: UUID,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> None:
    obj = await financial_account_party_crud.delete(session, id=party_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Account party not found")
