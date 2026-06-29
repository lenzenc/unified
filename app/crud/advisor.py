from __future__ import annotations

from typing import TYPE_CHECKING, Optional

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase, ScopeStrategy
from app.models.advisor import Advisor, AdvisorCreate, AdvisorUpdate
from app.security import hash_password

if TYPE_CHECKING:
    from app.authz import Scope


class CRUDAdvisor(CRUDBase[Advisor, AdvisorCreate, AdvisorUpdate]):
    scope_strategy = ScopeStrategy.FIRM_ONLY

    async def get_by_email(
        self, session: AsyncSession, email: str
    ) -> Optional[Advisor]:
        """Look up an advisor by email (case-insensitive)."""
        stmt = select(Advisor).where(
            func.lower(Advisor.email) == email.strip().lower()
        )
        result = await session.execute(stmt)
        return result.scalar_one_or_none()

    async def create(
        self,
        session: AsyncSession,
        *,
        obj_in: AdvisorCreate,
        scope: Scope | None = None,
    ) -> Advisor:
        """Hash the plaintext password before persisting."""
        # Dump the create schema, strip the virtual `password` field, then
        # substitute `password_hash` so the ORM model gets the right column.
        data = obj_in.model_dump(exclude_unset=False)
        if scope is not None:
            from app.authz import assert_create_scope  # lazy
            data = assert_create_scope(data, self.scope_strategy, scope)
        plain = data.pop("password", "")
        if plain:
            data["password_hash"] = hash_password(plain)
        db_obj = Advisor(**data)
        session.add(db_obj)
        try:
            await session.flush()
            await session.refresh(db_obj)
        except IntegrityError:
            await session.rollback()
            raise
        return db_obj


advisor_crud = CRUDAdvisor(Advisor)
