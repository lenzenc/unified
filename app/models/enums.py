from enum import Enum


class HouseholdType(str, Enum):
    nuclear_family = "Nuclear Family"
    multi_generational = "Multi-Generational"
    trust = "Trust"
    business_entity = "Business Entity"
    other = "Other"


class RecordStatus(str, Enum):
    active = "Active"
    inactive = "Inactive"
    archived = "Archived"


class MaritalStatus(str, Enum):
    single = "Single"
    married = "Married"
    divorced = "Divorced"
    widowed = "Widowed"
    domestic_partner = "Domestic Partner"


class KycStatus(str, Enum):
    pending = "Pending"
    approved = "Approved"
    review_required = "Review Required"
    rejected = "Rejected"


class RelationshipType(str, Enum):
    spouse = "Spouse"
    child = "Child"
    parent = "Parent"
    sibling = "Sibling"
    beneficiary = "Beneficiary"
    trustee = "Trustee"
    power_of_attorney = "Power of Attorney"
    cpa = "CPA"
    attorney = "Attorney"
    financial_advisor = "Financial Advisor"
    business_partner = "Business Partner"
    other_professional = "Other Professional"
    other = "Other"


class AccountType(str, Enum):
    brokerage = "Brokerage"
    ira = "IRA"
    roth_ira = "Roth IRA"
    k401 = "401k"
    b403 = "403b"
    checking = "Checking"
    savings = "Savings"
    money_market = "Money Market"
    cd = "CD"
    credit_card = "Credit Card"
    mortgage = "Mortgage"
    home_equity = "Home Equity"
    whole_life = "Whole Life"
    term_life = "Term Life"
    annuity = "Annuity"
    trust_account = "Trust Account"
    other = "Other"


class AccountStatus(str, Enum):
    active = "Active"
    closed = "Closed"
    pending = "Pending"
    frozen = "Frozen"


class PartyRole(str, Enum):
    primary_owner = "Primary Owner"
    joint_owner = "Joint Owner"
    beneficiary = "Beneficiary"
    trustee = "Trustee"
    authorized_signer = "Authorized Signer"
    power_of_attorney = "Power of Attorney"
    contingent_beneficiary = "Contingent Beneficiary"
    other = "Other"


class SecurityType(str, Enum):
    equity = "Equity"
    fixed_income = "Fixed Income"
    mutual_fund = "Mutual Fund"
    etf = "ETF"
    alternative = "Alternative"
    cash_equivalent = "Cash Equivalent"
    option = "Option"
    other = "Other"


class TransactionType(str, Enum):
    buy = "Buy"
    sell = "Sell"
    deposit = "Deposit"
    withdrawal = "Withdrawal"
    dividend = "Dividend"
    interest = "Interest"
    fee = "Fee"
    transfer_in = "Transfer In"
    transfer_out = "Transfer Out"
    corporate_action = "Corporate Action"
    other = "Other"


class GoalType(str, Enum):
    retirement = "Retirement"
    education = "Education"
    home_purchase = "Home Purchase"
    legacy_estate = "Legacy/Estate"
    major_purchase = "Major Purchase"
    emergency_fund = "Emergency Fund"
    other = "Other"


class GoalStatus(str, Enum):
    on_track = "On Track"
    behind = "Behind"
    achieved = "Achieved"
    paused = "Paused"
    cancelled = "Cancelled"


class RiskTolerance(str, Enum):
    conservative = "Conservative"
    moderately_conservative = "Moderately Conservative"
    moderate = "Moderate"
    moderately_aggressive = "Moderately Aggressive"
    aggressive = "Aggressive"


class InteractionType(str, Enum):
    meeting = "Meeting"
    call = "Call"
    email = "Email"
    video_call = "Video Call"
    review_meeting = "Review Meeting"
    seminar = "Seminar"
    webinar = "Webinar"
    other = "Other"


class DocumentType(str, Enum):
    account_statement = "Account Statement"
    tax_form = "Tax Form (1099/1099-R/W-2)"
    kyc_onboarding = "KYC/Onboarding Packet"
    financial_plan = "Financial Plan"
    will_or_trust = "Will or Trust"
    contract_agreement = "Contract/Agreement"
    id_verification = "ID Verification"
    beneficiary_form = "Beneficiary Form"
    performance_report = "Performance Report"
    other = "Other"


class LifeEventType(str, Enum):
    marriage = "Marriage"
    divorce = "Divorce"
    birth_adoption = "Birth/Adoption"
    death = "Death"
    retirement = "Retirement"
    job_change = "Job Change"
    inheritance = "Inheritance/Wealth Event"
    health_event = "Health Event"
    home_purchase_sale = "Home Purchase/Sale"
    education_milestone = "Education Milestone"
    other = "Other"


class AuditAction(str, Enum):
    insert = "INSERT"
    update = "UPDATE"
    delete = "DELETE"


class FirmType(str, Enum):
    ria = "RIA"
    broker_dealer = "Broker-Dealer"
    hybrid = "Hybrid"
    bank = "Bank"
    insurance = "Insurance"
    family_office = "Family Office"
    other = "Other"


class AdvisorSpecialty(str, Enum):
    wealth_management = "Wealth Management"
    tax_planning = "Tax Planning"
    estate_planning = "Estate Planning"
    insurance_planning = "Insurance Planning"
    retirement_planning = "Retirement Planning"
    investment_management = "Investment Management"
    financial_planning = "Financial Planning"
    business_planning = "Business Planning"
    other = "Other"


class AdvisorRole(str, Enum):
    lead_advisor = "Lead Advisor"
    co_advisor = "Co-Advisor"
    wealth_manager = "Wealth Manager"
    tax_specialist = "Tax Specialist"
    estate_planner = "Estate Planner"
    insurance_specialist = "Insurance Specialist"
    retirement_specialist = "Retirement Specialist"
    associate_advisor = "Associate Advisor"
    servicing_advisor = "Servicing Advisor"
    other = "Other"
