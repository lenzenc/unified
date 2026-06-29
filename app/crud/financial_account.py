from app.crud.base import CRUDBase, ScopeStrategy
from app.models.financial_account import (
    FinancialAccount,
    FinancialAccountCreate,
    FinancialAccountUpdate,
)


class CRUDFinancialAccount(CRUDBase[FinancialAccount, FinancialAccountCreate, FinancialAccountUpdate]):
    scope_strategy = ScopeStrategy.HOUSEHOLD


financial_account_crud = CRUDFinancialAccount(FinancialAccount)
