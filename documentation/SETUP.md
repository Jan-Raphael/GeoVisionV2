# GeoVision V2 — Setup

Local development, Docker, and deployment.

> **Every command in §1 and §2 was executed and confirmed working on
> 2026-08-10** (Windows, Python 3.11.6, Node 22.21.0). Sections marked
> ⚠️ **UNVERIFIED** could not be run in that environment — see §5.

---

## 1. Local development

### Prerequisites
Python 3.11+ · Node 18+ · Git. No database server needed — dev uses SQLite.

### 1.1 Clone and configure

```bash
git clone https://github.com/Jan-Raphael/GeoVisionV2.git
cd GeoVisionV2
cp .env.example .env
```

The defaults work as-is for local development.

### 1.2 Backend

**Run these from `backend/`, not the repository root.** The virtualenv lives in
`backend/.venv`.

```powershell
# Windows PowerShell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1      # the leading .\ is REQUIRED in PowerShell
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

```bash
# macOS / Linux / Git Bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Git Bash on Windows: source .venv/Scripts/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

> **PowerShell gotchas.** Without the leading `.\`, PowerShell treats `.venv\...` as a module
> name and fails with *"The module '.venv' could not be loaded"*. If activation is blocked by
> execution policy, use `.\.venv\Scripts\activate.bat`, or run
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once.
>
> Activation is optional — `.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload`
> works without it.

- API → http://localhost:8000
- Health → http://localhost:8000/health
- Interactive docs → http://localhost:8000/docs

The AI stack is **not** installed by `requirements.txt`. Torch is ~2 GB and the
system runs fully with inference disabled, so it is optional until M4:

```bash
pip install -r requirements-ai.txt
```

### 1.3 Frontend

In a second terminal. **Run from `dashboard/`** — `package.json` lives there, not at the
repository root, so `npm` from the root fails with `ENOENT ... package.json`.

```bash
cd dashboard
npm install
npm run dev
```

→ http://localhost:5173

The page shows backend connection status. "Connected" means both halves are
talking; "Not reachable" means the backend is not running.

### 1.4 Checks

```bash
# Backend
cd backend && pytest                 # 25 tests

# Frontend
cd dashboard
npm run type-check
npm run lint
npm run build
```

---

## 2. Where things live

| Path | Contents |
|---|---|
| `backend/app/` | FastAPI application |
| `backend/alembic/` | Migrations |
| `backend/tests/` | `unit/` and `integration/` |
| `dashboard/src/` | React frontend |
| `ai/` | Inference, training, rubric |
| `firmware/` | ESP32 device code *(empty until M5)* |
| `dataset/` | Images and annotations *(git-ignored)* |
| `models/` | Checkpoints *(git-ignored)* |
| `outputs/reports/` | Generated reports *(git-ignored)* |
| `documentation/` | Canonical specs |
| `GeoVisionV2-Vault/` | Obsidian knowledge vault |

The dev database is written to **`geovision_dev.db` at the repository root**,
regardless of which directory you run from — the relative SQLite path in `.env`
is anchored to the repo root so `uvicorn` and `alembic` cannot disagree.

---

## 3. Migrations

```bash
cd backend
alembic upgrade head                              # apply
alembic revision --autogenerate -m "add users"    # create
alembic downgrade -1                              # roll back one
alembic current                                   # show revision
```

The URL comes from `Settings`, not `alembic.ini` — one source of truth. On
SQLite, batch mode is enabled automatically because SQLite cannot `ALTER` most
things in place.

---

## 4. Docker ⚠️ UNVERIFIED

The compose file and both Dockerfiles exist and parse correctly, but **could
not be built or run** — Docker was unavailable in the environment where M0 was
completed. Treat this section as untested.

```bash
cp .env.example .env
docker compose up --build
```

- Backend → http://localhost:8000
- Frontend → http://localhost:5173
- PostgreSQL → localhost:5432

The backend container overrides `DATABASE_URL` to point at the `db` service.
The AI stack is not installed in the image; add `requirements-ai.txt` to
`Dockerfile.backend` when M4 lands.

---

## 5. Verification status

| Step | Status |
|---|---|
| `pip install -r requirements.txt` | ✅ verified |
| `alembic upgrade head` | ✅ verified |
| `uvicorn app.main:app` → `/health`, `/docs`, `/openapi.json` | ✅ verified (200) |
| CORS from `http://localhost:5173` | ✅ verified |
| `pytest` | ✅ verified (25 passed) |
| `npm install` | ✅ verified |
| `npm run type-check` / `lint` / `build` | ✅ verified (exit 0) |
| Vite dev server serves app, `@/` alias resolves | ✅ verified |
| `docker compose up --build` | ⚠️ **UNVERIFIED** — Docker unavailable |

---

## 6. Deployment

⚠️ **The deployment target is undecided (D-E5).** This matters beyond hosting:
an ESP32 on a construction site needs a **publicly reachable** `wss://`
endpoint, and `localhost` will not do. See `documentation/DECISIONS.md`.

Outline, pending that decision:

1. Set `DATABASE_URL` to production PostgreSQL
2. Set `BACKEND_SECRET_KEY` to a real secret — **32+ characters**; startup
   refuses to run in production with a placeholder or a short key
3. Set `BACKEND_CORS_ORIGINS` to the production domain
4. Set `ENVIRONMENT=production` — this turns config warnings into hard failures
5. `alembic upgrade head`
6. `uvicorn app.main:app --workers 4`
7. `cd dashboard && npm run build`, serve `dist/`

---

## 7. Troubleshooting

**`The module '.venv' could not be loaded`** (PowerShell) — two possible causes. You are in
the repository root instead of `backend/`, or you omitted the leading `.\`. Both are required:
`cd backend` then `.\.venv\Scripts\Activate.ps1`.

**`ENOENT: no such file or directory, open '...\package.json'`** — you are running `npm` from
the repository root. `package.json` lives in `dashboard/`.

**`ModuleNotFoundError: No module named 'app'`** — run backend commands from
`backend/`, with the virtualenv active.

**Frontend cannot reach the backend** — check the backend is running, and that
`VITE_API_BASE_URL` in `.env` matches its address. CORS origins must include
the frontend URL exactly.

**`npm run lint` fails to parse `.ts`** — reinstall; `@typescript-eslint/*` is
required and was missing before M0.

**Alembic "Target database is not up to date"** — run `alembic upgrade head`.

**Database seems empty after migrating** — confirm you are looking at
`geovision_dev.db` at the repo root, not a stray copy in `backend/`.
