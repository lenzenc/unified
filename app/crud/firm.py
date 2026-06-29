from app.crud.base import CRUDBase, ScopeStrategy
from app.models.firm import Firm, FirmCreate, FirmUpdate


class CRUDFirm(CRUDBase[Firm, FirmCreate, FirmUpdate]):
    scope_strategy = ScopeStrategy.SELF_FIRM


firm_crud = CRUDFirm(Firm)
