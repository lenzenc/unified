from app.crud.base import CRUDBase, ScopeStrategy
from app.models.advisor_assignment import AdvisorAssignment, AdvisorAssignmentCreate, AdvisorAssignmentUpdate


class CRUDAdvisorAssignment(CRUDBase[AdvisorAssignment, AdvisorAssignmentCreate, AdvisorAssignmentUpdate]):
    scope_strategy = ScopeStrategy.FIRM_ONLY


advisor_assignment_crud = CRUDAdvisorAssignment(AdvisorAssignment)
