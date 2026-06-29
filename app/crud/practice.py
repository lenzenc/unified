from app.crud.base import CRUDBase, ScopeStrategy
from app.models.practice import Practice, PracticeCreate, PracticeUpdate


class CRUDPractice(CRUDBase[Practice, PracticeCreate, PracticeUpdate]):
    scope_strategy = ScopeStrategy.FIRM_ONLY


practice_crud = CRUDPractice(Practice)
