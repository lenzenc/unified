"""Add password_hash to advisor and unique index on email

Revision ID: 0003
Revises: 0002
Create Date: 2026-06-26

"""
from typing import Sequence, Union

from alembic import op

revision: str = "0003"
down_revision: Union[str, None] = "0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add password_hash column (nullable — existing rows have no password)
    op.execute("ALTER TABLE advisor ADD COLUMN IF NOT EXISTS password_hash VARCHAR(255);")

    # Partial unique index on lower(email) — prevents duplicate emails while
    # allowing multiple NULLs (advisors without an email address).
    op.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS uq_advisor_email
            ON advisor (lower(email))
            WHERE email IS NOT NULL;
    """)


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS uq_advisor_email;")
    op.execute("ALTER TABLE advisor DROP COLUMN IF EXISTS password_hash;")
