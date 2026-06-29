from app.crud.base import CRUDBase, ScopeStrategy
from app.models.financial_account_party import (
    FinancialAccountParty,
    FinancialAccountPartyCreate,
    FinancialAccountPartyUpdate,
)


class CRUDFinancialAccountParty(
    CRUDBase[FinancialAccountParty, FinancialAccountPartyCreate, FinancialAccountPartyUpdate]
):
    scope_strategy = ScopeStrategy.ACCOUNT_JOIN


financial_account_party_crud = CRUDFinancialAccountParty(FinancialAccountParty)
