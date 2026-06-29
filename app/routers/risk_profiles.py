from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.authz import Scope, get_advisor_scope, get_scope
from app.common.pagination import PaginatedResponse, PaginationParams
from app.crud.risk_profile import risk_profile_crud
from app.database import get_session
from app.models.risk_profile import RiskProfileCreate, RiskProfileRead, RiskProfileUpdate

router = APIRouter(prefix="/risk-profiles", tags=["Risk Profiles"])


@router.get("/", response_model=PaginatedResponse[RiskProfileRead])
async def list_risk_profiles(
    pagination: PaginationParams = Depends(),
    client_id: Optional[UUID] = None,
    scope: Scope = Depends(get_scope),
    session: AsyncSession = Depends(get_session),
) -> PaginatedResponse[RiskProfileRead]:
    filters = {"client_id": client_id}
    items, total = await risk_profile_crud.list(
        session, offset=pagination.offset, limit=pagination.limit, filters=filters, scope=scope
    )
    return PaginatedResponse(
        items=[RiskProfileRead.model_validate(i, from_attributes=True) for i in items],
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )


@router.post("/", response_model=RiskProfileRead, status_code=status.HTTP_201_CREATED)
async def create_risk_profile(
    rp_in: RiskProfileCreate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> RiskProfileRead:
    try:
        obj = await risk_profile_crud.create(session, obj_in=rp_in, scope=scope)
        return RiskProfileRead.model_validate(obj, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.get("/{risk_profile_id}", response_model=RiskProfileRead)
async def get_risk_profile(
    risk_profile_id: UUID,
    scope: Scope = Depends(get_scope),
    session: AsyncSession = Depends(get_session),
) -> RiskProfileRead:
    obj = await risk_profile_crud.get(session, risk_profile_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Risk profile not found")
    return RiskProfileRead.model_validate(obj, from_attributes=True)


@router.patch("/{risk_profile_id}", response_model=RiskProfileRead)
async def update_risk_profile(
    risk_profile_id: UUID,
    rp_in: RiskProfileUpdate,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> RiskProfileRead:
    obj = await risk_profile_crud.get(session, risk_profile_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Risk profile not found")
    try:
        updated = await risk_profile_crud.update(session, db_obj=obj, obj_in=rp_in)
        return RiskProfileRead.model_validate(updated, from_attributes=True)
    except IntegrityError as exc:
        raise HTTPException(status_code=409, detail=str(exc.orig)) from exc


@router.delete("/{risk_profile_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_risk_profile(
    risk_profile_id: UUID,
    scope: Scope = Depends(get_advisor_scope),
    session: AsyncSession = Depends(get_session),
) -> None:
    obj = await risk_profile_crud.delete(session, id=risk_profile_id, scope=scope)
    if obj is None:
        raise HTTPException(status_code=404, detail="Risk profile not found")
