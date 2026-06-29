-- ============================================================================
-- Unified Client Record (UCR) - Comprehensive SQL DDL (PostgreSQL syntax)
-- For Financial Advisor / Wealth Management Software
-- ============================================================================
-- This is a representative core schema (normalized where beneficial, with JSONB
-- for flexibility). It supports householding, complex ownership via junction
-- tables, custodian integration, compliance, planning, and extensibility.
--
-- Key Features:
-- - UUID primary keys (gen_random_uuid())
-- - JSONB for custom_attributes, flexible fields, and complex data (addresses, lots)
-- - Junction tables for many-to-many (FinancialAccountParty, Relationship)
-- - Audit columns + optional full audit table
-- - Foreign keys with ON DELETE/UPDATE behavior
-- - Indexes for common queries (client lookup, household rollups, recent activity)
-- - CHECK constraints and Enums via CHECK or separate lookup tables
-- - Comments for clarity
--
-- Recommended: Use this as a starting point. Add partitioning by firm_id or
-- created_at for large scale. Implement row-level security (RLS) for multi-tenant.
-- Sensitive fields (ssn_tax_id, etc.) should use pgcrypto or application-level
-- encryption. Full audit logging via triggers or separate table recommended.
--
-- Generated: 2026-06-25 | Inspired by Salesforce FSC + Industry Best Practices
-- ============================================================================

-- Enable extensions if needed
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS pgcrypto;  -- For encryption functions if used at DB level

-- ============================================================================
-- CORE IDENTITY & HOUSEHOLD
-- ============================================================================

CREATE TABLE household (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    external_ids        JSONB,                          -- e.g. {"source1": "id1", "source2": "id2"}
    name                VARCHAR(255) NOT NULL,
    household_type      VARCHAR(50) CHECK (household_type IN ('Nuclear Family', 'Multi-Generational', 'Trust', 'Business Entity', 'Other')),
    primary_client_id   UUID,
    primary_advisor_id  UUID,
    total_aum           NUMERIC(19,4),                  -- Derived/cached recommended
    total_net_worth_estimated NUMERIC(19,4),
    tax_filing_status   VARCHAR(100),
    estate_notes        TEXT,
    relationship_summary JSONB,
    firm_id             UUID NOT NULL,
    practice_id         UUID,
    status              VARCHAR(20) DEFAULT 'Active' CHECK (status IN ('Active', 'Inactive', 'Archived')),
    created_at          TIMESTAMPTZ DEFAULT NOW(),
    updated_at          TIMESTAMPTZ DEFAULT NOW(),
    created_by          UUID,
    source_system       VARCHAR(100),
    effective_from      DATE,
    effective_to        DATE,
    tags                TEXT[],
    custom_attributes   JSONB,
    CONSTRAINT fk_household_primary_client FOREIGN KEY (primary_client_id) REFERENCES client(id) ON DELETE SET NULL
);

CREATE INDEX idx_household_firm ON household(firm_id);
CREATE INDEX idx_household_name ON household USING gin (to_tsvector('english', name));

COMMENT ON TABLE household IS 'Top-level grouping for unified client view and AUM rollups. Central to 360° household view.';

-- ============================================================================

CREATE TABLE client (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    household_id        UUID REFERENCES household(id) ON DELETE CASCADE,
    external_ids        JSONB,
    first_name          VARCHAR(100) NOT NULL,
    last_name           VARCHAR(100) NOT NULL,
    middle_name         VARCHAR(100),
    preferred_name      VARCHAR(100),
    date_of_birth       DATE NOT NULL,
    ssn_tax_id          TEXT,                           -- Store encrypted/hashed only
    email_primary       VARCHAR(255),
    emails              JSONB,                          -- Array of objects or simple array
    phone_primary       VARCHAR(50),
    phones              JSONB,
    addresses           JSONB,                          -- Array of address objects
    marital_status      VARCHAR(30) CHECK (marital_status IN ('Single', 'Married', 'Divorced', 'Widowed', 'Domestic Partner')),
    employment_status   VARCHAR(100),
    occupation          VARCHAR(150),
    employer            VARCHAR(200),
    citizenship         VARCHAR(100),
    gender              VARCHAR(50),
    net_worth_estimated NUMERIC(19,4),
    annual_income       NUMERIC(19,4),
    communication_preferences JSONB,
    consent_flags       JSONB,
    kyc_status          VARCHAR(30) DEFAULT 'Pending' CHECK (kyc_status IN ('Pending', 'Approved', 'Review Required', 'Rejected')),
    kyc_last_reviewed   TIMESTAMPTZ,
    is_pii_sensitive    BOOLEAN DEFAULT TRUE,
    firm_id             UUID NOT NULL,
    practice_id         UUID,
    status              VARCHAR(20) DEFAULT 'Active',
    created_at          TIMESTAMPTZ DEFAULT NOW(),
    updated_at          TIMESTAMPTZ DEFAULT NOW(),
    created_by          UUID,
    source_system       VARCHAR(100),
    effective_from      DATE,
    effective_to        DATE,
    tags                TEXT[],
    custom_attributes   JSONB
);

CREATE INDEX idx_client_household ON client(household_id);
CREATE INDEX idx_client_name ON client(last_name, first_name);
CREATE INDEX idx_client_firm ON client(firm_id);
CREATE INDEX idx_client_dob ON client(date_of_birth);

COMMENT ON TABLE client IS 'Individual person record (maps to Person Account in Salesforce FSC style). PII-heavy; encrypt sensitive fields.';

-- ============================================================================

CREATE TABLE relationship (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    household_id        UUID REFERENCES household(id) ON DELETE CASCADE,
    from_client_id      UUID REFERENCES client(id) ON DELETE CASCADE,
    to_client_id        UUID REFERENCES client(id) ON DELETE CASCADE,
    to_external_party_id UUID,                         -- For non-client parties (CPA, attorney, etc.)
    relationship_type   VARCHAR(50) NOT NULL CHECK (relationship_type IN (
        'Spouse', 'Child', 'Parent', 'Sibling', 'Beneficiary', 'Trustee', 
        'Power of Attorney', 'CPA', 'Attorney', 'Financial Advisor', 'Business Partner', 'Other Professional', 'Other'
    )),
    role_details        JSONB,
    start_date          DATE,
    end_date            DATE,
    notes               TEXT,
    firm_id             UUID NOT NULL,
    created_at          TIMESTAMPTZ DEFAULT NOW(),
    updated_at          TIMESTAMPTZ DEFAULT NOW(),
    created_by          UUID,
    source_system       VARCHAR(100),
    custom_attributes   JSONB
);

CREATE INDEX idx_relationship_from ON relationship(from_client_id);
CREATE INDEX idx_relationship_to ON relationship(to_client_id);
CREATE INDEX idx_relationship_household ON relationship(household_id);

COMMENT ON TABLE relationship IS 'Models family, professional, and legal relationships. Supports complex household structures and external advisors/professionals.';

-- ============================================================================
-- FINANCIAL ACCOUNTS & HOLDINGS
-- ============================================================================

CREATE TABLE financial_account (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    household_id            UUID REFERENCES household(id) ON DELETE CASCADE,
    external_ids            JSONB,
    account_number          VARCHAR(100) NOT NULL,
    account_name            VARCHAR(255),
    account_type            VARCHAR(50) NOT NULL CHECK (account_type IN (
        'Brokerage', 'IRA', 'Roth IRA', '401k', '403b', 'Checking', 'Savings', 
        'Money Market', 'CD', 'Credit Card', 'Mortgage', 'Home Equity', 
        'Whole Life', 'Term Life', 'Annuity', 'Trust Account', 'Other'
    )),
    custodian_or_institution VARCHAR(200) NOT NULL,
    status                  VARCHAR(20) DEFAULT 'Active' CHECK (status IN ('Active', 'Closed', 'Pending', 'Frozen')),
    opened_date             DATE,
    closed_date             DATE,
    current_market_value    NUMERIC(19,4),
    cash_balance            NUMERIC(19,4),
    cost_basis              NUMERIC(19,4),
    managed_flag            BOOLEAN DEFAULT FALSE,      -- Critical for AUM calculations
    held_away               BOOLEAN DEFAULT FALSE,
    tax_deferred            BOOLEAN,
    registration_type       VARCHAR(100),
    fee_details             JSONB,
    performance_summary     JSONB,
    firm_id                 UUID NOT NULL,
    practice_id             UUID,
    created_at              TIMESTAMPTZ DEFAULT NOW(),
    updated_at              TIMESTAMPTZ DEFAULT NOW(),
    created_by              UUID,
    source_system           VARCHAR(100),
    effective_from          DATE,
    effective_to            DATE,
    tags                    TEXT[],
    custom_attributes       JSONB
);

CREATE INDEX idx_financial_account_household ON financial_account(household_id);
CREATE INDEX idx_financial_account_custodian ON financial_account(custodian_or_institution);
CREATE INDEX idx_financial_account_type ON financial_account(account_type);
CREATE UNIQUE INDEX idx_financial_account_number_unique ON financial_account(account_number, custodian_or_institution) WHERE status = 'Active';

COMMENT ON TABLE financial_account IS 'Core financial account object (brokerage, retirement, banking, insurance, loans). Supports managed vs held-away distinction.';

-- ============================================================================

CREATE TABLE financial_account_party (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    financial_account_id    UUID NOT NULL REFERENCES financial_account(id) ON DELETE CASCADE,
    client_id               UUID REFERENCES client(id) ON DELETE CASCADE,
    external_party_id       UUID,                       -- For non-client owners/beneficiaries
    role                    VARCHAR(50) NOT NULL CHECK (role IN (
        'Primary Owner', 'Joint Owner', 'Beneficiary', 'Trustee', 
        'Authorized Signer', 'Power of Attorney', 'Contingent Beneficiary', 'Other'
    )),
    ownership_percentage    NUMERIC(5,2) CHECK (ownership_percentage >= 0 AND ownership_percentage <= 100),
    is_primary_contact      BOOLEAN DEFAULT FALSE,
    start_date              DATE,
    end_date                DATE,
    notes                   TEXT,
    firm_id                 UUID NOT NULL,
    created_at              TIMESTAMPTZ DEFAULT NOW(),
    updated_at              TIMESTAMPTZ DEFAULT NOW(),
    created_by              UUID,
    source_system           VARCHAR(100),
    custom_attributes       JSONB
);

CREATE INDEX idx_fap_account ON financial_account_party(financial_account_id);
CREATE INDEX idx_fap_client ON financial_account_party(client_id);
CREATE INDEX idx_fap_role ON financial_account_party(role);

COMMENT ON TABLE financial_account_party IS 'Junction table defining ownership roles and relationships to Financial Accounts. Essential for accurate householding and compliance.';

-- ============================================================================

CREATE TABLE position (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    financial_account_id    UUID NOT NULL REFERENCES financial_account(id) ON DELETE CASCADE,
    external_ids            JSONB,
    symbol                  VARCHAR(20) NOT NULL,
    cusip                   VARCHAR(20),
    isin                    VARCHAR(20),
    security_name           VARCHAR(255),
    security_type           VARCHAR(50) CHECK (security_type IN ('Equity', 'Fixed Income', 'Mutual Fund', 'ETF', 'Alternative', 'Cash Equivalent', 'Option', 'Other')),
    asset_class             VARCHAR(100),
    quantity                NUMERIC(19,6) NOT NULL,
    unit_price              NUMERIC(19,4),
    market_value            NUMERIC(19,4),
    cost_basis              NUMERIC(19,4),
    acquired_date           DATE,
    lot_details             JSONB,                      -- Tax lots, acquisition details
    income_ytd              NUMERIC(19,4),
    firm_id                 UUID NOT NULL,
    created_at              TIMESTAMPTZ DEFAULT NOW(),
    updated_at              TIMESTAMPTZ DEFAULT NOW(),
    created_by              UUID,
    source_system           VARCHAR(100),
    custom_attributes       JSONB
);

CREATE INDEX idx_position_account ON position(financial_account_id);
CREATE INDEX idx_position_symbol ON position(symbol);

COMMENT ON TABLE position IS 'Granular holdings within a Financial Account. Supports lot-level tracking for tax and performance.';

-- ============================================================================

CREATE TABLE transaction (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    financial_account_id    UUID NOT NULL REFERENCES financial_account(id) ON DELETE CASCADE,
    position_id             UUID REFERENCES position(id) ON DELETE SET NULL,
    external_ids            JSONB,
    transaction_type        VARCHAR(50) NOT NULL CHECK (transaction_type IN (
        'Buy', 'Sell', 'Deposit', 'Withdrawal', 'Dividend', 'Interest', 
        'Fee', 'Transfer In', 'Transfer Out', 'Corporate Action', 'Other'
    )),
    transaction_date        TIMESTAMPTZ NOT NULL,
    settlement_date         DATE,
    amount                  NUMERIC(19,4) NOT NULL,
    quantity                NUMERIC(19,6),
    price                   NUMERIC(19,4),
    description             TEXT,
    source                  VARCHAR(100),
    reconciled              BOOLEAN DEFAULT FALSE,
    tax_relevant            BOOLEAN DEFAULT TRUE,
    firm_id                 UUID NOT NULL,
    created_at              TIMESTAMPTZ DEFAULT NOW(),
    updated_at              TIMESTAMPTZ DEFAULT NOW(),
    created_by              UUID,
    source_system           VARCHAR(100),
    custom_attributes       JSONB
);

CREATE INDEX idx_transaction_account ON transaction(financial_account_id);
CREATE INDEX idx_transaction_date ON transaction(transaction_date DESC);
CREATE INDEX idx_transaction_type ON transaction(transaction_type);

COMMENT ON TABLE transaction IS 'Detailed transaction history. Supports reconciliation and tax reporting.';

-- ============================================================================
-- PLANNING, GOALS & RISK
-- ============================================================================

CREATE TABLE goal (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    client_id               UUID REFERENCES client(id) ON DELETE CASCADE,
    household_id            UUID REFERENCES household(id) ON DELETE CASCADE,
    external_ids            JSONB,
    goal_name               VARCHAR(255) NOT NULL,
    goal_type               VARCHAR(50) CHECK (goal_type IN ('Retirement', 'Education', 'Home Purchase', 'Legacy/Estate', 'Major Purchase', 'Emergency Fund', 'Other')),
    target_amount           NUMERIC(19,4) NOT NULL,
    target_date             DATE,
    current_progress_amount NUMERIC(19,4),
    priority                SMALLINT CHECK (priority BETWEEN 1 AND 5),
    risk_level              VARCHAR(50),
    assumptions             JSONB,
    linked_account_ids      UUID[],
    status                  VARCHAR(30) DEFAULT 'On Track' CHECK (status IN ('On Track', 'Behind', 'Achieved', 'Paused', 'Cancelled')),
    firm_id                 UUID NOT NULL,
    created_at              TIMESTAMPTZ DEFAULT NOW(),
    updated_at              TIMESTAMPTZ DEFAULT NOW(),
    created_by              UUID,
    source_system           VARCHAR(100),
    custom_attributes       JSONB
);

CREATE INDEX idx_goal_client ON goal(client_id);
CREATE INDEX idx_goal_household ON goal(household_id);

COMMENT ON TABLE goal IS 'Client/household financial goals with progress tracking and assumptions.';

-- ============================================================================

CREATE TABLE risk_profile (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    client_id               UUID NOT NULL REFERENCES client(id) ON DELETE CASCADE,
    external_ids            JSONB,
    assessment_date         TIMESTAMPTZ NOT NULL,
    risk_tolerance          VARCHAR(30) NOT NULL CHECK (risk_tolerance IN ('Conservative', 'Moderately Conservative', 'Moderate', 'Moderately Aggressive', 'Aggressive')),
    risk_score              NUMERIC(5,2) CHECK (risk_score BETWEEN 1 AND 100),
    time_horizon_years      INTEGER,
    liquidity_needs         VARCHAR(100),
    investment_objectives   JSONB,
    knowledge_experience    VARCHAR(100),
    suitability_notes       TEXT,
    last_reviewed           TIMESTAMPTZ,
    next_review_due         DATE,
    firm_id                 UUID NOT NULL,
    created_at              TIMESTAMPTZ DEFAULT NOW(),
    updated_at              TIMESTAMPTZ DEFAULT NOW(),
    created_by              UUID,
    source_system           VARCHAR(100),
    custom_attributes       JSONB
);

CREATE INDEX idx_risk_profile_client ON risk_profile(client_id);
CREATE INDEX idx_risk_profile_date ON risk_profile(assessment_date DESC);

COMMENT ON TABLE risk_profile IS 'Suitability and risk assessment records. Supports regulatory compliance and personalized recommendations.';

-- ============================================================================
-- INTERACTIONS, DOCUMENTS & LIFE EVENTS
-- ============================================================================

CREATE TABLE interaction (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    client_id               UUID REFERENCES client(id) ON DELETE CASCADE,
    household_id            UUID REFERENCES household(id) ON DELETE SET NULL,
    external_ids            JSONB,
    interaction_type        VARCHAR(50) NOT NULL CHECK (interaction_type IN ('Meeting', 'Call', 'Email', 'Video Call', 'Review Meeting', 'Seminar', 'Webinar', 'Other')),
    subject                 VARCHAR(255),
    interaction_datetime    TIMESTAMPTZ NOT NULL,
    duration_minutes        INTEGER,
    participants            UUID[],                     -- Array of client/advisor UUIDs
    location                VARCHAR(255),
    summary                 TEXT,
    outcome                 TEXT,
    next_steps              TEXT,
    compliance_reviewed     BOOLEAN DEFAULT FALSE,
    recording_url           TEXT,
    firm_id                 UUID NOT NULL,
    created_at              TIMESTAMPTZ DEFAULT NOW(),
    updated_at              TIMESTAMPTZ DEFAULT NOW(),
    created_by              UUID,
    source_system           VARCHAR(100),
    custom_attributes       JSONB
);

CREATE INDEX idx_interaction_client ON interaction(client_id);
CREATE INDEX idx_interaction_date ON interaction(interaction_datetime DESC);

COMMENT ON TABLE interaction IS 'All client touchpoints (meetings, calls, emails). Critical for CRM functionality and compliance audit.';

-- ============================================================================

CREATE TABLE document (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    client_id               UUID REFERENCES client(id) ON DELETE CASCADE,
    household_id            UUID REFERENCES household(id) ON DELETE SET NULL,
    financial_account_id    UUID REFERENCES financial_account(id) ON DELETE SET NULL,
    external_ids            JSONB,
    document_type           VARCHAR(100) NOT NULL CHECK (document_type IN (
        'Account Statement', 'Tax Form (1099/1099-R/W-2)', 'KYC/Onboarding Packet', 
        'Financial Plan', 'Will or Trust', 'Contract/Agreement', 'ID Verification', 
        'Beneficiary Form', 'Performance Report', 'Other'
    )),
    title                   VARCHAR(255) NOT NULL,
    file_storage_path       TEXT NOT NULL,              -- Secure reference (encrypted storage)
    file_hash               VARCHAR(128),
    upload_date             TIMESTAMPTZ DEFAULT NOW(),
    effective_date          DATE,
    expiration_date         DATE,
    version                 VARCHAR(50),
    is_signed               BOOLEAN DEFAULT FALSE,
    e_signature_details     JSONB,
    access_log              JSONB,                      -- Who viewed/downloaded when
    firm_id                 UUID NOT NULL,
    created_at              TIMESTAMPTZ DEFAULT NOW(),
    updated_at              TIMESTAMPTZ DEFAULT NOW(),
    created_by              UUID,
    source_system           VARCHAR(100),
    custom_attributes       JSONB
);

CREATE INDEX idx_document_client ON document(client_id);
CREATE INDEX idx_document_type ON document(document_type);
CREATE INDEX idx_document_account ON document(financial_account_id);

COMMENT ON TABLE document IS 'Secure document vault with versioning, e-signature support, and access auditing.';

-- ============================================================================

CREATE TABLE life_event (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    client_id               UUID REFERENCES client(id) ON DELETE CASCADE,
    household_id            UUID REFERENCES household(id) ON DELETE SET NULL,
    external_ids            JSONB,
    event_type              VARCHAR(50) NOT NULL CHECK (event_type IN (
        'Marriage', 'Divorce', 'Birth/Adoption', 'Death', 'Retirement', 
        'Job Change', 'Inheritance/Wealth Event', 'Health Event', 
        'Home Purchase/Sale', 'Education Milestone', 'Other'
    )),
    event_date              DATE NOT NULL,
    description             TEXT,
    impact_notes            TEXT,
    linked_goal_ids         UUID[],
    linked_document_ids     UUID[],
    firm_id                 UUID NOT NULL,
    created_at              TIMESTAMPTZ DEFAULT NOW(),
    updated_at              TIMESTAMPTZ DEFAULT NOW(),
    created_by              UUID,
    source_system           VARCHAR(100),
    custom_attributes       JSONB
);

CREATE INDEX idx_life_event_client ON life_event(client_id);
CREATE INDEX idx_life_event_date ON life_event(event_date DESC);

COMMENT ON TABLE life_event IS 'Significant life milestones that impact financial planning and trigger reviews.';

-- ============================================================================
-- OPTIONAL: AUDIT / CHANGE LOG TABLE (recommended for full compliance)
-- ============================================================================

CREATE TABLE ucr_audit_log (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    table_name      VARCHAR(100) NOT NULL,
    record_id       UUID NOT NULL,
    action          VARCHAR(10) CHECK (action IN ('INSERT', 'UPDATE', 'DELETE')),
    changed_by      UUID,
    changed_at      TIMESTAMPTZ DEFAULT NOW(),
    old_values      JSONB,
    new_values      JSONB,
    firm_id         UUID,
    source_ip       INET
);

CREATE INDEX idx_audit_table_record ON ucr_audit_log(table_name, record_id);
CREATE INDEX idx_audit_changed_at ON ucr_audit_log(changed_at DESC);

COMMENT ON TABLE ucr_audit_log IS 'Central immutable audit trail for all UCR changes. Populate via triggers or application layer.';

-- ============================================================================
-- END OF CORE DDL
-- ============================================================================
-- Additional recommendations:
-- 1. Add triggers for updated_at maintenance.
-- 2. Implement RLS policies: CREATE POLICY ... USING (firm_id = current_setting('app.current_firm_id')::uuid);
-- 3. Materialized views for household AUM rollups and client 360 summary.
-- 4. Full-text search indexes on names, notes, summaries.
-- 5. Partition large transaction/position tables by date or firm.
-- 6. For production, consider separate schemas per major domain or use views for unified queries.
--
-- This schema pairs well with the accompanying JSON Schema for validation and the ERD diagram.
-- ============================================================================