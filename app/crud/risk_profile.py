from app.crud.base import CRUDBase, ScopeStrategy
from app.models.risk_profile import RiskProfile, RiskProfileCreate, RiskProfileUpdate


class CRUDRiskProfile(CRUDBase[RiskProfile, RiskProfileCreate, RiskProfileUpdate]):
    scope_strategy = ScopeStrategy.CLIENT_ONLY


risk_profile_crud = CRUDRiskProfile(RiskProfile)
