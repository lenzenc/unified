import asyncio

from sqlalchemy import text

from app.database import AsyncSessionFactory

TABLES = [
    "ucr_audit_log",
    "life_event",
    "document",
    "interaction",
    "risk_profile",
    "goal",
    "transaction",
    "position",
    "financial_account_party",
    "financial_account",
    "relationship",
    "advisor_assignment",
    "client",
    "household",
    "advisor",
    "practice",
    "firm",
]


async def main() -> None:
    async with AsyncSessionFactory() as session:
        # Only truncate tables that actually exist (safe to run before migrations)
        result = await session.execute(
            text("SELECT tablename FROM pg_tables WHERE schemaname = 'public'")
        )
        existing = {row[0] for row in result.fetchall()}
        to_truncate = [t for t in TABLES if t in existing]

        if not to_truncate:
            print("No tables to clear.")
            return

        table_list = ", ".join(to_truncate)
        await session.execute(text(f"TRUNCATE {table_list} RESTART IDENTITY CASCADE"))
        await session.commit()
    print(f"✓ Cleared {len(to_truncate)} tables: {', '.join(to_truncate)}")


if __name__ == "__main__":
    asyncio.run(main())
