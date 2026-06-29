"""Add firm, practice, advisor, advisor_assignment; wire firm_id FKs

Revision ID: 0002
Revises: 0001
Create Date: 2026-06-26

"""
from typing import Sequence, Union

from alembic import op

revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # -----------------------------------------------------------------------
    # firm
    # -----------------------------------------------------------------------
    op.execute("""
        CREATE TABLE IF NOT EXISTS firm (
            id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            name            VARCHAR(255) NOT NULL,
            legal_name      VARCHAR(255),
            firm_type       VARCHAR(50) CHECK (firm_type IN (
                                'RIA','Broker-Dealer','Hybrid','Bank',
                                'Insurance','Family Office','Other')),
            crd_number      VARCHAR(50),
            email           VARCHAR(255),
            phone           VARCHAR(50),
            website         VARCHAR(255),
            address         JSONB,
            aum             NUMERIC(19,4),
            status          VARCHAR(20) DEFAULT 'Active'
                                CHECK (status IN ('Active','Inactive','Archived')),
            external_ids    JSONB,
            created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at      TIMESTAMPTZ DEFAULT NOW(),
            custom_attributes JSONB
        )
    """)

    # -----------------------------------------------------------------------
    # practice
    # -----------------------------------------------------------------------
    op.execute("""
        CREATE TABLE IF NOT EXISTS practice (
            id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            firm_id         UUID NOT NULL REFERENCES firm(id) ON DELETE CASCADE,
            name            VARCHAR(255) NOT NULL,
            description     VARCHAR(1000),
            office_location VARCHAR(255),
            email           VARCHAR(255),
            phone           VARCHAR(50),
            status          VARCHAR(20) DEFAULT 'Active'
                                CHECK (status IN ('Active','Inactive','Archived')),
            created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at      TIMESTAMPTZ DEFAULT NOW(),
            custom_attributes JSONB
        )
    """)

    # -----------------------------------------------------------------------
    # advisor
    # -----------------------------------------------------------------------
    op.execute("""
        CREATE TABLE IF NOT EXISTS advisor (
            id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            firm_id         UUID NOT NULL REFERENCES firm(id) ON DELETE CASCADE,
            practice_id     UUID REFERENCES practice(id) ON DELETE SET NULL,
            first_name      VARCHAR(100) NOT NULL,
            last_name       VARCHAR(100) NOT NULL,
            email           VARCHAR(255),
            phone           VARCHAR(50),
            title           VARCHAR(150),
            crd_number      VARCHAR(50),
            specialties     TEXT[],
            bio             TEXT,
            status          VARCHAR(20) DEFAULT 'Active'
                                CHECK (status IN ('Active','Inactive','Archived')),
            created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at      TIMESTAMPTZ DEFAULT NOW(),
            custom_attributes JSONB
        )
    """)

    # -----------------------------------------------------------------------
    # advisor_assignment
    # -----------------------------------------------------------------------
    op.execute("""
        CREATE TABLE IF NOT EXISTS advisor_assignment (
            id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            advisor_id      UUID NOT NULL REFERENCES advisor(id) ON DELETE CASCADE,
            household_id    UUID REFERENCES household(id) ON DELETE CASCADE,
            client_id       UUID REFERENCES client(id) ON DELETE CASCADE,
            role            VARCHAR(50) NOT NULL CHECK (role IN (
                                'Lead Advisor','Co-Advisor','Wealth Manager','Tax Specialist',
                                'Estate Planner','Insurance Specialist','Retirement Specialist',
                                'Associate Advisor','Servicing Advisor','Other')),
            is_primary      BOOLEAN DEFAULT FALSE,
            start_date      DATE,
            end_date        DATE,
            notes           TEXT,
            firm_id         UUID NOT NULL REFERENCES firm(id) ON DELETE CASCADE,
            created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at      TIMESTAMPTZ DEFAULT NOW(),
            custom_attributes JSONB,
            CONSTRAINT chk_assignment_target
                CHECK (household_id IS NOT NULL OR client_id IS NOT NULL)
        )
    """)

    # -----------------------------------------------------------------------
    # Wire firm_id FKs on all existing tables
    # -----------------------------------------------------------------------
    for table in [
        "household", "client", "relationship", "financial_account",
        "financial_account_party", "position", "transaction", "goal",
        "risk_profile", "interaction", "document", "life_event", "ucr_audit_log",
    ]:
        op.execute(f"""
            ALTER TABLE {table}
                ADD CONSTRAINT fk_{table}_firm
                FOREIGN KEY (firm_id) REFERENCES firm(id)
                ON DELETE RESTRICT
                NOT VALID
        """)
    # Validate constraints now (after data is clean from seed)
    for table in [
        "household", "client", "relationship", "financial_account",
        "financial_account_party", "position", "transaction", "goal",
        "risk_profile", "interaction", "document", "life_event", "ucr_audit_log",
    ]:
        op.execute(f"ALTER TABLE {table} VALIDATE CONSTRAINT fk_{table}_firm")

    # -----------------------------------------------------------------------
    # Wire practice_id FKs on tables that carry it
    # -----------------------------------------------------------------------
    for table in ["household", "client", "financial_account"]:
        op.execute(f"""
            ALTER TABLE {table}
                ADD CONSTRAINT fk_{table}_practice
                FOREIGN KEY (practice_id) REFERENCES practice(id)
                ON DELETE SET NULL
                NOT VALID
        """)
    for table in ["household", "client", "financial_account"]:
        op.execute(f"ALTER TABLE {table} VALIDATE CONSTRAINT fk_{table}_practice")

    # -----------------------------------------------------------------------
    # Wire household.primary_advisor_id → advisor(id)
    # -----------------------------------------------------------------------
    op.execute("""
        ALTER TABLE household
            ADD CONSTRAINT fk_household_primary_advisor
            FOREIGN KEY (primary_advisor_id) REFERENCES advisor(id)
            ON DELETE SET NULL
            NOT VALID
    """)
    op.execute("ALTER TABLE household VALIDATE CONSTRAINT fk_household_primary_advisor")

    # -----------------------------------------------------------------------
    # Indexes
    # -----------------------------------------------------------------------
    op.execute("CREATE INDEX IF NOT EXISTS idx_firm_name ON firm(name)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_firm_type ON firm(firm_type)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_practice_firm ON practice(firm_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_practice_name ON practice(name)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_advisor_firm ON advisor(firm_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_advisor_practice ON advisor(practice_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_advisor_name ON advisor(last_name, first_name)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_assignment_advisor ON advisor_assignment(advisor_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_assignment_household ON advisor_assignment(household_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_assignment_client ON advisor_assignment(client_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_assignment_role ON advisor_assignment(role)")

    # -----------------------------------------------------------------------
    # Table comments
    # -----------------------------------------------------------------------
    op.execute("COMMENT ON TABLE firm IS 'Registered advisory firm. Top of the org hierarchy.'")
    op.execute("COMMENT ON TABLE practice IS 'Named team or office within a firm.'")
    op.execute("COMMENT ON TABLE advisor IS 'Individual advisor or specialist registered with a firm.'")
    op.execute("COMMENT ON TABLE advisor_assignment IS 'Many-to-many: advisors assigned to households/clients with a role.'")


def downgrade() -> None:
    # Drop advisory tables (CASCADE removes the FK constraints added to existing tables)
    op.execute("DROP TABLE IF EXISTS advisor_assignment CASCADE")
    op.execute("DROP TABLE IF EXISTS advisor CASCADE")
    op.execute("DROP TABLE IF EXISTS practice CASCADE")
    op.execute("DROP TABLE IF EXISTS firm CASCADE")
