# Import all models so SQLModel.metadata is fully populated before Alembic runs.
from app.models.advisor import Advisor  # noqa: F401
from app.models.advisor_assignment import AdvisorAssignment  # noqa: F401
from app.models.audit_log import UcrAuditLog  # noqa: F401
from app.models.firm import Firm  # noqa: F401
from app.models.practice import Practice  # noqa: F401
from app.models.client import Client  # noqa: F401
from app.models.document import Document  # noqa: F401
from app.models.financial_account import FinancialAccount  # noqa: F401
from app.models.financial_account_party import FinancialAccountParty  # noqa: F401
from app.models.goal import Goal  # noqa: F401
from app.models.household import Household  # noqa: F401
from app.models.interaction import Interaction  # noqa: F401
from app.models.life_event import LifeEvent  # noqa: F401
from app.models.position import Position  # noqa: F401
from app.models.relationship import Relationship  # noqa: F401
from app.models.risk_profile import RiskProfile  # noqa: F401
from app.models.transaction import Transaction  # noqa: F401
