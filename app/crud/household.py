from app.crud.base import CRUDBase, ScopeStrategy
from app.models.household import Household, HouseholdCreate, HouseholdUpdate


class CRUDHousehold(CRUDBase[Household, HouseholdCreate, HouseholdUpdate]):
    scope_strategy = ScopeStrategy.HOUSEHOLD_SELF


household_crud = CRUDHousehold(Household)
