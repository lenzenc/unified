"""Add password_hash to client and unique index on email_primary

Revision ID: 0004
Revises: 0003
Create Date: 2026-06-26

"""
from typing import Sequence, Union

from alembic import op

revision: str = "0004"
down_revision: Union[str, None] = "0003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add password_hash column (nullable — existing rows have no password)
    op.execute("ALTER TABLE client ADD COLUMN IF NOT EXISTS password_hash VARCHAR(255);")

    # Partial unique index on lower(email_primary) — prevents duplicate emails
    # while allowing multiple NULLs (clients without an email address).
    op.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS uq_client_email
            ON client (lower(email_primary))
            WHERE email_primary IS NOT NULL;
    """)


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS uq_client_email;")
    op.execute("ALTER TABLE client DROP COLUMN IF EXISTS password_hash;")
