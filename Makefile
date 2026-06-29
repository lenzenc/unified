.PHONY: migrate run seed reset ui-install ui-dev ui-build ui-lint

# ── API (FastAPI) ─────────────────────────────────────────────────────────────
migrate:
	uv run alembic upgrade head

run:
	uv run uvicorn app.main:app --reload

seed:
	uv run python -m scripts.seed

reset:
	uv run python -m scripts.reset

# ── UI (Next.js) ──────────────────────────────────────────────────────────────
ui-install:
	cd ui && pnpm install

ui-dev:
	cd ui && pnpm dev

ui-build:
	cd ui && pnpm build

ui-lint:
	cd ui && pnpm lint
