from __future__ import annotations

from typing import TYPE_CHECKING, Optional

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import CRUDBase, ScopeStrategy
from app.models.client import Client, ClientCreate, ClientUpdate
from app.security import hash_password

if TYPE_CHECKING:
    from app.authz import Scope


class CRUDClient(CRUDBase[Client, ClientCreate, ClientUpdate]):
    scope_strategy = ScopeStrategy.CLIENT

    async def get_by_email(
        self, session: AsyncSession, email: str
    ) -> Optional[Client]:
        """Look up a client by email_primary (case-insensitive)."""
        stmt = select(Client).where(
            func.lower(Client.email_primary) == email.strip().lower()
        )
        result = await session.execute(stmt)
        return result.scalar_one_or_none()

    async def create(
        self,
        session: AsyncSession,
        *,
        obj_in: ClientCreate,
        scope: Scope | None = None,
    ) -> Client:
        """Hash the plaintext password before persisting."""
        data = obj_in.model_dump(exclude_unset=False)
        if scope is not None:
            from app.authz import assert_create_scope  # lazy
            data = assert_create_scope(data, self.scope_strategy, scope)
        plain = data.pop("password", "")
        if plain:
            data["password_hash"] = hash_password(plain)
        db_obj = Client(**data)
        session.add(db_obj)
        try:
            await session.flush()
            await session.refresh(db_obj)
        except IntegrityError:
            await session.rollback()
            raise
        return db_obj


client_crud = CRUDClient(Client)
