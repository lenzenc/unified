# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# ── First-time setup ─────────────────────────────────────────────────────────
cp .env.example .env

# ── Database (Docker Compose runs Postgres only) ─────────────────────────────
docker compose up -d                   # start Postgres on localhost:5432
docker compose down                    # stop it (data persists in the named volume)

# ── App (runs locally) ───────────────────────────────────────────────────────
make migrate   # run migrations (alembic upgrade head)
make run       # start API (hot reload via uvicorn)
make seed      # populate firm + advisors + 5 seed families
make reset     # truncate all tables (safe before re-migrating or re-seeding)

# ── Full dev reset cycle ──────────────────────────────────────────────────────
make reset && make migrate && make seed

# ── Alembic ─────────────────────────────────────────────────────────────────
uv run alembic revision --autogenerate -m "description"   # generate new migration
uv run alembic downgrade -1                                # roll back one revision

# ── Dependencies ────────────────────────────────────────────────────────────
uv add <package>          # add runtime dependency
uv add --dev <package>    # add dev-only dependency
uv remove <package>       # remove dependency
```

There are no tests in this project yet. Interactive API exploration is done via `http://localhost:8000/docs` (Swagger UI).

## Architecture

### Stack
- **FastAPI** — ASGI web framework, all routes under `/api/v1`
- **SQLModel** — ORM (SQLAlchemy 2.0 + Pydantic); models in `app/models/`
- **asyncpg** — async Postgres driver; all I/O is async
- **Alembic** — schema migrations; `alembic/versions/0001_initial.py` contains the hand-written initial migration (preserves CHECK constraints, GIN/partial indexes, DDL comments)
- **pydantic-settings** — `.env`-driven config via `app/config.py`

### Directory layout
```
app/
  main.py        — FastAPI app factory + router registration + /health
  config.py      — Settings (reads .env), get_settings() singleton
  database.py    — async engine, AsyncSessionFactory, get_session() dependency
  models/        — SQLModel table=True models + Create/Update/Read schemas (co-located)
    enums.py     — all str Enums for CHECK-constrained fields
  crud/
    base.py      — generic CRUDBase[Model, Create, Update] (list/get/create/update/delete)
    <entity>.py  — one-liner instances of CRUDBase per entity
  routers/       — one APIRouter per entity; 5 CRUD endpoints + nested reads
  common/
    pagination.py   — PaginationParams dependency, PaginatedResponse[T] generic
    exceptions.py   — IntegrityError → 409 handler
alembic/
  env.py          — async-aware Alembic env (reads settings.database_url)
  versions/       — migration files
scripts/
  seed.py         — async script; inserts 5 realistic retirement-planning families
```

### Advisory org hierarchy (migration 0002)
`firm` → `practice` (firm_id FK) → `advisor` (firm_id + practice_id FKs) → `advisor_assignment` (advisor + household/client FK, role, is_primary). All existing UCR tables have `firm_id` wired as a real FK to `firm(id)` as of 0002.

**Upgrade an existing populated DB:** `make reset && make migrate && make seed` (seed creates the firm before households that FK to it).

### The 16 entities
`firm`, `practice`, `advisor`, `advisor_assignment` — then the 12 UCR tables:
`household` → `client` (circular FK via `use_alter=True`) → `relationship`, `financial_account` → `financial_account_party`, `position` → `transaction`, `goal`, `risk_profile`, `interaction`, `document`, `life_event`, `ucr_audit_log` (audit only, no CRUD endpoints).

### Key patterns
- **Schemas**: each model file exports `XxxCreate`, `XxxUpdate` (all optional, PATCH semantics), `XxxRead`.
- **CRUD**: `CRUDBase.list()` accepts a `filters` dict; `None` values are skipped. All mutations use `session.flush()` + `session.refresh()` so the session lifecycle is managed by `get_session()`.
- **Circular FK** (`household.primary_client_id → client.id` while `client.household_id → household.id`): handled with `use_alter=True` in the SQLModel column definition; the migration adds the FK via `ALTER TABLE` after both tables exist.
- **JSONB columns**: typed as `Optional[Any]` with `sa_column=Column(JSONB)`.
- **ARRAY columns**: `sa_column=Column(ARRAY(Text()))` or `ARRAY(UUID(as_uuid=True))`.

### Critical: enum fields must use explicit `sa_column`
Every enum-typed field on a `table=True` model **must** use `sa_column=Column(String(N))`. Without it, SQLModel infers a native PostgreSQL ENUM type that doesn't exist in the DB schema (columns are plain VARCHAR with CHECK constraints), causing `UndefinedObjectError` at runtime:
```python
# CORRECT
status: Optional[RecordStatus] = Field(
    default=RecordStatus.active,
    sa_column=Column(String(20), server_default=RecordStatus.active.value),
)

# WRONG — SQLModel will try to create a native PG enum type
status: Optional[RecordStatus] = Field(default=RecordStatus.active, max_length=20)
```

### Migrations
All migrations are hand-written raw SQL via `op.execute()` (not autogenerated) to preserve CHECK constraints, GIN/partial indexes, and DDL comments. When adding new FK constraints to populated tables, use `NOT VALID` then `VALIDATE CONSTRAINT` in two steps. Migration downgrade for the advisory domain (`0002`) uses `DROP TABLE … CASCADE` which also removes FK constraints added to existing tables.

### Seed families (scripts/seed.py)
Five households used for development:
1. **Andersons** — pre-retirement couple (58/56), joint brokerage + 401ks + IRAs, moderate risk, job-change life event
2. **Garcias** — recently retired (66/64), drawing RMDs, conservative, legacy goal
3. **Thompson** — single late-career professional (52), aggressively saving for early retirement at 60
4. **Nguyens** — young dual-income family (38/36), retirement + two education goals
5. **Wilson** — widowed (70), estate planning focus, inherited IRA

All families share `FIRM_ID = 00000000-0000-0000-0000-000000000001`. The seed is idempotent (skips if data exists for that firm). Fixed UUID constants for the seeded firm, practices, and all 5 advisors live at the top of `scripts/seed.py`.

### Other top-level directories
- `ucr_unified_client_record_ddl.sql` — original reference DDL the schema was derived from

## Design System — Meridian Advisor Console

The UI is named **Meridian Advisor Console**. Design assets live in `design/`.

### Files
- `design/tokens.css` — **single source of truth** for all design values as CSS custom properties. Import once at the app entry point so `var()` references resolve.
- `design/tailwind.config.js` — Tailwind v3 config; every custom value maps to a `var(--…)` from `tokens.css`. Content glob: `./src/**/*.{js,jsx,ts,tsx,html}`.
- `design/references/` — drop screenshot files here to reference them during Claude design sessions (currently empty; will be populated with designed page screenshots).

### Palette & tone
Three-layer palette: **primitive → semantic → component**.

| Layer | Purpose |
|---|---|
| `--amber-*` | Brand / accent (amber-600 = primary action, amber-400 = focus ring) |
| `--navy-*` | Sidebar / dark chrome (navy-800→900 gradient) |
| `--slate-*` | Neutral surfaces, borders, ink |

Always use **semantic tokens** in components, not primitives:
- Surfaces: `--color-bg`, `--color-surface`, `--color-surface-subtle`, `--color-surface-inset`
- Borders: `--color-border` (hairline), `--color-border-field` (inputs), `--color-border-strong` (hover)
- Text: `--text-primary` (slate-950), `--text-secondary` (slate-600), `--text-tertiary`, `--text-muted`
- Accent: `--accent` (amber-600), `--accent-hover` (amber-700), `--accent-soft` (amber-100)

### Status badges
Each `RecordStatus` value has a dedicated surface + text + dot token:

| Status | Surface | Text | Dot |
|---|---|---|---|
| Active | `--status-active-surface` (green tint) | `--status-active-text` (emerald-700) | `--status-active-dot` |
| Inactive | `--status-inactive-surface` (slate-100) | `--status-inactive-text` (slate-500) | `--status-inactive-dot` |
| Archived | `--status-archived-surface` (orange tint) | `--status-archived-text` (orange-700) | `--status-archived-dot` |

In Tailwind: `bg-status-active text-status-active-text` etc.

### Specialty chips (advisor specialties)
Each `AdvisorSpecialty` enum value has a color pair:

| Specialty | Surface token | Text token |
|---|---|---|
| Wealth Management | `--spec-wealth-surface` (indigo tint) | `--spec-wealth-text` |
| Tax Planning | `--spec-tax-surface` (purple tint) | `--spec-tax-text` |
| Estate Planning | `--spec-estate-surface` (green tint) | `--spec-estate-text` |
| Insurance Planning | `--spec-insurance-surface` (rose tint) | `--spec-insurance-text` |
| Retirement Planning | `--spec-retirement-surface` (amber tint) | `--spec-retirement-text` |

In Tailwind: `bg-spec-wealth text-spec-wealth-text` etc.

### Typography
System font stack (`-apple-system`, SF Pro, `system-ui`). Denser scale than Tailwind defaults — body is `--text-base` = 13.5 px. Custom weights include `book` (550) and `heavy` (680). Use `--tracking-wide` + uppercase for eyebrow/label text.

### Layout constants
| Token | Value | Use |
|---|---|---|
| `--sidebar-width` | 248px | Left nav |
| `--content-max` | 1180px | Main content cap |
| `--slideover-width` | 520px | Slide-over panels |
| `--panel-width` | 480px | Detail side panels |

Sidebar uses a navy-800→900 gradient (`bg-sidebar` in Tailwind). Active nav items use `--sidebar-active-bg` (amber at 12% opacity) with a `--sidebar-active-bar` (amber-400) left border.

### Using reference screenshots
When a user drops a screenshot into `design/references/`, read it with the `Read` tool (it supports images) and use it as the visual spec for code generation. Always match the token names and Tailwind class patterns above rather than hardcoding hex values.

## Database Schema Domains

**Advisory Org (new in migration 0002)**
- `firm` — registered RIA/BD/hybrid; top of the org hierarchy; all UCR tables FK to it
- `practice` — named team or office within a firm (e.g. Wealth Management, Advanced Planning)
- `advisor` — individual advisor/specialist; belongs to a firm and optionally a practice; `specialties TEXT[]`
- `advisor_assignment` — junction: advisor ↔ household/client with `role` (Lead, Tax, Estate, etc.) and `is_primary`

**Core Identity & Household**
- `household` — AUM rollup anchor; all entities are firm-scoped via `firm_id`
- `client` — PII-heavy person record; `ssn_tax_id` must be stored encrypted
- `relationship` — family, professional, legal relationships

**Financial Accounts & Holdings**
- `financial_account` — all types (brokerage, retirement, banking, insurance); `managed_flag` distinguishes AUM vs held-away
- `financial_account_party` — ownership roles and percentages (junction)
- `position` — lot-level holdings
- `transaction` — full history for reconciliation and tax reporting

**Planning, Goals & Risk**
- `goal` — financial goals with progress tracking
- `risk_profile` — suitability assessments

**Interactions, Documents & Life Events**
- `interaction` — CRM touchpoints
- `document` — secure vault with versioning and e-signature support
- `life_event` — milestones that trigger planning reviews

**Audit**
- `ucr_audit_log` — immutable change trail; populated via triggers or application layer
