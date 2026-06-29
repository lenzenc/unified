from app.crud.base import CRUDBase, ScopeStrategy
from app.models.interaction import Interaction, InteractionCreate, InteractionUpdate


class CRUDInteraction(CRUDBase[Interaction, InteractionCreate, InteractionUpdate]):
    # Advisor-only this pass (contains internal notes); client visibility deferred.
    scope_strategy = ScopeStrategy.HOUSEHOLD_OR_CLIENT


interaction_crud = CRUDInteraction(Interaction)
