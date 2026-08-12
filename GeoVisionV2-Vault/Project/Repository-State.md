---
type: state
updated: 2026-08-10
canonical: documentation/ROADMAP.md
---

# Repository State

> **Canonical:** `documentation/ROADMAP.md` §1–2 owns the verified assessment and the full
> gap-analysis matrix. This note is the summary Claude needs at a glance.
>
> **Verified 2026-08-10** by full recursive inspection. Re-verify before trusting it — this
> note goes stale the moment code is written.

---

## Headline

**M0 complete — the repository runs. No product features exist.**

Backend starts and serves `/health` and `/docs`; migrations apply; the frontend builds and
reaches the backend; 25 tests pass. Everything above that line is still unbuilt.

| Category | State |
|---|---|
| Backend infrastructure | ✅ IMPLEMENTED |
| Frontend build chain | ✅ IMPLEMENTED |
| Test harness | ✅ IMPLEMENTED (25 tests) |
| Migrations | ✅ IMPLEMENTED (baseline, no tables) |
| Docker | ⚠️ configured, **UNVERIFIED** |
| Every product feature | ❌ NOT YET IMPLEMENTED |
| Version control | ✅ git, remote `github.com/Jan-Raphael/GeoVisionV2` |

---

## Status by area

Labels per [[Status-Vocabulary]]. Verified 2026-08-10 after M0.

| Area | Status | Evidence |
|---|---|---|
| Backend app | **IMPLEMENTED** (infrastructure only) | `config.py`, `session.py`, `main.py`, `exceptions.py`, `router.py`, `models/base.py`. **No entities, no routes beyond `/health`** |
| Database | **PARTIALLY IMPLEMENTED** | Alembic runs; `Base` + naming convention exist. **Zero tables** — entities start at M1 |
| API | **DOCUMENTED ONLY** | `api_router` is empty by design. Endpoints specified in `CLAUDE.md` |
| Frontend | **PARTIALLY IMPLEMENTED** | Builds, lints, type-checks, serves. Only an M0 status shell — no routing, no pages |
| AI | **DOCUMENTED ONLY** | `ai/` empty. Deps declared in `requirements-ai.txt` but **not installed** |
| Testing | **IMPLEMENTED** | 25 tests; in-memory DB fixture, credential-free client |
| Docker | ⚠️ **UNVERIFIED** | Both Dockerfiles exist, compose parses; **never built** — Docker unavailable here |
| Firmware / ESP32 | **NOT YET IMPLEMENTED** | `firmware/` now exists but is empty — see [[Device-Architecture]] |
| Version control | **IMPLEMENTED** | git; 4 commits; remote `github.com/Jan-Raphael/GeoVisionV2` |

---

## What actually exists

```
documentation/  PRODUCT_SPEC · ARCHITECTURE · DECISIONS (44) · ROADMAP · ANNOTATION_SPEC · SETUP
CLAUDE.md       implementation guide          README.md   quick start
GeoVisionV2-Vault/   this vault               LICENSE     MIT — confirm holder

backend/
  app/core/       config.py  exceptions.py           app/db/session.py
  app/models/     base.py (Base + naming convention, NO entities)
  app/api/        router.py (empty by design)        app/main.py
  alembic/        alembic.ini  env.py  versions/0001_baseline.py
  tests/          conftest.py  unit/test_config.py  integration/test_health.py
  requirements.txt  requirements-ai.txt (torch/ultralytics — NOT installed)
  .venv/          (git-ignored)

dashboard/
  package.json  vite.config.ts  tsconfig{,.node}.json  index.html
  tailwind.config.js  postcss.config.js  .eslintrc.cjs
  src/  main.tsx  App.tsx (M0 shell)  config/env.ts  styles/globals.css

Dockerfile.backend  Dockerfile.dashboard  .dockerignore  docker-compose.yml
.env.example  .gitignore  .gitattributes
ai/rubric/  dataset/raw/  models/  outputs/reports/  firmware/   (all empty)
```

---

## Decisions already locked by these files

Not assumptions — actual commitments visible in the configuration:

- **Backend:** FastAPI 0.104, SQLAlchemy 2.0 async, Pydantic v2, Alembic *(requirements.txt)*
- **Database:** PostgreSQL 16 / SQLite via aiosqlite — both drivers declared
- **Auth:** python-jose + passlib/bcrypt
- **Frontend:** React 18, TS 5, Vite 5, Tailwind 3, Router 6, Axios, **Recharts**
- **Timezone:** `Asia/Manila`
- **Stage taxonomy:** Foundation, Structural, Roofing, Finishing *(4 stages)*

Recharts is already chosen — do not re-litigate the charting library.

---

## Defects fixed by M0

All five scaffold defects are resolved. Recorded because they explain several M0 choices:

| | Was | Now |
|---|---|---|
| 1 | Docker referenced two nonexistent Dockerfiles + a missing `./dataset` | Both Dockerfiles written; directories created; compose parses. ⚠️ **still unbuilt** |
| 2 | `package.json` at repo root; no Vite/TS/Tailwind config → could not build | Moved to `dashboard/`; full build chain; type-check, lint, build all pass |
| 3 | No `torch`/`torchvision`/`ultralytics`/`reportlab`/`qrcode`/`email-validator` | Added; AI stack split into `requirements-ai.txt` so the API installs without ~2 GB of torch |
| 4 | Alembic had no `alembic.ini`, no `env.py` | Both written, wired to `Settings`; baseline revision applies |
| 5 | Not a git repository | Initialised; 4 commits; remote configured |

**Found and fixed during M0, not previously recorded:**

- **Relative SQLite paths resolved against the cwd**, so `uvicorn` from `backend/` and
  `alembic` from the root would silently use *different databases*. Now anchored to the repo
  root in `Settings`.
- **`email-validator==2.1.0` is yanked** upstream → moved to 2.2.0.
- **`.gitignore` ignored `lib/` and `dist/` at any depth**, which would have swallowed a future
  `dashboard/src/lib/`. Scoped them.
- **No `.gitattributes`** — CRLF would have broken shell scripts inside Linux containers.
- **`tsconfig.node.json` cannot set both `composite` and `noEmit`** (TS6310).

All five are M0's job to fix. See [[Roadmap]].

---

## Requirements with no design at all

Missing from *every* document, not merely unimplemented:

- **Image serving.** Nothing fetches an image file. The dashboard and the public feed both
  display images; access control for a private project's images is undefined.
- **Password reset.** Register and login are specified; recovery is not.
- **Timezone handling.** Whether `captured_at` is stored timezone-aware is unspecified. A
  device in Asia/Manila and a UTC server will disagree about which *day* an evening capture
  belongs to — which corrupts daily timelines.
- **Pagination strategy.**

---

## Related

[[Current-Context]] · [[Roadmap]] · [[Risks-and-Tech-Debt]] · [[Status-Vocabulary]] ·
[[Development-Log]]
