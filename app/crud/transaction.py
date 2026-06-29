from app.crud.base import CRUDBase, ScopeStrategy
from app.models.transaction import Transaction, TransactionCreate, TransactionUpdate


class CRUDTransaction(CRUDBase[Transaction, TransactionCreate, TransactionUpdate]):
    scope_strategy = ScopeStrategy.ACCOUNT_JOIN


transaction_crud = CRUDTransaction(Transaction)
