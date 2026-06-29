from app.crud.base import CRUDBase, ScopeStrategy
from app.models.life_event import LifeEvent, LifeEventCreate, LifeEventUpdate


class CRUDLifeEvent(CRUDBase[LifeEvent, LifeEventCreate, LifeEventUpdate]):
    scope_strategy = ScopeStrategy.HOUSEHOLD_OR_CLIENT


life_event_crud = CRUDLifeEvent(LifeEvent)
