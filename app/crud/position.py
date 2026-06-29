from app.crud.base import CRUDBase, ScopeStrategy
from app.models.position import Position, PositionCreate, PositionUpdate


class CRUDPosition(CRUDBase[Position, PositionCreate, PositionUpdate]):
    scope_strategy = ScopeStrategy.ACCOUNT_JOIN


position_crud = CRUDPosition(Position)
