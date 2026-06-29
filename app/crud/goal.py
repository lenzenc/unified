from app.crud.base import CRUDBase, ScopeStrategy
from app.models.goal import Goal, GoalCreate, GoalUpdate


class CRUDGoal(CRUDBase[Goal, GoalCreate, GoalUpdate]):
    scope_strategy = ScopeStrategy.HOUSEHOLD_OR_CLIENT


goal_crud = CRUDGoal(Goal)
