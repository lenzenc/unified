from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import FastAPI

from app.common.exceptions import register_exception_handlers
from app.config import get_settings
from app.database import engine
from app.routers import (
    auth,
    client_auth,
    advisor_assignments,
    advisors,
    clients,
    documents,
    financial_account_parties,
    financial_accounts,
    firms,
    goals,
    households,
    interactions,
    life_events,
    positions,
    practices,
    relationships,
    risk_profiles,
    transactions,
)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    yield
    await engine.dispose()


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        description="Unified Client Record API for wealth management platforms.",
        version="0.1.0",
        lifespan=lifespan,
    )

    register_exception_handlers(app)

    prefix = settings.api_v1_prefix
    app.include_router(auth.router, prefix=prefix)
    app.include_router(client_auth.router, prefix=prefix)
    app.include_router(firms.router, prefix=prefix)
    app.include_router(practices.router, prefix=prefix)
    app.include_router(advisors.router, prefix=prefix)
    app.include_router(advisor_assignments.router, prefix=prefix)
    app.include_router(households.router, prefix=prefix)
    app.include_router(clients.router, prefix=prefix)
    app.include_router(relationships.router, prefix=prefix)
    app.include_router(financial_accounts.router, prefix=prefix)
    app.include_router(financial_account_parties.router, prefix=prefix)
    app.include_router(positions.router, prefix=prefix)
    app.include_router(transactions.router, prefix=prefix)
    app.include_router(goals.router, prefix=prefix)
    app.include_router(risk_profiles.router, prefix=prefix)
    app.include_router(interactions.router, prefix=prefix)
    app.include_router(documents.router, prefix=prefix)
    app.include_router(life_events.router, prefix=prefix)

    @app.get("/health", tags=["Health"])
    async def health() -> dict:
        return {"status": "ok"}

    return app


app = create_app()
