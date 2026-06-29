"""
Seed script — populates realistic retirement-planning families.

Run with:
    uv run python -m scripts.seed
or via Docker Compose:
    docker compose --profile seed run --rm seed
"""
import asyncio
import sys
from datetime import date, datetime, timezone
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import get_settings
from app.security import hash_password
from app.models.enums import (
    AccountStatus,
    AccountType,
    AdvisorRole,
    AdvisorSpecialty,
    DocumentType,
    FirmType,
    GoalStatus,
    GoalType,
    InteractionType,
    KycStatus,
    LifeEventType,
    MaritalStatus,
    PartyRole,
    RecordStatus,
    RelationshipType,
    RiskTolerance,
    SecurityType,
    TransactionType,
)

# ---------------------------------------------------------------------------
# DB session helpers
# ---------------------------------------------------------------------------

settings = get_settings()
engine = create_async_engine(settings.database_url, echo=False)
SessionFactory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

FIRM_ID = UUID("00000000-0000-0000-0000-000000000001")
SEED_PASSWORD = "password"  # all seed accounts use this password in dev/seed
_pw = hash_password(SEED_PASSWORD)  # computed once at module level; used by all seed functions
ADVISOR_ID      = UUID("00000000-0000-0000-0000-000000000002")  # James Carter — Lead Advisor
ADVISOR_TAX_ID  = UUID("00000000-0000-0000-0000-000000000003")  # Linda Park — Tax Specialist
ADVISOR_ESTATE_ID = UUID("00000000-0000-0000-0000-000000000004")  # Robert Chen — Estate Planner
ADVISOR_INS_ID  = UUID("00000000-0000-0000-0000-000000000005")  # Sarah Torres — Insurance Specialist
ADVISOR_RET_ID  = UUID("00000000-0000-0000-0000-000000000006")  # Michael Brooks — Retirement Specialist
ADVISOR_BOB_ID  = UUID("00000000-0000-0000-0000-000000000007")  # Bob Advisor — dev/test account
PRACTICE_WEALTH_ID = UUID("00000000-0000-0000-0000-000000000010")  # Wealth Management practice
PRACTICE_SPEC_ID   = UUID("00000000-0000-0000-0000-000000000011")  # Specialists practice

# ---------------------------------------------------------------------------
# Second firm — cross-firm isolation testing
# ---------------------------------------------------------------------------
FIRM_2_ID          = UUID("00000000-0000-0000-0000-000000000009")  # Pinnacle Capital Advisors
ADVISOR_FIRM2_ID   = UUID("00000000-0000-0000-0000-000000000020")  # Ann Stanhope — Firm 2 lead

# ---------------------------------------------------------------------------
# Low-level helpers
# ---------------------------------------------------------------------------


def utcnow() -> datetime:
    return datetime.now(tz=timezone.utc)


def date_from_age(age: int) -> date:
    today = date.today()
    return today.replace(year=today.year - age)


async def add(session: AsyncSession, obj) -> None:
    session.add(obj)
    await session.flush()
    await session.refresh(obj)


# ---------------------------------------------------------------------------
# Model imports (after metadata is registered)
# ---------------------------------------------------------------------------

from app.models.advisor import Advisor  # noqa: E402
from app.models.advisor_assignment import AdvisorAssignment  # noqa: E402
from app.models.client import Client  # noqa: E402
from app.models.document import Document  # noqa: E402
from app.models.financial_account import FinancialAccount  # noqa: E402
from app.models.financial_account_party import FinancialAccountParty  # noqa: E402
from app.models.firm import Firm  # noqa: E402
from app.models.goal import Goal  # noqa: E402
from app.models.household import Household  # noqa: E402
from app.models.interaction import Interaction  # noqa: E402
from app.models.life_event import LifeEvent  # noqa: E402
from app.models.position import Position  # noqa: E402
from app.models.practice import Practice  # noqa: E402
from app.models.relationship import Relationship  # noqa: E402
from app.models.risk_profile import RiskProfile  # noqa: E402
from app.models.transaction import Transaction  # noqa: E402


# ---------------------------------------------------------------------------
# Firm, practices, and advisors — seeded first (all households FK to firm)
# ---------------------------------------------------------------------------

async def seed_firm_and_advisors(session: AsyncSession) -> None:
    print("  → Firm, practices, and advisors")

    firm = Firm(
        id=FIRM_ID,
        name="Summit Wealth Advisors",
        legal_name="Summit Wealth Advisors LLC",
        firm_type=FirmType.ria,
        crd_number="123456",
        email="info@summitwealthadvisors.example.com",
        phone="555-900-1000",
        website="https://summitwealthadvisors.example.com",
        address={"street": "200 Financial Way", "city": "Denver", "state": "CO", "zip": "80202"},
        aum=Decimal("4_250_000_000.00"),
        status=RecordStatus.active,
    )
    await add(session, firm)

    wealth_practice = Practice(
        id=PRACTICE_WEALTH_ID,
        firm_id=FIRM_ID,
        name="Wealth Management",
        description="Comprehensive wealth management for high-net-worth households.",
        office_location="Denver, CO",
        email="wealth@summitwealthadvisors.example.com",
        phone="555-900-1001",
        status=RecordStatus.active,
    )
    await add(session, wealth_practice)

    specialists_practice = Practice(
        id=PRACTICE_SPEC_ID,
        firm_id=FIRM_ID,
        name="Advanced Planning",
        description="Tax, estate, insurance, and retirement specialists.",
        office_location="Denver, CO",
        email="planning@summitwealthadvisors.example.com",
        phone="555-900-1002",
        status=RecordStatus.active,
    )
    await add(session, specialists_practice)

    # Lead advisor (already referenced by household.primary_advisor_id)
    lead = Advisor(
        id=ADVISOR_ID,
        firm_id=FIRM_ID,
        practice_id=PRACTICE_WEALTH_ID,
        first_name="James",
        last_name="Carter",
        email="jcarter@summitwealthadvisors.example.com",
        phone="555-900-2001",
        title="Senior Wealth Advisor",
        crd_number="A100001",
        specialties=[AdvisorSpecialty.wealth_management.value, AdvisorSpecialty.investment_management.value],
        bio="James has 20 years of experience guiding pre- and post-retirement households.",
        status=RecordStatus.active,
        password_hash=_pw,
    )
    await add(session, lead)

    tax = Advisor(
        id=ADVISOR_TAX_ID,
        firm_id=FIRM_ID,
        practice_id=PRACTICE_SPEC_ID,
        first_name="Linda",
        last_name="Park",
        email="lpark@summitwealthadvisors.example.com",
        phone="555-900-2002",
        title="Tax Planning Specialist",
        crd_number="A100002",
        specialties=[AdvisorSpecialty.tax_planning.value],
        bio="Linda is a CPA and CFP with 15 years of tax optimization experience.",
        status=RecordStatus.active,
        password_hash=_pw,
    )
    await add(session, tax)

    estate = Advisor(
        id=ADVISOR_ESTATE_ID,
        firm_id=FIRM_ID,
        practice_id=PRACTICE_SPEC_ID,
        first_name="Robert",
        last_name="Chen",
        email="rchen@summitwealthadvisors.example.com",
        phone="555-900-2003",
        title="Estate Planning Specialist",
        crd_number="A100003",
        specialties=[AdvisorSpecialty.estate_planning.value],
        bio="Robert specializes in trust structures, estate plans, and multi-generational wealth transfer.",
        status=RecordStatus.active,
        password_hash=_pw,
    )
    await add(session, estate)

    insurance = Advisor(
        id=ADVISOR_INS_ID,
        firm_id=FIRM_ID,
        practice_id=PRACTICE_SPEC_ID,
        first_name="Sarah",
        last_name="Torres",
        email="storres@summitwealthadvisors.example.com",
        phone="555-900-2004",
        title="Insurance & Protection Specialist",
        crd_number="A100004",
        specialties=[AdvisorSpecialty.insurance_planning.value],
        bio="Sarah designs protection strategies including life, long-term care, and annuity products.",
        status=RecordStatus.active,
        password_hash=_pw,
    )
    await add(session, insurance)

    retirement = Advisor(
        id=ADVISOR_RET_ID,
        firm_id=FIRM_ID,
        practice_id=PRACTICE_SPEC_ID,
        first_name="Michael",
        last_name="Brooks",
        email="mbrooks@summitwealthadvisors.example.com",
        phone="555-900-2005",
        title="Retirement Planning Specialist",
        crd_number="A100005",
        specialties=[AdvisorSpecialty.retirement_planning.value, AdvisorSpecialty.financial_planning.value],
        bio="Michael helps clients model retirement income scenarios and RMD strategies.",
        status=RecordStatus.active,
        password_hash=_pw,
    )
    await add(session, retirement)

    bob = Advisor(
        id=ADVISOR_BOB_ID,
        firm_id=FIRM_ID,
        practice_id=PRACTICE_WEALTH_ID,
        first_name="Bob",
        last_name="Advisor",
        email="bobadvisor@gmail.com",
        phone="555-900-9999",
        title="Advisor",
        crd_number="A199999",
        specialties=[AdvisorSpecialty.wealth_management.value],
        bio="Dev/test advisor account.",
        status=RecordStatus.active,
        password_hash=_pw,
    )
    await add(session, bob)


async def assign_advisors(
    session: AsyncSession,
    household: Household,
    pairs: list[tuple[UUID, AdvisorRole, bool]],
) -> None:
    """Create AdvisorAssignment rows for a household. pairs = [(advisor_id, role, is_primary)]."""
    for advisor_id, role, is_primary in pairs:
        await add(session, AdvisorAssignment(
            advisor_id=advisor_id,
            household_id=household.id,
            role=role,
            is_primary=is_primary,
            firm_id=FIRM_ID,
            start_date=date(2024, 1, 1),
        ))


# ---------------------------------------------------------------------------
# Family 1 — The Andersons (pre-retirement couple, ages 58 / 56)
# ---------------------------------------------------------------------------

async def seed_andersons(session: AsyncSession) -> None:
    print("  → Anderson family")

    # Household (no primary_client_id yet — set after clients are created)
    household = Household(
        name="Anderson Family",
        firm_id=FIRM_ID,
        primary_advisor_id=ADVISOR_ID,
        total_aum=Decimal("1_250_000.00"),
        total_net_worth_estimated=Decimal("2_100_000.00"),
        tax_filing_status="Married Filing Jointly",
        tags=["pre-retirement", "high-value"],
    )
    await add(session, household)
    await assign_advisors(session, household, [
        (ADVISOR_ID, AdvisorRole.lead_advisor, True),
        (ADVISOR_TAX_ID, AdvisorRole.tax_specialist, False),
    ])

    # Primary client — Robert
    robert = Client(
        household_id=household.id,
        first_name="Robert",
        last_name="Anderson",
        date_of_birth=date_from_age(58),
        email_primary="robert.anderson@example.com",
        phone_primary="555-201-1001",
        marital_status=MaritalStatus.married,
        employment_status="Employed",
        occupation="Senior Engineer",
        employer="Apex Technologies",
        net_worth_estimated=Decimal("1_050_000.00"),
        annual_income=Decimal("185_000.00"),
        kyc_status=KycStatus.approved,
        firm_id=FIRM_ID,
        addresses=[{"type": "home", "street": "412 Maple Drive", "city": "Springfield",
                    "state": "IL", "zip": "62701"}],
        password_hash=_pw,
    )
    await add(session, robert)

    # Spouse — Mary
    mary = Client(
        household_id=household.id,
        first_name="Mary",
        last_name="Anderson",
        date_of_birth=date_from_age(56),
        email_primary="mary.anderson@example.com",
        phone_primary="555-201-1002",
        marital_status=MaritalStatus.married,
        employment_status="Employed",
        occupation="Marketing Director",
        employer="Midwest Media Group",
        net_worth_estimated=Decimal("1_050_000.00"),
        annual_income=Decimal("145_000.00"),
        kyc_status=KycStatus.approved,
        firm_id=FIRM_ID,
        addresses=[{"type": "home", "street": "412 Maple Drive", "city": "Springfield",
                    "state": "IL", "zip": "62701"}],
        password_hash=_pw,
    )
    await add(session, mary)

    # Adult children
    david = Client(
        household_id=household.id,
        first_name="David",
        last_name="Anderson",
        date_of_birth=date_from_age(30),
        email_primary="david.anderson@example.com",
        kyc_status=KycStatus.approved,
        firm_id=FIRM_ID,
        password_hash=_pw,
    )
    await add(session, david)

    sarah = Client(
        household_id=household.id,
        first_name="Sarah",
        last_name="Anderson",
        date_of_birth=date_from_age(27),
        email_primary="sarah.anderson@example.com",
        kyc_status=KycStatus.approved,
        firm_id=FIRM_ID,
        password_hash=_pw,
    )
    await add(session, sarah)

    # Set primary client on household
    household.primary_client_id = robert.id
    session.add(household)
    await session.flush()

    # Relationships
    for rel_type, from_id, to_id in [
        (RelationshipType.spouse, robert.id, mary.id),
        (RelationshipType.spouse, mary.id, robert.id),
        (RelationshipType.child, robert.id, david.id),
        (RelationshipType.child, robert.id, sarah.id),
        (RelationshipType.child, mary.id, david.id),
        (RelationshipType.child, mary.id, sarah.id),
    ]:
        r = Relationship(
            household_id=household.id,
            from_client_id=from_id,
            to_client_id=to_id,
            relationship_type=rel_type,
            firm_id=FIRM_ID,
        )
        await add(session, r)

    # Financial accounts
    joint_brokerage = FinancialAccount(
        household_id=household.id,
        account_number="AND-BROK-001",
        account_name="Anderson Joint Brokerage",
        account_type=AccountType.brokerage,
        custodian_or_institution="Fidelity",
        status=AccountStatus.active,
        current_market_value=Decimal("425_000.00"),
        cost_basis=Decimal("290_000.00"),
        managed_flag=True,
        held_away=False,
        opened_date=date(2005, 3, 15),
        firm_id=FIRM_ID,
    )
    await add(session, joint_brokerage)

    robert_401k = FinancialAccount(
        household_id=household.id,
        account_number="AND-401K-R",
        account_name="Robert Anderson 401(k)",
        account_type=AccountType.k401,
        custodian_or_institution="Vanguard",
        status=AccountStatus.active,
        current_market_value=Decimal("380_000.00"),
        tax_deferred=True,
        managed_flag=False,
        held_away=True,
        opened_date=date(2000, 1, 1),
        firm_id=FIRM_ID,
    )
    await add(session, robert_401k)

    mary_401k = FinancialAccount(
        household_id=household.id,
        account_number="AND-401K-M",
        account_name="Mary Anderson 401(k)",
        account_type=AccountType.k401,
        custodian_or_institution="Schwab",
        status=AccountStatus.active,
        current_market_value=Decimal("245_000.00"),
        tax_deferred=True,
        managed_flag=False,
        held_away=True,
        opened_date=date(2002, 6, 1),
        firm_id=FIRM_ID,
    )
    await add(session, mary_401k)

    robert_ira = FinancialAccount(
        household_id=household.id,
        account_number="AND-IRA-R",
        account_name="Robert Anderson Traditional IRA",
        account_type=AccountType.ira,
        custodian_or_institution="Fidelity",
        status=AccountStatus.active,
        current_market_value=Decimal("120_000.00"),
        tax_deferred=True,
        managed_flag=True,
        held_away=False,
        opened_date=date(2010, 4, 1),
        firm_id=FIRM_ID,
    )
    await add(session, robert_ira)

    robert_roth = FinancialAccount(
        household_id=household.id,
        account_number="AND-ROTH-R",
        account_name="Robert Anderson Roth IRA",
        account_type=AccountType.roth_ira,
        custodian_or_institution="Fidelity",
        status=AccountStatus.active,
        current_market_value=Decimal("80_000.00"),
        tax_deferred=False,
        managed_flag=True,
        held_away=False,
        opened_date=date(2012, 2, 1),
        firm_id=FIRM_ID,
    )
    await add(session, robert_roth)

    # Account parties
    parties = [
        (joint_brokerage.id, robert.id, PartyRole.primary_owner, Decimal("50.00"), True),
        (joint_brokerage.id, mary.id, PartyRole.joint_owner, Decimal("50.00"), False),
        (joint_brokerage.id, david.id, PartyRole.beneficiary, None, False),
        (joint_brokerage.id, sarah.id, PartyRole.contingent_beneficiary, None, False),
        (robert_401k.id, robert.id, PartyRole.primary_owner, Decimal("100.00"), True),
        (robert_401k.id, mary.id, PartyRole.beneficiary, None, False),
        (mary_401k.id, mary.id, PartyRole.primary_owner, Decimal("100.00"), True),
        (mary_401k.id, robert.id, PartyRole.beneficiary, None, False),
        (robert_ira.id, robert.id, PartyRole.primary_owner, Decimal("100.00"), True),
        (robert_roth.id, robert.id, PartyRole.primary_owner, Decimal("100.00"), True),
    ]
    for acct_id, client_id, role, pct, primary in parties:
        p = FinancialAccountParty(
            financial_account_id=acct_id,
            client_id=client_id,
            role=role,
            ownership_percentage=pct,
            is_primary_contact=primary,
            firm_id=FIRM_ID,
        )
        await add(session, p)

    # Positions in joint brokerage
    for symbol, name, sec_type, qty, price, basis in [
        ("VTI", "Vanguard Total Market ETF", SecurityType.etf, Decimal("800"), Decimal("240.50"), Decimal("160_000.00")),
        ("VXUS", "Vanguard Total International ETF", SecurityType.etf, Decimal("600"), Decimal("58.20"), Decimal("28_000.00")),
        ("BND", "Vanguard Total Bond Market ETF", SecurityType.etf, Decimal("500"), Decimal("72.80"), Decimal("32_000.00")),
        ("AAPL", "Apple Inc.", SecurityType.equity, Decimal("200"), Decimal("185.00"), Decimal("12_000.00")),
        ("MSFT", "Microsoft Corporation", SecurityType.equity, Decimal("100"), Decimal("415.00"), Decimal("18_000.00")),
    ]:
        pos = Position(
            financial_account_id=joint_brokerage.id,
            symbol=symbol,
            security_name=name,
            security_type=sec_type,
            quantity=qty,
            unit_price=price,
            market_value=(qty * price).quantize(Decimal("0.01")),
            cost_basis=basis,
            acquired_date=date(2015, 1, 15),
            firm_id=FIRM_ID,
        )
        await add(session, pos)

        # Sample buy transaction
        txn = Transaction(
            financial_account_id=joint_brokerage.id,
            position_id=pos.id,
            transaction_type=TransactionType.buy,
            transaction_date=datetime(2015, 1, 15, 10, 0, tzinfo=timezone.utc),
            amount=basis,
            quantity=qty,
            price=(basis / qty).quantize(Decimal("0.01")),
            description=f"Initial purchase of {symbol}",
            firm_id=FIRM_ID,
        )
        await add(session, txn)

    # Annual dividend transactions (last 3 years)
    for year in [2023, 2024, 2025]:
        txn = Transaction(
            financial_account_id=joint_brokerage.id,
            transaction_type=TransactionType.dividend,
            transaction_date=datetime(year, 12, 28, 0, 0, tzinfo=timezone.utc),
            amount=Decimal("6_500.00"),
            description="Annual dividend distribution",
            firm_id=FIRM_ID,
        )
        await add(session, txn)

    # Goal
    retirement_goal = Goal(
        household_id=household.id,
        client_id=robert.id,
        goal_name="Anderson Retirement at 65",
        goal_type=GoalType.retirement,
        target_amount=Decimal("3_000_000.00"),
        target_date=date(2033, 6, 1),
        current_progress_amount=Decimal("1_250_000.00"),
        priority=1,
        risk_level="Moderate",
        status=GoalStatus.on_track,
        firm_id=FIRM_ID,
    )
    await add(session, retirement_goal)

    # Risk profiles
    for client, tolerance, score, horizon in [
        (robert, RiskTolerance.moderate, Decimal("52.0"), 10),
        (mary, RiskTolerance.moderately_conservative, Decimal("44.0"), 12),
    ]:
        rp = RiskProfile(
            client_id=client.id,
            assessment_date=datetime(2025, 1, 15, tzinfo=timezone.utc),
            risk_tolerance=tolerance,
            risk_score=score,
            time_horizon_years=horizon,
            liquidity_needs="6 months cash reserve",
            knowledge_experience="Experienced",
            next_review_due=date(2026, 1, 15),
            firm_id=FIRM_ID,
        )
        await add(session, rp)

    # Annual review interaction
    interaction = Interaction(
        household_id=household.id,
        client_id=robert.id,
        interaction_type=InteractionType.review_meeting,
        subject="2025 Annual Financial Review",
        interaction_datetime=datetime(2025, 2, 10, 14, 0, tzinfo=timezone.utc),
        duration_minutes=90,
        location="Advisor Office",
        summary="Reviewed portfolio performance, updated retirement projections, and discussed Social Security timing strategies.",
        outcome="Increased equity allocation in brokerage by 5%. Scheduled Roth conversion analysis.",
        next_steps="Prepare Roth conversion analysis by Q2 2025.",
        compliance_reviewed=True,
        firm_id=FIRM_ID,
    )
    await add(session, interaction)

    # Documents
    for doc_type, title, path in [
        (DocumentType.financial_plan, "Anderson 2025 Comprehensive Financial Plan", "docs/anderson/plan_2025.pdf"),
        (DocumentType.account_statement, "Anderson Brokerage Q4 2025 Statement", "docs/anderson/brok_q4_2025.pdf"),
        (DocumentType.beneficiary_form, "Anderson IRA Beneficiary Designation", "docs/anderson/ira_beneficiary.pdf"),
    ]:
        doc = Document(
            household_id=household.id,
            client_id=robert.id,
            document_type=doc_type,
            title=title,
            file_storage_path=path,
            is_signed=True,
            firm_id=FIRM_ID,
        )
        await add(session, doc)

    # Life event
    le = LifeEvent(
        household_id=household.id,
        client_id=robert.id,
        event_type=LifeEventType.job_change,
        event_date=date(2023, 9, 1),
        description="Robert changed employers from StateBank Corp to Apex Technologies.",
        impact_notes="Rolled over $95,000 from old 401(k) to Fidelity IRA. Increased savings rate to 20%.",
        firm_id=FIRM_ID,
    )
    await add(session, le)


# ---------------------------------------------------------------------------
# Family 2 — The Garcias (recently retired couple, ages 66 / 64)
# ---------------------------------------------------------------------------

async def seed_garcias(session: AsyncSession) -> None:
    print("  → Garcia family")

    household = Household(
        name="Garcia Family",
        firm_id=FIRM_ID,
        primary_advisor_id=ADVISOR_ID,
        total_aum=Decimal("980_000.00"),
        total_net_worth_estimated=Decimal("1_650_000.00"),
        tax_filing_status="Married Filing Jointly",
        tags=["retired", "drawdown"],
    )
    await add(session, household)
    await assign_advisors(session, household, [
        (ADVISOR_ID, AdvisorRole.lead_advisor, True),
        (ADVISOR_ESTATE_ID, AdvisorRole.estate_planner, False),
    ])

    carlos = Client(
        household_id=household.id,
        first_name="Carlos",
        last_name="Garcia",
        date_of_birth=date_from_age(66),
        email_primary="carlos.garcia@example.com",
        marital_status=MaritalStatus.married,
        employment_status="Retired",
        kyc_status=KycStatus.approved,
        firm_id=FIRM_ID,
        password_hash=_pw,
    )
    await add(session, carlos)

    elena = Client(
        household_id=household.id,
        first_name="Elena",
        last_name="Garcia",
        date_of_birth=date_from_age(64),
        email_primary="elena.garcia@example.com",
        marital_status=MaritalStatus.married,
        employment_status="Retired",
        kyc_status=KycStatus.approved,
        firm_id=FIRM_ID,
        password_hash=_pw,
    )
    await add(session, elena)

    household.primary_client_id = carlos.id
    session.add(household)
    await session.flush()

    session.add(Relationship(
        household_id=household.id, from_client_id=carlos.id, to_client_id=elena.id,
        relationship_type=RelationshipType.spouse, firm_id=FIRM_ID,
    ))
    await session.flush()

    carlos_ira = FinancialAccount(
        household_id=household.id, account_number="GAR-IRA-C",
        account_name="Carlos Garcia Traditional IRA",
        account_type=AccountType.ira, custodian_or_institution="Schwab",
        current_market_value=Decimal("450_000.00"), tax_deferred=True,
        managed_flag=True, opened_date=date(1998, 3, 1), firm_id=FIRM_ID,
    )
    await add(session, carlos_ira)

    elena_ira = FinancialAccount(
        household_id=household.id, account_number="GAR-IRA-E",
        account_name="Elena Garcia Traditional IRA",
        account_type=AccountType.ira, custodian_or_institution="Schwab",
        current_market_value=Decimal("320_000.00"), tax_deferred=True,
        managed_flag=True, opened_date=date(2001, 6, 1), firm_id=FIRM_ID,
    )
    await add(session, elena_ira)

    annuity = FinancialAccount(
        household_id=household.id, account_number="GAR-ANN-001",
        account_name="Garcia Joint Annuity",
        account_type=AccountType.annuity, custodian_or_institution="Pacific Life",
        current_market_value=Decimal("210_000.00"), managed_flag=False,
        held_away=True, opened_date=date(2015, 1, 1), firm_id=FIRM_ID,
    )
    await add(session, annuity)

    # Parties
    for acct, owner, beneficiary in [
        (carlos_ira, carlos, elena),
        (elena_ira, elena, carlos),
    ]:
        await add(session, FinancialAccountParty(
            financial_account_id=acct.id, client_id=owner.id,
            role=PartyRole.primary_owner, ownership_percentage=Decimal("100.00"),
            is_primary_contact=True, firm_id=FIRM_ID,
        ))
        await add(session, FinancialAccountParty(
            financial_account_id=acct.id, client_id=beneficiary.id,
            role=PartyRole.beneficiary, firm_id=FIRM_ID,
        ))

    # RMD withdrawals (Carlos, last 2 years)
    for year in [2024, 2025]:
        txn = Transaction(
            financial_account_id=carlos_ira.id,
            transaction_type=TransactionType.withdrawal,
            transaction_date=datetime(year, 12, 1, 0, 0, tzinfo=timezone.utc),
            amount=Decimal("16_400.00"),
            description=f"Required Minimum Distribution {year}",
            tax_relevant=True, firm_id=FIRM_ID,
        )
        await add(session, txn)

    # Conservative positions in carlos_ira
    for symbol, name, sec_type, qty, price, basis in [
        ("VTINX", "Vanguard Target Retirement Income", SecurityType.mutual_fund, Decimal("3000"), Decimal("32.10"), Decimal("68_000.00")),
        ("BND", "Vanguard Total Bond ETF", SecurityType.etf, Decimal("1200"), Decimal("72.80"), Decimal("80_000.00")),
        ("VCSH", "Vanguard Short-Term Corporate Bond ETF", SecurityType.etf, Decimal("800"), Decimal("78.90"), Decimal("58_000.00")),
    ]:
        pos = Position(
            financial_account_id=carlos_ira.id, symbol=symbol, security_name=name,
            security_type=sec_type,
            quantity=qty, unit_price=price,
            market_value=(qty * price).quantize(Decimal("0.01")),
            cost_basis=basis, firm_id=FIRM_ID,
        )
        await add(session, pos)

    for client, tolerance, score in [
        (carlos, RiskTolerance.conservative, Decimal("25.0")),
        (elena, RiskTolerance.conservative, Decimal("22.0")),
    ]:
        await add(session, RiskProfile(
            client_id=client.id,
            assessment_date=datetime(2025, 3, 1, tzinfo=timezone.utc),
            risk_tolerance=tolerance, risk_score=score,
            time_horizon_years=20,
            liquidity_needs="12 months cash reserve",
            next_review_due=date(2026, 3, 1),
            firm_id=FIRM_ID,
        ))

    await add(session, Goal(
        household_id=household.id, client_id=carlos.id,
        goal_name="Garcia Legacy & Estate",
        goal_type=GoalType.legacy_estate,
        target_amount=Decimal("500_000.00"),
        current_progress_amount=Decimal("980_000.00"),
        priority=1, status=GoalStatus.on_track, firm_id=FIRM_ID,
    ))

    for doc_type, title, path in [
        (DocumentType.will_or_trust, "Garcia Revocable Living Trust", "docs/garcia/trust_2024.pdf"),
        (DocumentType.financial_plan, "Garcia Retirement Income Plan 2025", "docs/garcia/income_plan_2025.pdf"),
    ]:
        await add(session, Document(
            household_id=household.id, client_id=carlos.id,
            document_type=doc_type, title=title,
            file_storage_path=path, is_signed=True, firm_id=FIRM_ID,
        ))

    await add(session, LifeEvent(
        household_id=household.id, client_id=carlos.id,
        event_type=LifeEventType.retirement,
        event_date=date(2024, 6, 1),
        description="Carlos retired from 32-year career at Garcia & Associates CPA firm.",
        impact_notes="Began Social Security benefits. Initiated RMD planning. Adjusted portfolio to conservative allocation.",
        firm_id=FIRM_ID,
    ))


# ---------------------------------------------------------------------------
# Family 3 — Michael Thompson (single, late career, age 52)
# ---------------------------------------------------------------------------

async def seed_thompson(session: AsyncSession) -> None:
    print("  → Thompson (single)")

    household = Household(
        name="Thompson Household",
        firm_id=FIRM_ID, primary_advisor_id=ADVISOR_ID,
        total_aum=Decimal("620_000.00"),
        tags=["single", "pre-retirement"],
    )
    await add(session, household)
    await assign_advisors(session, household, [
        (ADVISOR_ID, AdvisorRole.lead_advisor, True),
        (ADVISOR_TAX_ID, AdvisorRole.tax_specialist, False),
        (ADVISOR_RET_ID, AdvisorRole.retirement_specialist, False),
    ])

    michael = Client(
        household_id=household.id,
        first_name="Michael", last_name="Thompson",
        date_of_birth=date_from_age(52),
        email_primary="michael.thompson@example.com",
        marital_status=MaritalStatus.single,
        employment_status="Employed",
        occupation="Software Architect",
        employer="CloudSoft Inc.",
        net_worth_estimated=Decimal("820_000.00"),
        annual_income=Decimal("220_000.00"),
        kyc_status=KycStatus.approved,
        firm_id=FIRM_ID,
        password_hash=_pw,
    )
    await add(session, michael)
    household.primary_client_id = michael.id
    session.add(household)
    await session.flush()

    brokerage = FinancialAccount(
        household_id=household.id, account_number="THO-BROK-001",
        account_name="Thompson Taxable Brokerage",
        account_type=AccountType.brokerage, custodian_or_institution="Schwab",
        current_market_value=Decimal("310_000.00"), managed_flag=True,
        opened_date=date(2008, 5, 1), firm_id=FIRM_ID,
    )
    await add(session, brokerage)

    k401 = FinancialAccount(
        household_id=household.id, account_number="THO-401K-001",
        account_name="Thompson 401(k) — CloudSoft",
        account_type=AccountType.k401, custodian_or_institution="Fidelity",
        current_market_value=Decimal("240_000.00"), tax_deferred=True,
        managed_flag=False, held_away=True, firm_id=FIRM_ID,
    )
    await add(session, k401)

    roth = FinancialAccount(
        household_id=household.id, account_number="THO-ROTH-001",
        account_name="Thompson Roth IRA",
        account_type=AccountType.roth_ira, custodian_or_institution="Schwab",
        current_market_value=Decimal("70_000.00"), managed_flag=True,
        held_away=False, firm_id=FIRM_ID,
    )
    await add(session, roth)

    for acct in [brokerage, k401, roth]:
        await add(session, FinancialAccountParty(
            financial_account_id=acct.id, client_id=michael.id,
            role=PartyRole.primary_owner, ownership_percentage=Decimal("100.00"),
            is_primary_contact=True, firm_id=FIRM_ID,
        ))

    for symbol, qty, price, basis in [
        ("QQQ", Decimal("400"), Decimal("480.00"), Decimal("120_000.00")),
        ("VTI", Decimal("300"), Decimal("240.50"), Decimal("55_000.00")),
        ("NVDA", Decimal("150"), Decimal("850.00"), Decimal("40_000.00")),
    ]:
        pos = Position(
            financial_account_id=brokerage.id, symbol=symbol,
            security_type=SecurityType.etf if symbol in ("QQQ", "VTI") else SecurityType.equity,
            quantity=qty, unit_price=price,
            market_value=(qty * price).quantize(Decimal("0.01")),
            cost_basis=basis, firm_id=FIRM_ID,
        )
        await add(session, pos)

    await add(session, RiskProfile(
        client_id=michael.id,
        assessment_date=datetime(2025, 4, 1, tzinfo=timezone.utc),
        risk_tolerance=RiskTolerance.moderately_aggressive,
        risk_score=Decimal("68.0"), time_horizon_years=8,
        liquidity_needs="3 months cash reserve",
        next_review_due=date(2026, 4, 1),
        firm_id=FIRM_ID,
    ))

    await add(session, Goal(
        household_id=household.id, client_id=michael.id,
        goal_name="Early Retirement at 60",
        goal_type=GoalType.retirement,
        target_amount=Decimal("2_500_000.00"),
        target_date=date(2034, 1, 1),
        current_progress_amount=Decimal("620_000.00"),
        priority=1, status=GoalStatus.on_track, firm_id=FIRM_ID,
    ))


# ---------------------------------------------------------------------------
# Family 4 — The Nguyens (young dual-income family, ages 38 / 36)
# ---------------------------------------------------------------------------

async def seed_nguyens(session: AsyncSession) -> None:
    print("  → Nguyen family")

    household = Household(
        name="Nguyen Family",
        firm_id=FIRM_ID, primary_advisor_id=ADVISOR_ID,
        total_aum=Decimal("185_000.00"),
        tags=["young-family", "education-planning"],
    )
    await add(session, household)
    await assign_advisors(session, household, [
        (ADVISOR_ID, AdvisorRole.lead_advisor, True),
        (ADVISOR_RET_ID, AdvisorRole.retirement_specialist, False),
    ])

    minh = Client(
        household_id=household.id,
        first_name="Minh", last_name="Nguyen",
        date_of_birth=date_from_age(38),
        email_primary="minh.nguyen@example.com",
        marital_status=MaritalStatus.married,
        employment_status="Employed",
        occupation="Product Manager",
        employer="TechCo",
        annual_income=Decimal("130_000.00"),
        kyc_status=KycStatus.approved,
        firm_id=FIRM_ID,
        password_hash=_pw,
    )
    await add(session, minh)

    linh = Client(
        household_id=household.id,
        first_name="Linh", last_name="Nguyen",
        date_of_birth=date_from_age(36),
        email_primary="linh.nguyen@example.com",
        marital_status=MaritalStatus.married,
        employment_status="Employed",
        occupation="Nurse Practitioner",
        employer="Regional Medical Center",
        annual_income=Decimal("115_000.00"),
        kyc_status=KycStatus.approved,
        firm_id=FIRM_ID,
        password_hash=_pw,
    )
    await add(session, linh)

    household.primary_client_id = minh.id
    session.add(household)
    await session.flush()

    session.add(Relationship(
        household_id=household.id, from_client_id=minh.id, to_client_id=linh.id,
        relationship_type=RelationshipType.spouse, firm_id=FIRM_ID,
    ))
    await session.flush()

    minh_401k = FinancialAccount(
        household_id=household.id, account_number="NGU-401K-M",
        account_name="Minh Nguyen 401(k)",
        account_type=AccountType.k401, custodian_or_institution="Fidelity",
        current_market_value=Decimal("85_000.00"), tax_deferred=True,
        managed_flag=False, held_away=True, firm_id=FIRM_ID,
    )
    await add(session, minh_401k)

    linh_403b = FinancialAccount(
        household_id=household.id, account_number="NGU-403B-L",
        account_name="Linh Nguyen 403(b)",
        account_type=AccountType.b403, custodian_or_institution="TIAA",
        current_market_value=Decimal("65_000.00"), tax_deferred=True,
        managed_flag=False, held_away=True, firm_id=FIRM_ID,
    )
    await add(session, linh_403b)

    brokerage = FinancialAccount(
        household_id=household.id, account_number="NGU-BROK-001",
        account_name="Nguyen Joint Brokerage",
        account_type=AccountType.brokerage, custodian_or_institution="Vanguard",
        current_market_value=Decimal("35_000.00"), managed_flag=True, firm_id=FIRM_ID,
    )
    await add(session, brokerage)

    for acct, owner in [(minh_401k, minh), (linh_403b, linh), (brokerage, minh)]:
        await add(session, FinancialAccountParty(
            financial_account_id=acct.id, client_id=owner.id,
            role=PartyRole.primary_owner, ownership_percentage=Decimal("100.00"),
            is_primary_contact=True, firm_id=FIRM_ID,
        ))

    # Goals
    await add(session, Goal(
        household_id=household.id, client_id=minh.id,
        goal_name="Nguyen Retirement",
        goal_type=GoalType.retirement,
        target_amount=Decimal("3_000_000.00"),
        target_date=date(2052, 1, 1),
        current_progress_amount=Decimal("185_000.00"),
        priority=1, status=GoalStatus.on_track, firm_id=FIRM_ID,
    ))
    await add(session, Goal(
        household_id=household.id, client_id=minh.id,
        goal_name="Emma College Fund",
        goal_type=GoalType.education,
        target_amount=Decimal("200_000.00"),
        target_date=date(2035, 9, 1),
        current_progress_amount=Decimal("15_000.00"),
        priority=2, status=GoalStatus.on_track, firm_id=FIRM_ID,
    ))
    await add(session, Goal(
        household_id=household.id, client_id=minh.id,
        goal_name="Jack College Fund",
        goal_type=GoalType.education,
        target_amount=Decimal("200_000.00"),
        target_date=date(2038, 9, 1),
        current_progress_amount=Decimal("8_000.00"),
        priority=3, status=GoalStatus.on_track, firm_id=FIRM_ID,
    ))

    for client, tolerance, score in [
        (minh, RiskTolerance.moderate, Decimal("55.0")),
        (linh, RiskTolerance.moderate, Decimal("53.0")),
    ]:
        await add(session, RiskProfile(
            client_id=client.id,
            assessment_date=datetime(2025, 5, 1, tzinfo=timezone.utc),
            risk_tolerance=tolerance, risk_score=score,
            time_horizon_years=27,
            liquidity_needs="6 months emergency fund",
            next_review_due=date(2026, 5, 1),
            firm_id=FIRM_ID,
        ))

    await add(session, LifeEvent(
        household_id=household.id, client_id=minh.id,
        event_type=LifeEventType.birth_adoption,
        event_date=date(2017, 4, 12),
        description="Birth of first child, Emma Nguyen.",
        impact_notes="Opened 529 college savings plan. Purchased term life insurance.",
        firm_id=FIRM_ID,
    ))


# ---------------------------------------------------------------------------
# Family 5 — Patricia Wilson (widowed, age 70, estate planning focus)
# ---------------------------------------------------------------------------

async def seed_wilson(session: AsyncSession) -> None:
    print("  → Wilson (widowed)")

    household = Household(
        name="Wilson Household",
        firm_id=FIRM_ID, primary_advisor_id=ADVISOR_ID,
        total_aum=Decimal("890_000.00"),
        total_net_worth_estimated=Decimal("1_400_000.00"),
        tags=["widowed", "estate-planning"],
    )
    await add(session, household)
    await assign_advisors(session, household, [
        (ADVISOR_ID, AdvisorRole.lead_advisor, True),
        (ADVISOR_ESTATE_ID, AdvisorRole.estate_planner, False),
        (ADVISOR_INS_ID, AdvisorRole.insurance_specialist, False),
    ])

    patricia = Client(
        household_id=household.id,
        first_name="Patricia", last_name="Wilson",
        date_of_birth=date_from_age(70),
        email_primary="patricia.wilson@example.com",
        marital_status=MaritalStatus.widowed,
        employment_status="Retired",
        kyc_status=KycStatus.approved,
        net_worth_estimated=Decimal("1_400_000.00"),
        firm_id=FIRM_ID,
        password_hash=_pw,
    )
    await add(session, patricia)
    household.primary_client_id = patricia.id
    session.add(household)
    await session.flush()

    ira = FinancialAccount(
        household_id=household.id, account_number="WIL-IRA-001",
        account_name="Patricia Wilson Inherited IRA",
        account_type=AccountType.ira, custodian_or_institution="Merrill",
        current_market_value=Decimal("540_000.00"), tax_deferred=True,
        managed_flag=True, firm_id=FIRM_ID,
    )
    await add(session, ira)

    brokerage = FinancialAccount(
        household_id=household.id, account_number="WIL-BROK-001",
        account_name="Wilson Taxable Brokerage",
        account_type=AccountType.brokerage, custodian_or_institution="Merrill",
        current_market_value=Decimal("350_000.00"), managed_flag=True,
        firm_id=FIRM_ID,
    )
    await add(session, brokerage)

    for acct in [ira, brokerage]:
        await add(session, FinancialAccountParty(
            financial_account_id=acct.id, client_id=patricia.id,
            role=PartyRole.primary_owner, ownership_percentage=Decimal("100.00"),
            is_primary_contact=True, firm_id=FIRM_ID,
        ))

    # Conservative positions
    for symbol, qty, price, basis in [
        ("VWINX", Decimal("5000"), Decimal("22.80"), Decimal("90_000.00")),
        ("BND", Decimal("2000"), Decimal("72.80"), Decimal("120_000.00")),
        ("VYM", Decimal("1500"), Decimal("118.50"), Decimal("140_000.00")),
    ]:
        pos = Position(
            financial_account_id=brokerage.id, symbol=symbol,
            security_type=SecurityType.mutual_fund if symbol == "VWINX" else SecurityType.etf,
            quantity=qty, unit_price=price,
            market_value=(qty * price).quantize(Decimal("0.01")),
            cost_basis=basis, firm_id=FIRM_ID,
        )
        await add(session, pos)

    await add(session, RiskProfile(
        client_id=patricia.id,
        assessment_date=datetime(2025, 6, 1, tzinfo=timezone.utc),
        risk_tolerance=RiskTolerance.conservative,
        risk_score=Decimal("18.0"), time_horizon_years=15,
        liquidity_needs="18 months cash reserve",
        next_review_due=date(2026, 6, 1),
        firm_id=FIRM_ID,
    ))

    await add(session, Goal(
        household_id=household.id, client_id=patricia.id,
        goal_name="Wilson Estate & Legacy",
        goal_type=GoalType.legacy_estate,
        target_amount=Decimal("1_000_000.00"),
        current_progress_amount=Decimal("890_000.00"),
        priority=1, status=GoalStatus.on_track, firm_id=FIRM_ID,
    ))

    for doc_type, title, path in [
        (DocumentType.will_or_trust, "Patricia Wilson Last Will & Testament", "docs/wilson/will_2025.pdf"),
        (DocumentType.will_or_trust, "Wilson Revocable Trust Agreement", "docs/wilson/trust_2025.pdf"),
        (DocumentType.financial_plan, "Wilson Estate & Income Plan 2025", "docs/wilson/estate_plan_2025.pdf"),
    ]:
        await add(session, Document(
            household_id=household.id, client_id=patricia.id,
            document_type=doc_type, title=title,
            file_storage_path=path, is_signed=True, firm_id=FIRM_ID,
        ))

    await add(session, LifeEvent(
        household_id=household.id, client_id=patricia.id,
        event_type=LifeEventType.death,
        event_date=date(2024, 2, 18),
        description="Passing of spouse, Harold Wilson.",
        impact_notes="Inherited IRA established. Updated all beneficiary designations. Estate tax planning initiated.",
        firm_id=FIRM_ID,
    ))


# ---------------------------------------------------------------------------
# Second firm — Pinnacle Capital Advisors (cross-firm isolation testing)
# ---------------------------------------------------------------------------

async def seed_firm_2(session: AsyncSession) -> None:
    """Minimal second firm: one advisor + one household + one client.

    Used exclusively to verify that advisors and clients of FIRM_1 get 404
    when attempting to access FIRM_2 resources and vice-versa.
    """
    print("  → Firm 2 (cross-firm isolation testing)")

    from sqlalchemy import select as sa_select

    # Skip if already present (idempotent).
    existing = await session.execute(
        sa_select(Firm).where(Firm.id == FIRM_2_ID).limit(1)
    )
    if existing.scalar() is not None:
        print("    (already seeded — skipping Firm 2)")
        return

    firm2 = Firm(
        id=FIRM_2_ID,
        name="Pinnacle Capital Advisors",
        legal_name="Pinnacle Capital Advisors LLC",
        firm_type=FirmType.ria,
        crd_number="999999",
        email="info@pinnaclecapital.example.com",
        phone="555-800-1000",
        website="https://pinnaclecapital.example.com",
        address={"street": "10 Capital Plaza", "city": "Chicago", "state": "IL", "zip": "60601"},
        aum=Decimal("850_000_000.00"),
        status=RecordStatus.active,
    )
    await add(session, firm2)

    advisor2 = Advisor(
        id=ADVISOR_FIRM2_ID,
        firm_id=FIRM_2_ID,
        first_name="Ann",
        last_name="Stanhope",
        email="astanhope@pinnaclecapital.example.com",
        phone="555-800-2001",
        title="Senior Financial Advisor",
        crd_number="B200001",
        specialties=[AdvisorSpecialty.wealth_management.value],
        status=RecordStatus.active,
        password_hash=_pw,
    )
    await add(session, advisor2)

    household2 = Household(
        name="Miller",
        firm_id=FIRM_2_ID,
        primary_advisor_id=ADVISOR_FIRM2_ID,
        total_aum=Decimal("1_200_000.00"),
        total_net_worth_estimated=Decimal("2_000_000.00"),
        tax_filing_status="Married Filing Jointly",
        tags=["firm2-test"],
    )
    await add(session, household2)

    # Advisor assignment
    assign2 = AdvisorAssignment(
        firm_id=FIRM_2_ID,
        advisor_id=ADVISOR_FIRM2_ID,
        household_id=household2.id,
        role=AdvisorRole.lead_advisor,
        is_primary=True,
    )
    await add(session, assign2)

    client2 = Client(
        household_id=household2.id,
        first_name="Diana",
        last_name="Miller",
        date_of_birth=date(1975, 6, 15),
        email_primary="dmiller@example.com",
        kyc_status=KycStatus.approved,
        firm_id=FIRM_2_ID,
        password_hash=_pw,
    )
    await add(session, client2)

    household2.primary_client_id = client2.id
    await session.flush()
    await session.refresh(household2)


# ---------------------------------------------------------------------------
# Idempotency guard
# ---------------------------------------------------------------------------

async def is_already_seeded(session: AsyncSession) -> bool:
    from sqlalchemy import select as sa_select, text as sa_text
    try:
        result = await session.execute(
            sa_select(Household).where(Household.firm_id == FIRM_ID).limit(1)
        )
        return result.scalar() is not None
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Dev/test account — Bob Client
# ---------------------------------------------------------------------------

async def seed_bob_client(session: AsyncSession) -> None:
    print("  → Bob Client (dev/test)")

    household = Household(
        name="Bob Client",
        firm_id=FIRM_ID,
        primary_advisor_id=ADVISOR_BOB_ID,
        total_aum=Decimal("0.00"),
        total_net_worth_estimated=Decimal("0.00"),
        tax_filing_status="Single",
        tags=["dev-test"],
    )
    await add(session, household)
    await assign_advisors(session, household, [
        (ADVISOR_BOB_ID, AdvisorRole.lead_advisor, True),
    ])

    bob = Client(
        household_id=household.id,
        first_name="Bob",
        last_name="Client",
        date_of_birth=date(1990, 1, 1),
        email_primary="bobclient@gmail.com",
        kyc_status=KycStatus.approved,
        firm_id=FIRM_ID,
        password_hash=_pw,
    )
    await add(session, bob)

    household.primary_client_id = bob.id
    await session.flush()
    await session.refresh(household)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

async def main() -> None:
    print("UCR seed script starting...")

    async with SessionFactory() as session:
        if await is_already_seeded(session):
            print("Database already contains seed data for FIRM_ID=00000000-...-0001. Skipping.")
            print("To re-seed, truncate the tables first.")
            return

        try:
            await seed_firm_and_advisors(session)
            await seed_andersons(session)
            await seed_garcias(session)
            await seed_thompson(session)
            await seed_nguyens(session)
            await seed_wilson(session)
            await seed_bob_client(session)
            await seed_firm_2(session)
            await session.commit()
            print("✓ Seed complete — 2 firms, 2 practices, 7 advisors, 7 households inserted.")
        except Exception as exc:
            await session.rollback()
            print(f"✗ Seed failed: {exc}", file=sys.stderr)
            raise

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
