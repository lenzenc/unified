"""
Authorization helpers — scope resolution, row-level filtering, and FastAPI dependencies.

Three-layer architecture:
  1. entity-type wall (advisor vs. client tokens) — app/security.py + proxy.ts
  2. firm scoping + assignment scoping (THIS FILE)
  3. backend JWT validation per request — app/routers/auth.py + client_auth.py

``Scope`` captures what a principal is allowed to see. It is computed once per
request and injected via ``get_scope`` / ``get_advisor_scope`` / ``get_client_scope``.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Annotated, Any
from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.models.advisor_assignment import AdvisorAssignment
from app.models.client import Client
from app.models.financial_account import FinancialAccount
from app.security import decode_access_token

# Avoid circular import at module level: crud.advisor / crud.client are only
# accessed inside async function bodies.

if TYPE_CHECKING:
    from app.crud.base import ScopeStrategy


# ---------------------------------------------------------------------------
# Scope
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Scope:
    """What a principal is allowed to access, materialised per request."""
    principal_type: str            # "advisor" or "client"
    principal_id: UUID
    firm_id: UUID
    household_ids: frozenset[UUID]  # H — households this principal may access
    client_ids: frozenset[UUID]     # C — clients in H (+ directly-assigned for advisors)
    account_ids: frozenset[UUID]    # A — financial accounts in H


# ---------------------------------------------------------------------------
# apply_scope — add WHERE clauses to a SELECT statement
# ---------------------------------------------------------------------------

def apply_scope(stmt: Any, model: Any, strategy: ScopeStrategy, scope: Scope) -> Any:
    """Return *stmt* with scoping WHERE clauses appended for *strategy*."""
    from app.crud.base import ScopeStrategy as S  # lazy; breaks circularity

    if strategy == S.SELF_FIRM:
        # The row IS the firm — only show the advisor's own firm.
        stmt = stmt.where(model.id == scope.firm_id)

    elif strategy == S.FIRM_ONLY:
        stmt = stmt.where(model.firm_id == scope.firm_id)

    elif strategy == S.HOUSEHOLD_SELF:
        # e.g. Household: the row's own id must be in H
        stmt = stmt.where(
            model.firm_id == scope.firm_id,
            model.id.in_(scope.household_ids),
        )

    elif strategy == S.HOUSEHOLD:
        # e.g. FinancialAccount: household_id ∈ H
        stmt = stmt.where(
            model.firm_id == scope.firm_id,
            model.household_id.in_(scope.household_ids),
        )

    elif strategy == S.CLIENT:
        # e.g. Client: household_id ∈ H OR id ∈ C
        stmt = stmt.where(
            model.firm_id == scope.firm_id,
            or_(
                model.household_id.in_(scope.household_ids),
                model.id.in_(scope.client_ids),
            ),
        )

    elif strategy == S.HOUSEHOLD_OR_CLIENT:
        # e.g. Goal, LifeEvent: household_id ∈ H OR client_id ∈ C
        stmt = stmt.where(
            model.firm_id == scope.firm_id,
            or_(
                model.household_id.in_(scope.household_ids),
                model.client_id.in_(scope.client_ids),
            ),
        )

    elif strategy == S.CLIENT_ONLY:
        # e.g. RiskProfile: client_id ∈ C
        stmt = stmt.where(
            model.firm_id == scope.firm_id,
            model.client_id.in_(scope.client_ids),
        )

    elif strategy == S.ACCOUNT_JOIN:
        # e.g. Position, Transaction, FinancialAccountParty:
        # financial_account_id ∈ A
        stmt = stmt.where(
            model.firm_id == scope.firm_id,
            model.financial_account_id.in_(scope.account_ids),
        )

    elif strategy == S.RELATIONSHIP:
        # household_id ∈ H OR from_client_id ∈ C OR to_client_id ∈ C
        stmt = stmt.where(
            model.firm_id == scope.firm_id,
            or_(
                model.household_id.in_(scope.household_ids),
                model.from_client_id.in_(scope.client_ids),
                model.to_client_id.in_(scope.client_ids),
            ),
        )

    return stmt


# ---------------------------------------------------------------------------
# in_scope — row-level check for get / update / delete
# ---------------------------------------------------------------------------

def in_scope(obj: Any, strategy: ScopeStrategy, scope: Scope) -> bool:
    """Return True if *obj* is accessible under *scope*."""
    from app.crud.base import ScopeStrategy as S  # lazy

    # All strategies (except SELF_FIRM) require firm match.
    if strategy != S.SELF_FIRM and getattr(obj, "firm_id", None) != scope.firm_id:
        return False

    if strategy == S.SELF_FIRM:
        return obj.id == scope.firm_id

    if strategy == S.FIRM_ONLY:
        return True  # firm_id already checked above

    if strategy == S.HOUSEHOLD_SELF:
        return obj.id in scope.household_ids

    if strategy == S.HOUSEHOLD:
        return obj.household_id in scope.household_ids

    if strategy == S.CLIENT:
        return (
            obj.household_id in scope.household_ids
            or obj.id in scope.client_ids
        )

    if strategy == S.HOUSEHOLD_OR_CLIENT:
        return (
            (obj.household_id is not None and obj.household_id in scope.household_ids)
            or (obj.client_id is not None and obj.client_id in scope.client_ids)
        )

    if strategy == S.CLIENT_ONLY:
        return obj.client_id in scope.client_ids

    if strategy == S.ACCOUNT_JOIN:
        return obj.financial_account_id in scope.account_ids

    if strategy == S.RELATIONSHIP:
        return (
            (obj.household_id is not None and obj.household_id in scope.household_ids)
            or (obj.from_client_id is not None and obj.from_client_id in scope.client_ids)
            or (obj.to_client_id is not None and obj.to_client_id in scope.client_ids)
        )

    return False  # unknown strategy → deny


# ---------------------------------------------------------------------------
# assert_create_scope — validate + stamp firm_id on creation data
# ---------------------------------------------------------------------------

def assert_create_scope(
    data: dict[str, Any],
    strategy: ScopeStrategy,
    scope: Scope,
) -> dict[str, Any]:
    """
    Stamp ``firm_id = scope.firm_id`` and validate any referenced IDs are in
    scope.  Raises HTTP 404 on out-of-scope references (no existence leak).
    Returns the mutated *data* dict.
    """
    from app.crud.base import ScopeStrategy as S  # lazy

    # Always stamp firm_id (overrides any caller-supplied value).
    data["firm_id"] = scope.firm_id

    def _check(ref_id: UUID | None, allowed: frozenset[UUID], label: str) -> None:
        if ref_id is not None and ref_id not in allowed:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"{label} not found")

    if strategy == S.SELF_FIRM:
        # firm creation — no ref validation needed
        pass

    elif strategy in (S.FIRM_ONLY,):
        # e.g. practice, advisor, advisor_assignment — firm is stamped; no ref check
        pass

    elif strategy == S.HOUSEHOLD_SELF:
        # Creating a household — no household_id ref to check
        pass

    elif strategy == S.HOUSEHOLD:
        _check(data.get("household_id"), scope.household_ids, "Household")

    elif strategy == S.CLIENT:
        _check(data.get("household_id"), scope.household_ids, "Household")

    elif strategy == S.HOUSEHOLD_OR_CLIENT:
        _check(data.get("household_id"), scope.household_ids, "Household")
        _check(data.get("client_id"), scope.client_ids, "Client")

    elif strategy == S.CLIENT_ONLY:
        _check(data.get("client_id"), scope.client_ids, "Client")

    elif strategy == S.ACCOUNT_JOIN:
        _check(data.get("financial_account_id"), scope.account_ids, "Financial account")

    elif strategy == S.RELATIONSHIP:
        _check(data.get("household_id"), scope.household_ids, "Household")
        _check(data.get("from_client_id"), scope.client_ids, "Client")
        _check(data.get("to_client_id"), scope.client_ids, "Client")

    return data


# ---------------------------------------------------------------------------
# Scope resolution helpers
# ---------------------------------------------------------------------------

async def _resolve_advisor_scope(advisor: Any, session: AsyncSession) -> Scope:
    firm_id: UUID = advisor.firm_id

    # H — household_ids from advisor_assignment
    h_stmt = select(AdvisorAssignment.household_id).where(
        AdvisorAssignment.advisor_id == advisor.id,
        AdvisorAssignment.household_id.is_not(None),
        AdvisorAssignment.firm_id == firm_id,
    )
    household_ids: frozenset[UUID] = frozenset(
        (await session.execute(h_stmt)).scalars().all()
    )

    # C — directly-assigned client_ids (not via household)
    c_direct_stmt = select(AdvisorAssignment.client_id).where(
        AdvisorAssignment.advisor_id == advisor.id,
        AdvisorAssignment.client_id.is_not(None),
        AdvisorAssignment.firm_id == firm_id,
    )
    c_direct: frozenset[UUID] = frozenset(
        (await session.execute(c_direct_stmt)).scalars().all()
    )

    # C — clients in those households
    if household_ids:
        c_hh_stmt = select(Client.id).where(
            Client.household_id.in_(household_ids),
            Client.firm_id == firm_id,
        )
        c_hh: frozenset[UUID] = frozenset(
            (await session.execute(c_hh_stmt)).scalars().all()
        )
    else:
        c_hh = frozenset()

    client_ids = c_direct | c_hh

    # A — financial accounts in those households
    if household_ids:
        a_stmt = select(FinancialAccount.id).where(
            FinancialAccount.household_id.in_(household_ids),
            FinancialAccount.firm_id == firm_id,
        )
        account_ids: frozenset[UUID] = frozenset(
            (await session.execute(a_stmt)).scalars().all()
        )
    else:
        account_ids = frozenset()

    return Scope(
        principal_type="advisor",
        principal_id=advisor.id,
        firm_id=firm_id,
        household_ids=household_ids,
        client_ids=client_ids,
        account_ids=account_ids,
    )


async def _resolve_client_scope(client: Any, session: AsyncSession) -> Scope:
    firm_id: UUID = client.firm_id

    if client.household_id is not None:
        household_ids: frozenset[UUID] = frozenset([client.household_id])

        # All clients in the same household (self + spouse, etc.)
        c_stmt = select(Client.id).where(
            Client.household_id == client.household_id,
            Client.firm_id == firm_id,
        )
        client_ids: frozenset[UUID] = frozenset(
            (await session.execute(c_stmt)).scalars().all()
        )

        # All accounts in the same household
        a_stmt = select(FinancialAccount.id).where(
            FinancialAccount.household_id == client.household_id,
            FinancialAccount.firm_id == firm_id,
        )
        account_ids: frozenset[UUID] = frozenset(
            (await session.execute(a_stmt)).scalars().all()
        )
    else:
        household_ids = frozenset()
        client_ids = frozenset([client.id])
        account_ids = frozenset()

    return Scope(
        principal_type="client",
        principal_id=client.id,
        firm_id=firm_id,
        household_ids=household_ids,
        client_ids=client_ids,
        account_ids=account_ids,
    )


# ---------------------------------------------------------------------------
# FastAPI dependencies
# ---------------------------------------------------------------------------

_bearer = HTTPBearer(auto_error=False)


async def get_advisor_scope(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
    session: AsyncSession = Depends(get_session),
) -> Scope:
    """Validate an advisor JWT and return the advisor's Scope."""
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    decoded = decode_access_token(credentials.credentials)
    if decoded is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")
    principal_id, entity_type = decoded
    if entity_type != "advisor":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type")
    try:
        uid = UUID(principal_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token subject")

    from app.crud.advisor import advisor_crud  # lazy — avoids circular import
    advisor = await advisor_crud.get(session, uid)
    if advisor is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Advisor not found")
    return await _resolve_advisor_scope(advisor, session)


async def get_client_scope(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
    session: AsyncSession = Depends(get_session),
) -> Scope:
    """Validate a client JWT and return the client's Scope."""
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    decoded = decode_access_token(credentials.credentials)
    if decoded is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")
    principal_id, entity_type = decoded
    if entity_type != "client":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type")
    try:
        uid = UUID(principal_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token subject")

    from app.crud.client import client_crud  # lazy
    client = await client_crud.get(session, uid)
    if client is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Client not found")
    return await _resolve_client_scope(client, session)


async def get_scope(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
    session: AsyncSession = Depends(get_session),
) -> Scope:
    """
    Validate either an advisor or client JWT and return the appropriate Scope.
    Used on GET endpoints that both principal types may call.
    """
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    decoded = decode_access_token(credentials.credentials)
    if decoded is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")
    principal_id, entity_type = decoded
    try:
        uid = UUID(principal_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token subject")

    if entity_type == "advisor":
        from app.crud.advisor import advisor_crud  # lazy
        advisor = await advisor_crud.get(session, uid)
        if advisor is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Advisor not found")
        return await _resolve_advisor_scope(advisor, session)

    elif entity_type == "client":
        from app.crud.client import client_crud  # lazy
        client = await client_crud.get(session, uid)
        if client is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Client not found")
        return await _resolve_client_scope(client, session)

    else:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type")
