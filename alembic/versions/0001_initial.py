"""Initial UCR schema

Revision ID: 0001
Revises:
Create Date: 2026-06-25

"""
from typing import Sequence, Union

from alembic import op

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # -----------------------------------------------------------------------
    # Extensions
    # -----------------------------------------------------------------------
    op.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"')
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto")

    # -----------------------------------------------------------------------
    # household (primary_client_id FK added post-create to break circular dep)
    # -----------------------------------------------------------------------
    op.execute("""
        CREATE TABLE IF NOT EXISTS household (
            id                          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            external_ids                JSONB,
            name                        VARCHAR(255) NOT NULL,
            household_type              VARCHAR(50) CHECK (household_type IN (
                                            'Nuclear Family','Multi-Generational','Trust',
                                            'Business Entity','Other')),
            primary_client_id           UUID,
            primary_advisor_id          UUID,
            total_aum                   NUMERIC(19,4),
            total_net_worth_estimated   NUMERIC(19,4),
            tax_filing_status           VARCHAR(100),
            estate_notes                TEXT,
            relationship_summary        JSONB,
            firm_id                     UUID NOT NULL,
            practice_id                 UUID,
            status                      VARCHAR(20) DEFAULT 'Active'
                                            CHECK (status IN ('Active','Inactive','Archived')),
            created_at                  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at                  TIMESTAMPTZ DEFAULT NOW(),
            created_by                  UUID,
            source_system               VARCHAR(100),
            effective_from              DATE,
            effective_to                DATE,
            tags                        TEXT[],
            custom_attributes           JSONB
        )
    """)

    # -----------------------------------------------------------------------
    # client
    # -----------------------------------------------------------------------
    op.execute("""
        CREATE TABLE IF NOT EXISTS client (
            id                          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            household_id                UUID REFERENCES household(id) ON DELETE CASCADE,
            external_ids                JSONB,
            first_name                  VARCHAR(100) NOT NULL,
            last_name                   VARCHAR(100) NOT NULL,
            middle_name                 VARCHAR(100),
            preferred_name              VARCHAR(100),
            date_of_birth               DATE NOT NULL,
            ssn_tax_id                  TEXT,
            email_primary               VARCHAR(255),
            emails                      JSONB,
            phone_primary               VARCHAR(50),
            phones                      JSONB,
            addresses                   JSONB,
            marital_status              VARCHAR(30) CHECK (marital_status IN (
                                            'Single','Married','Divorced','Widowed','Domestic Partner')),
            employment_status           VARCHAR(100),
            occupation                  VARCHAR(150),
            employer                    VARCHAR(200),
            citizenship                 VARCHAR(100),
            gender                      VARCHAR(50),
            net_worth_estimated         NUMERIC(19,4),
            annual_income               NUMERIC(19,4),
            communication_preferences   JSONB,
            consent_flags               JSONB,
            kyc_status                  VARCHAR(30) DEFAULT 'Pending'
                                            CHECK (kyc_status IN (
                                                'Pending','Approved','Review Required','Rejected')),
            kyc_last_reviewed           TIMESTAMPTZ,
            is_pii_sensitive            BOOLEAN DEFAULT TRUE,
            firm_id                     UUID NOT NULL,
            practice_id                 UUID,
            status                      VARCHAR(20) DEFAULT 'Active',
            created_at                  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at                  TIMESTAMPTZ DEFAULT NOW(),
            created_by                  UUID,
            source_system               VARCHAR(100),
            effective_from              DATE,
            effective_to                DATE,
            tags                        JSONB,
            custom_attributes           JSONB
        )
    """)

    # Now wire the circular FK on household -> client
    op.execute("""
        ALTER TABLE household
            ADD CONSTRAINT fk_household_primary_client
            FOREIGN KEY (primary_client_id) REFERENCES client(id) ON DELETE SET NULL
    """)

    # -----------------------------------------------------------------------
    # relationship
    # -----------------------------------------------------------------------
    op.execute("""
        CREATE TABLE IF NOT EXISTS relationship (
            id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            household_id        UUID REFERENCES household(id) ON DELETE CASCADE,
            from_client_id      UUID REFERENCES client(id) ON DELETE CASCADE,
            to_client_id        UUID REFERENCES client(id) ON DELETE CASCADE,
            to_external_party_id UUID,
            relationship_type   VARCHAR(50) NOT NULL CHECK (relationship_type IN (
                                    'Spouse','Child','Parent','Sibling','Beneficiary','Trustee',
                                    'Power of Attorney','CPA','Attorney','Financial Advisor',
                                    'Business Partner','Other Professional','Other')),
            role_details        JSONB,
            start_date          DATE,
            end_date            DATE,
            notes               TEXT,
            firm_id             UUID NOT NULL,
            created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at          TIMESTAMPTZ DEFAULT NOW(),
            created_by          UUID,
            source_system       VARCHAR(100),
            custom_attributes   JSONB
        )
    """)

    # -----------------------------------------------------------------------
    # financial_account
    # -----------------------------------------------------------------------
    op.execute("""
        CREATE TABLE IF NOT EXISTS financial_account (
            id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            household_id            UUID REFERENCES household(id) ON DELETE CASCADE,
            external_ids            JSONB,
            account_number          VARCHAR(100) NOT NULL,
            account_name            VARCHAR(255),
            account_type            VARCHAR(50) NOT NULL CHECK (account_type IN (
                                        'Brokerage','IRA','Roth IRA','401k','403b','Checking',
                                        'Savings','Money Market','CD','Credit Card','Mortgage',
                                        'Home Equity','Whole Life','Term Life','Annuity',
                                        'Trust Account','Other')),
            custodian_or_institution VARCHAR(200) NOT NULL,
            status                  VARCHAR(20) DEFAULT 'Active'
                                        CHECK (status IN ('Active','Closed','Pending','Frozen')),
            opened_date             DATE,
            closed_date             DATE,
            current_market_value    NUMERIC(19,4),
            cash_balance            NUMERIC(19,4),
            cost_basis              NUMERIC(19,4),
            managed_flag            BOOLEAN DEFAULT FALSE,
            held_away               BOOLEAN DEFAULT FALSE,
            tax_deferred            BOOLEAN,
            registration_type       VARCHAR(100),
            fee_details             JSONB,
            performance_summary     JSONB,
            firm_id                 UUID NOT NULL,
            practice_id             UUID,
            created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at              TIMESTAMPTZ DEFAULT NOW(),
            created_by              UUID,
            source_system           VARCHAR(100),
            effective_from          DATE,
            effective_to            DATE,
            tags                    TEXT[],
            custom_attributes       JSONB
        )
    """)

    # Partial unique index (not expressible in SQLAlchemy model __table_args__ without raw SQL)
    op.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_financial_account_number_unique
            ON financial_account(account_number, custodian_or_institution)
            WHERE status = 'Active'
    """)

    # -----------------------------------------------------------------------
    # financial_account_party
    # -----------------------------------------------------------------------
    op.execute("""
        CREATE TABLE IF NOT EXISTS financial_account_party (
            id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            financial_account_id    UUID NOT NULL REFERENCES financial_account(id) ON DELETE CASCADE,
            client_id               UUID REFERENCES client(id) ON DELETE CASCADE,
            external_party_id       UUID,
            role                    VARCHAR(50) NOT NULL CHECK (role IN (
                                        'Primary Owner','Joint Owner','Beneficiary','Trustee',
                                        'Authorized Signer','Power of Attorney',
                                        'Contingent Beneficiary','Other')),
            ownership_percentage    NUMERIC(5,2) CHECK (
                                        ownership_percentage >= 0 AND ownership_percentage <= 100),
            is_primary_contact      BOOLEAN DEFAULT FALSE,
            start_date              DATE,
            end_date                DATE,
            notes                   TEXT,
            firm_id                 UUID NOT NULL,
            created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at              TIMESTAMPTZ DEFAULT NOW(),
            created_by              UUID,
            source_system           VARCHAR(100),
            custom_attributes       JSONB
        )
    """)

    # -----------------------------------------------------------------------
    # position
    # -----------------------------------------------------------------------
    op.execute("""
        CREATE TABLE IF NOT EXISTS position (
            id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            financial_account_id    UUID NOT NULL REFERENCES financial_account(id) ON DELETE CASCADE,
            external_ids            JSONB,
            symbol                  VARCHAR(20) NOT NULL,
            cusip                   VARCHAR(20),
            isin                    VARCHAR(20),
            security_name           VARCHAR(255),
            security_type           VARCHAR(50) CHECK (security_type IN (
                                        'Equity','Fixed Income','Mutual Fund','ETF',
                                        'Alternative','Cash Equivalent','Option','Other')),
            asset_class             VARCHAR(100),
            quantity                NUMERIC(19,6) NOT NULL,
            unit_price              NUMERIC(19,4),
            market_value            NUMERIC(19,4),
            cost_basis              NUMERIC(19,4),
            acquired_date           DATE,
            lot_details             JSONB,
            income_ytd              NUMERIC(19,4),
            firm_id                 UUID NOT NULL,
            created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at              TIMESTAMPTZ DEFAULT NOW(),
            created_by              UUID,
            source_system           VARCHAR(100),
            custom_attributes       JSONB
        )
    """)

    # -----------------------------------------------------------------------
    # transaction
    # -----------------------------------------------------------------------
    op.execute("""
        CREATE TABLE IF NOT EXISTS transaction (
            id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            financial_account_id    UUID NOT NULL REFERENCES financial_account(id) ON DELETE CASCADE,
            position_id             UUID REFERENCES position(id) ON DELETE SET NULL,
            external_ids            JSONB,
            transaction_type        VARCHAR(50) NOT NULL CHECK (transaction_type IN (
                                        'Buy','Sell','Deposit','Withdrawal','Dividend','Interest',
                                        'Fee','Transfer In','Transfer Out','Corporate Action','Other')),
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
            created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at              TIMESTAMPTZ DEFAULT NOW(),
            created_by              UUID,
            source_system           VARCHAR(100),
            custom_attributes       JSONB
        )
    """)

    # -----------------------------------------------------------------------
    # goal
    # -----------------------------------------------------------------------
    op.execute("""
        CREATE TABLE IF NOT EXISTS goal (
            id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            client_id               UUID REFERENCES client(id) ON DELETE CASCADE,
            household_id            UUID REFERENCES household(id) ON DELETE CASCADE,
            external_ids            JSONB,
            goal_name               VARCHAR(255) NOT NULL,
            goal_type               VARCHAR(50) CHECK (goal_type IN (
                                        'Retirement','Education','Home Purchase','Legacy/Estate',
                                        'Major Purchase','Emergency Fund','Other')),
            target_amount           NUMERIC(19,4) NOT NULL,
            target_date             DATE,
            current_progress_amount NUMERIC(19,4),
            priority                SMALLINT CHECK (priority BETWEEN 1 AND 5),
            risk_level              VARCHAR(50),
            assumptions             JSONB,
            linked_account_ids      UUID[],
            status                  VARCHAR(30) DEFAULT 'On Track' CHECK (status IN (
                                        'On Track','Behind','Achieved','Paused','Cancelled')),
            firm_id                 UUID NOT NULL,
            created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at              TIMESTAMPTZ DEFAULT NOW(),
            created_by              UUID,
            source_system           VARCHAR(100),
            custom_attributes       JSONB
        )
    """)

    # -----------------------------------------------------------------------
    # risk_profile
    # -----------------------------------------------------------------------
    op.execute("""
        CREATE TABLE IF NOT EXISTS risk_profile (
            id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            client_id               UUID NOT NULL REFERENCES client(id) ON DELETE CASCADE,
            external_ids            JSONB,
            assessment_date         TIMESTAMPTZ NOT NULL,
            risk_tolerance          VARCHAR(30) NOT NULL CHECK (risk_tolerance IN (
                                        'Conservative','Moderately Conservative','Moderate',
                                        'Moderately Aggressive','Aggressive')),
            risk_score              NUMERIC(5,2) CHECK (risk_score BETWEEN 1 AND 100),
            time_horizon_years      INTEGER,
            liquidity_needs         VARCHAR(100),
            investment_objectives   JSONB,
            knowledge_experience    VARCHAR(100),
            suitability_notes       TEXT,
            last_reviewed           TIMESTAMPTZ,
            next_review_due         DATE,
            firm_id                 UUID NOT NULL,
            created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at              TIMESTAMPTZ DEFAULT NOW(),
            created_by              UUID,
            source_system           VARCHAR(100),
            custom_attributes       JSONB
        )
    """)

    # -----------------------------------------------------------------------
    # interaction
    # -----------------------------------------------------------------------
    op.execute("""
        CREATE TABLE IF NOT EXISTS interaction (
            id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            client_id               UUID REFERENCES client(id) ON DELETE CASCADE,
            household_id            UUID REFERENCES household(id) ON DELETE SET NULL,
            external_ids            JSONB,
            interaction_type        VARCHAR(50) NOT NULL CHECK (interaction_type IN (
                                        'Meeting','Call','Email','Video Call','Review Meeting',
                                        'Seminar','Webinar','Other')),
            subject                 VARCHAR(255),
            interaction_datetime    TIMESTAMPTZ NOT NULL,
            duration_minutes        INTEGER,
            participants            UUID[],
            location                VARCHAR(255),
            summary                 TEXT,
            outcome                 TEXT,
            next_steps              TEXT,
            compliance_reviewed     BOOLEAN DEFAULT FALSE,
            recording_url           TEXT,
            firm_id                 UUID NOT NULL,
            created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at              TIMESTAMPTZ DEFAULT NOW(),
            created_by              UUID,
            source_system           VARCHAR(100),
            custom_attributes       JSONB
        )
    """)

    # -----------------------------------------------------------------------
    # document
    # -----------------------------------------------------------------------
    op.execute("""
        CREATE TABLE IF NOT EXISTS document (
            id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            client_id               UUID REFERENCES client(id) ON DELETE CASCADE,
            household_id            UUID REFERENCES household(id) ON DELETE SET NULL,
            financial_account_id    UUID REFERENCES financial_account(id) ON DELETE SET NULL,
            external_ids            JSONB,
            document_type           VARCHAR(100) NOT NULL CHECK (document_type IN (
                                        'Account Statement','Tax Form (1099/1099-R/W-2)',
                                        'KYC/Onboarding Packet','Financial Plan','Will or Trust',
                                        'Contract/Agreement','ID Verification','Beneficiary Form',
                                        'Performance Report','Other')),
            title                   VARCHAR(255) NOT NULL,
            file_storage_path       TEXT NOT NULL,
            file_hash               VARCHAR(128),
            upload_date             TIMESTAMPTZ DEFAULT NOW(),
            effective_date          DATE,
            expiration_date         DATE,
            version                 VARCHAR(50),
            is_signed               BOOLEAN DEFAULT FALSE,
            e_signature_details     JSONB,
            access_log              JSONB,
            firm_id                 UUID NOT NULL,
            created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at              TIMESTAMPTZ DEFAULT NOW(),
            created_by              UUID,
            source_system           VARCHAR(100),
            custom_attributes       JSONB
        )
    """)

    # -----------------------------------------------------------------------
    # life_event
    # -----------------------------------------------------------------------
    op.execute("""
        CREATE TABLE IF NOT EXISTS life_event (
            id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            client_id               UUID REFERENCES client(id) ON DELETE CASCADE,
            household_id            UUID REFERENCES household(id) ON DELETE SET NULL,
            external_ids            JSONB,
            event_type              VARCHAR(50) NOT NULL CHECK (event_type IN (
                                        'Marriage','Divorce','Birth/Adoption','Death','Retirement',
                                        'Job Change','Inheritance/Wealth Event','Health Event',
                                        'Home Purchase/Sale','Education Milestone','Other')),
            event_date              DATE NOT NULL,
            description             TEXT,
            impact_notes            TEXT,
            linked_goal_ids         UUID[],
            linked_document_ids     UUID[],
            firm_id                 UUID NOT NULL,
            created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at              TIMESTAMPTZ DEFAULT NOW(),
            created_by              UUID,
            source_system           VARCHAR(100),
            custom_attributes       JSONB
        )
    """)

    # -----------------------------------------------------------------------
    # ucr_audit_log
    # -----------------------------------------------------------------------
    op.execute("""
        CREATE TABLE IF NOT EXISTS ucr_audit_log (
            id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            table_name  VARCHAR(100) NOT NULL,
            record_id   UUID NOT NULL,
            action      VARCHAR(10) CHECK (action IN ('INSERT','UPDATE','DELETE')),
            changed_by  UUID,
            changed_at  TIMESTAMPTZ DEFAULT NOW(),
            old_values  JSONB,
            new_values  JSONB,
            firm_id     UUID,
            source_ip   INET
        )
    """)

    # -----------------------------------------------------------------------
    # Indexes
    # -----------------------------------------------------------------------
    op.execute("CREATE INDEX IF NOT EXISTS idx_household_firm ON household(firm_id)")
    op.execute("""
        CREATE INDEX IF NOT EXISTS idx_household_name_gin
            ON household USING gin(to_tsvector('english', name))
    """)

    op.execute("CREATE INDEX IF NOT EXISTS idx_client_household ON client(household_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_client_name ON client(last_name, first_name)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_client_firm ON client(firm_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_client_dob ON client(date_of_birth)")

    op.execute("CREATE INDEX IF NOT EXISTS idx_relationship_from ON relationship(from_client_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_relationship_to ON relationship(to_client_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_relationship_household ON relationship(household_id)")

    op.execute("CREATE INDEX IF NOT EXISTS idx_financial_account_household ON financial_account(household_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_financial_account_custodian ON financial_account(custodian_or_institution)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_financial_account_type ON financial_account(account_type)")

    op.execute("CREATE INDEX IF NOT EXISTS idx_fap_account ON financial_account_party(financial_account_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_fap_client ON financial_account_party(client_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_fap_role ON financial_account_party(role)")

    op.execute("CREATE INDEX IF NOT EXISTS idx_position_account ON position(financial_account_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_position_symbol ON position(symbol)")

    op.execute("CREATE INDEX IF NOT EXISTS idx_transaction_account ON transaction(financial_account_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_transaction_date ON transaction(transaction_date DESC)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_transaction_type ON transaction(transaction_type)")

    op.execute("CREATE INDEX IF NOT EXISTS idx_goal_client ON goal(client_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_goal_household ON goal(household_id)")

    op.execute("CREATE INDEX IF NOT EXISTS idx_risk_profile_client ON risk_profile(client_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_risk_profile_date ON risk_profile(assessment_date DESC)")

    op.execute("CREATE INDEX IF NOT EXISTS idx_interaction_client ON interaction(client_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_interaction_date ON interaction(interaction_datetime DESC)")

    op.execute("CREATE INDEX IF NOT EXISTS idx_document_client ON document(client_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_document_type ON document(document_type)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_document_account ON document(financial_account_id)")

    op.execute("CREATE INDEX IF NOT EXISTS idx_life_event_client ON life_event(client_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_life_event_date ON life_event(event_date DESC)")

    op.execute("CREATE INDEX IF NOT EXISTS idx_audit_table_record ON ucr_audit_log(table_name, record_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_audit_changed_at ON ucr_audit_log(changed_at DESC)")

    # -----------------------------------------------------------------------
    # Table comments
    # -----------------------------------------------------------------------
    op.execute("COMMENT ON TABLE household IS 'Top-level grouping for unified client view and AUM rollups.'")
    op.execute("COMMENT ON TABLE client IS 'Individual person record. PII-heavy; encrypt sensitive fields.'")
    op.execute("COMMENT ON TABLE relationship IS 'Family, professional, and legal relationships between clients.'")
    op.execute("COMMENT ON TABLE financial_account IS 'Core financial account object.'")
    op.execute("COMMENT ON TABLE financial_account_party IS 'Ownership roles and relationships to Financial Accounts.'")
    op.execute("COMMENT ON TABLE position IS 'Granular holdings within a Financial Account.'")
    op.execute("COMMENT ON TABLE transaction IS 'Detailed transaction history.'")
    op.execute("COMMENT ON TABLE goal IS 'Client/household financial goals with progress tracking.'")
    op.execute("COMMENT ON TABLE risk_profile IS 'Suitability and risk assessment records.'")
    op.execute("COMMENT ON TABLE interaction IS 'All client touchpoints (meetings, calls, emails).'")
    op.execute("COMMENT ON TABLE document IS 'Secure document vault.'")
    op.execute("COMMENT ON TABLE life_event IS 'Significant life milestones that impact financial planning.'")
    op.execute("COMMENT ON TABLE ucr_audit_log IS 'Central immutable audit trail for all UCR changes.'")


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS ucr_audit_log CASCADE")
    op.execute("DROP TABLE IF EXISTS life_event CASCADE")
    op.execute("DROP TABLE IF EXISTS document CASCADE")
    op.execute("DROP TABLE IF EXISTS interaction CASCADE")
    op.execute("DROP TABLE IF EXISTS risk_profile CASCADE")
    op.execute("DROP TABLE IF EXISTS goal CASCADE")
    op.execute("DROP TABLE IF EXISTS transaction CASCADE")
    op.execute("DROP TABLE IF EXISTS position CASCADE")
    op.execute("DROP TABLE IF EXISTS financial_account_party CASCADE")
    op.execute("DROP TABLE IF EXISTS financial_account CASCADE")
    op.execute("DROP TABLE IF EXISTS relationship CASCADE")
    op.execute("ALTER TABLE IF EXISTS household DROP CONSTRAINT IF EXISTS fk_household_primary_client")
    op.execute("DROP TABLE IF EXISTS client CASCADE")
    op.execute("DROP TABLE IF EXISTS household CASCADE")
