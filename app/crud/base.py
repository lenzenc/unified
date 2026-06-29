from __future__ import annotations

from enum import Enum
from typing import TYPE_CHECKING, Any, Generic, Optional, Type, TypeVar
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import SQLModel

if TYPE_CHECKING:
    from app.authz import Scope

ModelType = TypeVar("ModelType", bound=SQLModel)
CreateSchemaType = TypeVar("CreateSchemaType", bound=SQLModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=SQLModel)


class ScopeStrategy(str, Enum):
    """Enum that controls how a resource is row-filtered against a Scope."""
    SELF_FIRM = "SELF_FIRM"               # the Firm row itself: id == scope.firm_id
    FIRM_ONLY = "FIRM_ONLY"               # firm_id == scope.firm_id
    HOUSEHOLD_SELF = "HOUSEHOLD_SELF"     # firm_id == .. AND id ∈ H
    HOUSEHOLD = "HOUSEHOLD"               # firm_id == .. AND household_id ∈ H
    CLIENT = "CLIENT"                     # firm_id == .. AND (household_id ∈ H OR id ∈ C)
    HOUSEHOLD_OR_CLIENT = "HOUSEHOLD_OR_CLIENT"  # firm_id == .. AND (household_id ∈ H OR client_id ∈ C)
    CLIENT_ONLY = "CLIENT_ONLY"           # firm_id == .. AND client_id ∈ C
    ACCOUNT_JOIN = "ACCOUNT_JOIN"         # firm_id == .. AND financial_account_id ∈ A
    RELATIONSHIP = "RELATIONSHIP"         # firm_id == .. AND (household_id ∈ H OR from/to_client_id ∈ C)


class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    # Subclasses override this to declare how rows are scoped.
    scope_strategy: ScopeStrategy = ScopeStrategy.FIRM_ONLY

    def __init__(self, model: Type[ModelType]) -> None:
        self.model = model

    async def get(
        self,
        session: AsyncSession,
        id: UUID,
        *,
        scope: Scope | None = None,
    ) -> Optional[ModelType]:
        obj = await session.get(self.model, id)
        if obj is None:
            return None
        if scope is not None:
            from app.authz import in_scope  # lazy — prevents circular import
            if not in_scope(obj, self.scope_strategy, scope):
                return None
        return obj

    async def list(
        self,
        session: AsyncSession,
        *,
        offset: int = 0,
        limit: int = 50,
        filters: dict[str, Any] | None = None,
        scope: Scope | None = None,
    ) -> tuple[list[ModelType], int]:
        stmt = select(self.model)

        if scope is not None:
            from app.authz import apply_scope  # lazy
            stmt = apply_scope(stmt, self.model, self.scope_strategy, scope)

        if filters:
            for key, value in filters.items():
                if value is not None and hasattr(self.model, key):
                    stmt = stmt.where(getattr(self.model, key) == value)

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total: int = (await session.execute(count_stmt)).scalar_one()

        stmt = stmt.offset(offset).limit(limit)
        rows = (await session.execute(stmt)).scalars().all()
        return list(rows), total

    async def create(
        self,
        session: AsyncSession,
        *,
        obj_in: CreateSchemaType,
        scope: Scope | None = None,
    ) -> ModelType:
        data = obj_in.model_dump(exclude_unset=False)
        if scope is not None:
            from app.authz import assert_create_scope  # lazy
            data = assert_create_scope(data, self.scope_strategy, scope)
        db_obj = self.model(**data)
        session.add(db_obj)
        try:
            await session.flush()
            await session.refresh(db_obj)
        except IntegrityError:
            await session.rollback()
            raise
        return db_obj

    async def update(
        self,
        session: AsyncSession,
        *,
        db_obj: ModelType,
        obj_in: UpdateSchemaType,
        scope: Scope | None = None,  # accepted for API consistency; db_obj already scoped via get
    ) -> ModelType:
        update_data = obj_in.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_obj, key, value)
        session.add(db_obj)
        try:
            await session.flush()
            await session.refresh(db_obj)
        except IntegrityError:
            await session.rollback()
            raise
        return db_obj

    async def delete(
        self,
        session: AsyncSession,
        *,
        id: UUID,
        scope: Scope | None = None,
    ) -> Optional[ModelType]:
        db_obj = await self.get(session, id, scope=scope)
        if db_obj is not None:
            await session.delete(db_obj)
            await session.flush()
        return db_obj
