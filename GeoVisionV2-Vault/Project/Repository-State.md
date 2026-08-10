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

**The repository contains no source code.**

A recursive search for `*.py`, `*.ts`, `*.tsx`, `*.js`, `*.jsx`, `*.sql`, `*.ino`, `*.css`,
`*.html` returns **zero results**. All **28** code directories exist and are empty.

| Category | Count |
|---|---|
| Documentation (root + `documentation/`) | 8 |
| Configuration | 5 |
| **Source code** | **0** |
| Empty directories | 28 |
| Vault notes | 21 |

---

## Status by area

Nothing qualifies as IMPLEMENTED or PARTIALLY IMPLEMENTED. Labels per [[Status-Vocabulary]].

| Area | Status | Evidence |
|---|---|---|
| Backend app | **SCAFFOLDED** | `backend/app/{api,core,db,models,repositories,schemas,services}/` all empty; no `main.py` |
| Database | **DOCUMENTED ONLY** | No models, no migrations |
| API | **DOCUMENTED ONLY** | Endpoints specified in `CLAUDE.md`; no route file exists |
| Frontend | **SCAFFOLDED** | `dashboard/src/**` empty; no build config — **cannot build** |
| AI | **DOCUMENTED ONLY** | `ai/{inference,training,utils}/` empty; **no AI dependencies declared** |
| Testing | **SCAFFOLDED** | `backend/tests/{unit,integration}/` empty; pytest declared, no `conftest.py` |
| Docker | **BROKEN** | References Dockerfiles that do not exist |
| Firmware / ESP32 | **NOT YET IMPLEMENTED** | No directory at all — see [[Device-Architecture]] |
| Version control | **ABSENT** | Not a git repository, despite a populated `.gitignore` |

---

## What actually exists

```
CLAUDE.md                        implementation guide
README.md                        quick start (commands do not work yet)
PROJECT_SCAFFOLD.md              original scaffold rationale — superseded by ROADMAP.md
documentation/PRODUCT_SPEC.md    canonical product behaviour
documentation/ARCHITECTURE.md    canonical technical design
documentation/DECISIONS.md       canonical decision log — 36 entries
documentation/ROADMAP.md         canonical state + gap analysis + milestones
GeoVisionV2-Vault/               this vault

.env.example                     all env vars incl. stage weights, status thresholds
.gitignore                       populated, but no git repo exists
package.json                     frontend deps — WRONG LOCATION (see below)
docker-compose.yml               3 services — BROKEN (see below)
backend/requirements.txt         backend deps — AI STACK MISSING (see below)
```

---

## Decisions already locked by these files

Not assumptions — actual commitments visible in the configuration:

- **Backend:** FastAPI 0.104, SQLAlchemy 2.0 async, Pydantic v2, Alembic *(requirements.txt)*
- **Database:** PostgreSQL 16 / SQLite via aiosqlite — both drivers declared
- **Auth:** python-jose + passlib/bcrypt
- **Frontend:** React 18, TS 5, Vite 5, Tailwind 3, Router 6, Axios, **Recharts**
- **Timezone:** `Asia/Manila`
- **Stage taxonomy:** Foundation, Framing, Roofing, Finishing *(4 stages)*

Recharts is already chosen — do not re-litigate the charting library.

---

## Known defects in what exists

Full detail in `documentation/ROADMAP.md` §2 and [[Risks-and-Tech-Debt]]. Five things fail on
first use:

1. **Docker cannot start** — `docker-compose.yml` builds `Dockerfile.backend` and
   `Dockerfile.dashboard`; neither exists. It also mounts a nonexistent `./dataset`.
2. **Frontend cannot build** — `package.json` is at the repo root but both `README.md` and
   `CLAUDE.md` say `cd dashboard`. No `vite.config.ts`, `tsconfig.json`, or `index.html`.
3. **AI stack has no dependencies** — no `torch`, `torchvision`, or `ultralytics`. Also
   missing `reportlab`, `qrcode`, `email-validator`.
4. **Alembic cannot run** — `alembic/versions/` exists with no `alembic.ini` and no `env.py`.
5. **No version control** — the highest-risk item, given hardware work and model retraining
   are coming.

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
