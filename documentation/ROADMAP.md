# GeoVision V2 — Current State, Gap Analysis, and Roadmap

Living status document. Updated as milestones complete.
See [ARCHITECTURE.md](ARCHITECTURE.md) for the technical design and
[DECISIONS.md](DECISIONS.md) for unresolved questions.

**Assessment date:** 2026-08-10 · **Method:** full recursive inspection of every file

---

## 1. Current Repository State

### 1.1 The headline

**The repository contains 9 files. None of them are source code.**

A recursive search for `*.py`, `*.ts`, `*.tsx`, `*.js`, `*.jsx`, `*.sql`, `*.ino`, `*.css`,
and `*.html` returns **zero results**. All 28 code directories exist and are empty.

| Category | Count | Files |
|---|---|---|
| Documentation | 5 | `README.md`, `CLAUDE.md`, `PROJECT_SCAFFOLD.md`, `documentation/PRODUCT_SPEC.md`, and the new analysis docs |
| Configuration | 4 | `.env.example`, `.gitignore`, `package.json`, `docker-compose.yml`, `backend/requirements.txt` |
| **Source code** | **0** | — |
| Empty directories | 28 | all of `ai/`, `backend/app/`, `dashboard/src/`, `backend/tests/` |

This is a **design-only scaffold**, exactly as `PROJECT_SCAFFOLD.md` states
("No code yet — scaffold is design-only"). That statement is accurate and remains so.

### 1.2 Status by area

Nothing can be classified as IMPLEMENTED or PARTIALLY IMPLEMENTED, because no code exists.

| Area | Status | Evidence |
|---|---|---|
| Backend application | **SCAFFOLDED** (dirs only) | `backend/app/{api,core,db,models,repositories,schemas,services}/` all empty; no `main.py` |
| Database | **DOCUMENTED ONLY** | No models, no migrations. `backend/alembic/versions/` empty, **no `alembic.ini`, no `env.py`** — Alembic cannot run |
| API | **DOCUMENTED ONLY** | Endpoints specified in CLAUDE.md; no route file exists |
| Frontend | **SCAFFOLDED** (dirs only) | `dashboard/src/**` all empty. No `vite.config.ts`, `tsconfig.json`, `index.html`, or Tailwind config — **the frontend cannot build** |
| AI | **DOCUMENTED ONLY** | `ai/{inference,training,utils}/` empty. **No AI dependencies declared at all** (see 2.3) |
| Testing | **SCAFFOLDED** (dirs only) | `backend/tests/{unit,integration}/` empty. `pytest` + `pytest-asyncio` + `httpx` are declared; no `conftest.py`, no `pytest.ini` |
| Docker | **BROKEN** | `docker-compose.yml` references Dockerfiles that do not exist (see 2.1) |
| Firmware / ESP32 | **NOT PLANNED** | No directory, no code, no home in the repository |
| Version control | **ABSENT** | Not a git repository, despite a populated `.gitignore` |

### 1.3 Architecture decisions already made

These are genuine, pre-existing commitments visible in the configuration files — not
assumptions:

- **Backend:** FastAPI 0.104 + SQLAlchemy 2.0 async + Pydantic v2 + Alembic *(requirements.txt)*
- **Database:** PostgreSQL 16 in production, SQLite via `aiosqlite` in dev *(both drivers declared)*
- **Auth:** JWT via `python-jose`, bcrypt via `passlib` *(requirements.txt)*
- **Frontend:** React 18 + TypeScript 5 + Vite 5 + Tailwind 3 + React Router 6 + Axios + Recharts *(package.json)*
- **Charting:** Recharts — already chosen, do not re-litigate
- **Timezone:** `Asia/Manila` *(.env.example)*
- **Stage taxonomy:** Foundation, Structural, Roofing, Finishing *(.env.example, 4 stages)*

### 1.4 Provenance warning

`documentation/PRODUCT_SPEC.md` and the current `CLAUDE.md` were **written in the immediately
preceding session** by transcribing your requirements brief. They are not independently
validated artefacts, and they have never been checked against an implementation.

Within them, your stated requirements and design proposals made on your behalf are
interleaved. Specifically, **these were proposed, not requested by you**: the
confidence-scaled progress formula, the monotonic clamp, the status precedence order, the
offline-vs-inactive distinction, camera weighting, and the `ws_public` channel. Each is now
tracked in [DECISIONS.md](DECISIONS.md) so it can be ratified or rejected on its merits.

This matters for the thesis: you should be able to say which design choices are yours.

---

## 2. Contradictions Found

Concrete defects in the existing configuration. All would fail on first use.

### 2.1 Docker is non-functional
`docker-compose.yml` builds `Dockerfile.backend` and `Dockerfile.dashboard`. **Neither
exists.** It also mounts `./dataset`, which does not exist. `docker-compose up` — the command
README gives — fails immediately. It additionally passes no `SECRET_KEY` to the backend and
declares no `env_file`, so container config will drift from `.env.example`.

### 2.2 Frontend location contradicts the documented workflow
`package.json` is at the **repository root**, but README and CLAUDE.md both instruct
`cd dashboard && npm install && npm run dev`. There is no `dashboard/package.json`. One of
the two must move. Also missing: `vite.config.ts`, `tsconfig.json`, `index.html`,
`tailwind.config.js`, `postcss.config.js` — without them Vite, TypeScript, and Tailwind
cannot build. `@typescript-eslint/*` is absent, so the `lint` script cannot parse `.ts`/`.tsx`.

### 2.3 The AI stack has no dependencies
`backend/requirements.txt` declares **no `torch`, no `torchvision`, no `ultralytics`** —
nothing that could run a ResNet18 or a YOLO model. The AI pipeline is the project's central
contribution and currently has zero declared dependencies. Also missing: `reportlab` (PDF
reports), `qrcode` (device pairing), and `email-validator` (required by Pydantic `EmailStr`,
and registration takes an email).

### 2.4 Alembic cannot run
`backend/alembic/versions/` exists, but there is no `alembic.ini` and no `alembic/env.py`.
`alembic upgrade head` — step 3 of the README deployment instructions — cannot work.

### 2.5 Broken documentation links
README links to `documentation/SETUP.md` and `documentation/API.md`; neither exists. README
also references a `LICENSE` file that does not exist.

### 2.6 Paths referenced but absent
`.env.example` points `RESNET18_WEIGHTS_PATH=models/resnet18/best.pt`; `models/` does not
exist. `.gitignore` has keep-file negations for `dataset/raw/`, `outputs/reports/`, and
`models/` — none of those directories exist. `.gitignore` also ignores `lib/` at any depth,
which would silently swallow a future `dashboard/src/lib/`.

### 2.7 Not under version control
No git repository. For a thesis project with a hardware component and a model that will be
retrained, this is the highest-risk item on this page — there is currently no way to recover
from a mistake.

### 2.8 Requirements with no design at all
Found missing from every document, not merely unimplemented:

- **Image serving.** No endpoint fetches an image file. The dashboard and the public feed
  both display images; nothing serves them, and access control for a private project's
  images is undefined.
- **Password reset.** Registration and login are specified; account recovery is not.
- **Timezone handling.** `TIMEZONE` and `REPORT_TIMEZONE` are configured, but whether
  `captured_at` is stored timezone-aware is unspecified. A device in Asia/Manila and a
  server in UTC will disagree about which day a photo belongs to, which corrupts daily
  timelines.
- **Pagination.** History and feed endpoints imply it; no strategy is defined.

---

## 3. Gap Analysis

Priority: **P0** blocks everything · **P1** core thesis value · **P2** required for
completeness · **P3** enhancement.

### 3.1 Foundation

| Requirement | Current State | Existing Implementation | Missing Work | Priority | Dependencies |
|---|---|---|---|---|---|
| Version control | NOT PLANNED | `.gitignore` only | `git init`, initial commit | **P0** | none |
| Runnable backend | SCAFFOLDED | deps declared | `main.py`, Settings, lifespan, health endpoint | **P0** | none |
| DB session + migrations | DOCUMENTED | deps declared | engine, session factory, `alembic.ini`, `env.py` | **P0** | Settings |
| Runnable frontend | SCAFFOLDED | `package.json` (wrong location) | relocate, Vite/TS/Tailwind configs, `index.html`, entry point | **P0** | 2.2 resolved |
| Docker | BROKEN | compose file | two Dockerfiles, `env_file`, `dataset/` | P2 | backend + frontend run |
| Test harness | SCAFFOLDED | pytest declared | `conftest.py`, fixtures, test DB | **P0** | DB session |

### 3.2 Identity and access

| Requirement | Current State | Existing Implementation | Missing Work | Priority | Dependencies |
|---|---|---|---|---|---|
| Registration (username, email, role, password) | DOCUMENTED | none | User model, hashing, endpoint | **P0** | DB |
| Login / JWT | DOCUMENTED | jose+passlib declared | auth service, dependency | **P0** | User |
| Account role | DOCUMENTED | none | enum, field | **P0** | User · **D-A1** |
| Company (optional) | DOCUMENTED | none | field | P2 | User |
| Profile public/private | DOCUMENTED | none | field, visibility check | P1 | User · **D-A5** |
| Project roles / membership | DOCUMENTED | none | `ProjectMember`, permission matrix | **P0** | User, Project · **D-A2** |
| Password reset | **NOT PLANNED** | none | full design + implementation | P2 | email transport |

### 3.3 Projects

| Requirement | Current State | Existing Implementation | Missing Work | Priority | Dependencies |
|---|---|---|---|---|---|
| Create project | DOCUMENTED | none | model, schema, endpoint | **P0** | User |
| Project code (`NG_00`) | DOCUMENTED | pattern in `.env` | validation, uniqueness, immutability | **P0** | Project |
| Location + GPS | DOCUMENTED | tile provider in `.env` | fields, map picker, map library | P1 | Project |
| Deadline | DOCUMENTED | none | field, delay calculation | P1 | Project |
| Worker count | DOCUMENTED | none | nullable field | P2 | Project |
| Visibility public/private | DOCUMENTED | none | field, repository filtering | **P0** | Project |
| Status lifecycle | DOCUMENTED | thresholds in `.env` | status service (computed) | P1 | Devices, Predictions |
| Deletion / archive | **NOT PLANNED** | none | decide, then implement | P1 | **D-A7** |

### 3.4 Images

| Requirement | Current State | Existing Implementation | Missing Work | Priority | Dependencies |
|---|---|---|---|---|---|
| Manual upload | DOCUMENTED | pillow, multipart declared | storage service, endpoint | **P0** | Project |
| Filename convention | DOCUMENTED | none | parser (right-split), validator | P1 | Project code |
| GPS + timestamp metadata | DOCUMENTED | none | fields, validation | P1 | Image · **D-D3/D4** |
| Deduplication | DOCUMENTED | none | sha256 + unique constraint | P1 | Image · **D-D2** |
| **Image serving endpoint** | **NOT PLANNED** | none | endpoint + access control + thumbnails | **P0** | Image |
| Timezone correctness | **NOT PLANNED** | `.env` vars only | tz-aware storage policy | P1 | Image |

### 3.5 AI

| Requirement | Current State | Existing Implementation | Missing Work | Priority | Dependencies |
|---|---|---|---|---|---|
| Dependencies | **MISSING** | **none declared** | add torch/torchvision | **P0** | none |
| Stage classifier | DOCUMENTED | stage list in `.env` | model, loader, preprocessing | **P1** | deps, dataset |
| Progress estimation | DOCUMENTED | weights in `.env` | `ProgressService` | **P1** | Prediction · **D-B2** |
| Multi-camera aggregation | DOCUMENTED | window in `.env` | aggregation in service | P1 | Devices · **D-B4/B5** |
| Manual approval (final 20%) | DOCUMENTED | weight in `.env` | endpoint, owner-only guard | P1 | Progress |
| Model registry / versioning | DOCUMENTED | none | `AIModel`, load-time validation | **P1** | Prediction · **D-C5** |
| Detection (YOLO) | DOCUMENTED | none | second model + **bbox annotation (critical path)** | **P1** | classifier · D-C3 ✅ in scope |
| Training / retraining | DOCUMENTED | `ai/training/` empty | scripts, dataset manifest | P2 | dataset · **D-C6** |
| Inference failure handling | **NOT PLANNED** | none | status field, retry | P1 | Prediction · **D-C7** |
| No-model-yet operation | **NOT PLANNED** | none | graceful disabled state | **P0** | — · **D-C8** |

### 3.6 Devices

| Requirement | Current State | Existing Implementation | Missing Work | Priority | Dependencies |
|---|---|---|---|---|---|
| Pairing token | DOCUMENTED | token bytes in `.env` | generation, hashing, one-time display | P1 | Project |
| QR pairing | DOCUMENTED | none | `qrcode` dep, endpoint | P2 | token |
| Camera naming | DOCUMENTED | none | derivation from code + face | P2 | Device |
| Capture schedule | DOCUMENTED | none | fields, device delivery | P1 | Device |
| Face / direction | DOCUMENTED | default in `.env` | enum, field | P2 | Device |
| Multiple cameras | DOCUMENTED | none | aggregation | P1 | Device, Progress |
| Upload transport | DOCUMENTED | none | HTTP or WS ingestion | P1 | **D-D7** |
| Offline buffering | DOCUMENTED | none | firmware-side | P1 | firmware |
| Unpairing | DOCUMENTED | none | revoke + deactivate | P2 | Device · **D-D6** |
| **Firmware itself** | **NOT PLANNED** | none | entire ESP32 codebase | P1 | hardware · **D-D9** |

### 3.7 Public surface, collaboration, reporting

| Requirement | Current State | Existing Implementation | Missing Work | Priority | Dependencies |
|---|---|---|---|---|---|
| Public homepage feed | DOCUMENTED | page size in `.env` | endpoints, page, thumbnails | P1 | Projects, Images |
| Public project page | DOCUMENTED | none | filtered serializer | P1 | Project |
| Public profiles | DOCUMENTED | none | endpoint, private state | P1 | User |
| Search | DOCUMENTED | limits in `.env` | 3 result types | P2 | Projects, Users · **D-F2** |
| Map links | DOCUMENTED | template in `.env` | component + GPS precision policy | P2 | GPS · **D-F4** |
| Contact Us | DOCUMENTED | rate limit in `.env` | model, endpoint, page | P3 | none |
| Collaborator UI | DOCUMENTED | none | members panel | P2 | ProjectMember |
| Remarks | DOCUMENTED | none | model, endpoint, panel | P2 | Project |
| Reference uploads | DOCUMENTED | dirs in `.env` | `ProjectAsset`, uploader | P3 | Project |
| CSV report | DOCUMENTED | dir in `.env` | generation, endpoint | P2 | Predictions |
| PDF report | DOCUMENTED | **no reportlab dep** | dep + generation | P2 | Predictions · **D-G2** |
| Live dashboard updates | DOCUMENTED | none | `ConnectionManager`, hook | P2 | Predictions |

---

## 4. Milestone Roadmap

Ordered by dependency, not by feature appeal. Each milestone is a **vertical slice** —
backend, API, and frontend together — so every milestone ends with something demonstrable.

**Two deliberate sequencing choices:**

1. **Manual image upload (M3) comes before devices (M5).** It exercises storage, metadata,
   dedupe, and serving with no hardware, so the AI can be built and tested against real
   images before an ESP32 exists. The device leg then becomes one more entry point into an
   already-proven pipeline.
2. **AI (M4) comes before devices (M5).** The AI is the thesis's novel contribution and its
   largest risk. Proving it early — against manually uploaded images — means hardware delays
   cannot threaten the core result.

| # | Milestone | Size | Depends on | Blocking decisions |
|---|---|---|---|---|
| **M0** | Foundation repair | S | — | none |
| **M1** | Identity and access | M | M0 | D-A1, D-A2, D-A3, D-A7 |
| **M2** | Projects | M | M1 | D-A5 |
| **M3** | Images (manual) | M | M2 | D-D2, image serving |
| **M4** | AI and progress | L | M3 | D-B2, D-C1/C2, D-C3, D-C8 |
| **M5** | Devices and firmware | L | M4 | D-D7, D-D1, D-D3, D-D4, D-D9 |
| **M6** | Public surface | M | M4 | D-F4 |
| **M7** | Collaboration, remarks, status | M | M5 | D-A2, D-A4 |
| **M8** | Reports and assets | M | M7 | D-G2 |
| **M9** | Detector, retraining, polish | L | M8 | D-C6 |

> **Annotation runs outside this sequence.** D-C3 confirms detection as a required
> deliverable, so bounding-box labelling is on the critical path and proceeds **in parallel
> from now on** — it does not wait for M9. M9 is when the trained detector is *integrated*,
> not when the data work starts.

### M0 — Foundation repair · **the first implementation milestone**

Detailed in §5 below.

### M1 — Identity and access
**Objective.** A person can register, log in, and view a profile; the permission system exists.
**Backend.** `User`, `ProjectMember`; auth service (hash, JWT); `core/permissions.py`.
**Database.** users, project_members. Soft-delete columns per D-A7/D-A3.
**API.** `POST /auth/register`, `POST /auth/login`, `GET /auth/me`, `GET /users/{username}`, `PATCH /users/me`.
**Frontend.** Register (with role select), Login, `/me` profile, auth hook, protected routing.
**AI / Hardware.** None.
**Testing.** Password hashing, JWT round-trip and expiry, uniqueness violations, profile privacy, the full permission matrix as a table-driven unit test.
**Docs.** API.md started; DECISIONS A1/A2/A3/A7 marked resolved.
**DoD.** Register → log in → land on `/me` → see your role → refresh and stay logged in. Permission matrix has a passing test per cell.

### M2 — Projects
**Objective.** An account holder can create and manage project folders.
**Backend.** `Project`; code validation (format, per-owner uniqueness, immutability once images exist); visibility filtering in the repository.
**API.** Projects CRUD + archive.
**Frontend.** Create form, projects section on `/me`, project detail shell, map location picker.
**Testing.** Code validation, visibility filtering (a private project is invisible to non-members), archive behaviour.
**DoD.** Create a project, see it on your profile, open its page; another account cannot see it while private.

### M3 — Images (manual upload)
**Objective.** Images reach the system with correct metadata and can be viewed — no hardware.
**Backend.** `Image`; storage service (content-addressed, path-traversal safe); filename parser; sha256 dedupe; thumbnails.
**API.** `POST /upload`, `GET /projects/{id}/images`, **`GET /images/{id}/file`** (with access control — currently undesigned).
**Frontend.** Drag-drop upload, image gallery with GPS and timestamp.
**Testing.** Right-split filename parsing (**including the underscore-in-code case**), dedupe idempotency, oversize/wrong-type rejection, traversal attempt, private-image access denial.
**DoD.** Upload an image, see it in the gallery with metadata; re-uploading the same file creates no duplicate.

### M4 — AI and progress
**Objective.** Uploaded images produce a stage, a progress figure, and a timeline.
**Backend.** `Prediction`, `AIModel`; `ProgressService`; ingestion commits the image *before* inference.
**AI.** Add torch/torchvision; ResNet18 loader with class-count validation; preprocessing; training script; dataset manifest.
**Frontend.** Stage breakdown (4×20% + locked approval segment), progress timeline (Recharts), approval panel.
**Testing.** Progress formula, aggregation, approval gate (owner-only, requires ≥80%), failed inference recorded not dropped, **system fully operational with no model loaded**.
**DoD.** Upload → stage + progress appear → timeline renders → owner approves at 80% → 100%. Every prediction is attributable to a model version.

### M5 — Devices and firmware
**Objective.** A real ESP32 captures, geotags, buffers, and uploads automatically.
**Backend.** `Device`; token generation/hashing; device auth dependency; ingestion entry point; QR.
**Frontend.** Pair modal (one-time token + QR), device list, schedule config, unpair.
**Hardware.** `firmware/`: deep sleep, capture, GPS, SD buffering, WiFi check, upload with retry, backlog replay oldest-first.
**Testing.** Token hashing and revocation, project resolution from token, duplicate retry idempotency, GPS/clock validation, multi-camera aggregation.
**DoD.** A powered ESP32 wakes on schedule, captures, uploads unattended, and the dashboard updates with no refresh.

### M6 — Public surface
**Objective.** Visitors browse public projects without an account.
**Backend.** Public repositories (visibility filtered), search, GPS precision policy.
**Frontend.** Homepage feed, public project page, public profile with private state, search, contact.
**Testing.** **Anonymous-caller leak audit asserting on serialized payloads** — no tokens, emails, member lists, or private remarks.
**DoD.** Logged out, browse the homepage, open a public project, view a public profile, see "This account is private" for a private one.

### M7 — Collaboration, remarks, status
**Objective.** Multiple people work one project; status reflects reality.
**Backend.** Membership endpoints; `DelayRemark`; `StatusService` (offline/inactive/delayed).
**Frontend.** Members panel, remarks panel, status badges.
**DoD.** Add a collaborator; they see the private project with correctly limited rights. Status transitions demonstrably on a stalled and an offline project.

### M8 — Reports and assets
**Objective.** Export progression data; upload blueprints.
**Backend.** CSV + PDF (add `reportlab`); model-version annotation per D-G2; `ProjectAsset`.
**DoD.** Both formats download with correct data and stated model versions.

### M9 — Detector integration, retraining, polish
**Objective.** Integrate the element detector (required deliverable, D-C3); retraining loop;
hardening.
**AI.** Single multi-class element detector; element evidence feeds `ProgressService` as the
D-B2 option-E refinement; the classifier path remains the fallback.
**Testing.** Progress remains correct with the detector disabled; detection failure degrades
to classifier-only rather than failing the pipeline.
**DoD.** Detection contributes to progress; a new model version can be trained, registered,
and promoted **without altering any historical prediction.**

---

## 5. First Implementation Milestone — M0: Foundation Repair

**Do this before any feature work.** Nothing else can be built or verified until the
repository runs, and the contradictions in §2 will otherwise be inherited by every
subsequent milestone.

**Objective.** A developer clones the repository, runs two commands, and gets a working
backend and frontend that talk to each other. No product features.

### Scope

**Version control**
- `git init`, verify `.gitignore` covers `.env` and `*.db`, initial commit
- Add `LICENSE` (README already references it)

**Backend**
- `app/core/config.py` — Pydantic `Settings` reading every `.env.example` key, validated at startup
- `app/db/session.py` — async engine + session factory (one per process)
- `app/main.py` — FastAPI app, lifespan, CORS from settings, `GET /health`
- `app/api/router.py` — empty aggregating router
- `app/core/exceptions.py` — base error types + handlers
- `alembic.ini` + `alembic/env.py` wired to `Settings` and the ORM metadata; one empty baseline migration

**Dependencies** — resolve §2.3
- Add `torch`, `torchvision` (CPU wheels), **`ultralytics`** (D-C3: detection is in scope),
  `reportlab`, `qrcode[pil]`, `email-validator`
- Pin `bcrypt<4.1` alongside `passlib==1.7.4` (known incompatibility)
- Decide: keep AI deps in `requirements.txt`, or split `requirements-ai.txt` so the API can
  be installed without a ~2 GB torch download

**Frontend** — resolve §2.2
- Move `package.json` to `dashboard/` (matching both README and CLAUDE.md), or change both
  docs. **Moving the file is the smaller change.**
- Add `vite.config.ts` (`@/` alias), `tsconfig.json`, `index.html`, `tailwind.config.js`,
  `postcss.config.js`, `src/main.tsx`, `src/App.tsx`, `src/styles/globals.css`
- Add `@typescript-eslint/*` so linting works; add the map library once D-F4 is settled

**Testing**
- `conftest.py` with an in-memory SQLite fixture and an `httpx` client fixture
- One passing test: `GET /health` returns 200

**Docker** — resolve §2.1
- `Dockerfile.backend`, `Dockerfile.dashboard`
- Add `env_file: .env` to compose; create `dataset/raw/.gitkeep`, `outputs/reports/.gitkeep`, `models/.gitkeep`

**Documentation**
- Create `documentation/SETUP.md` (fixes the broken README link) with the *verified* commands
- Fix the README `LICENSE` and `API.md` links

### Explicitly out of scope
No models, no auth, no routes beyond `/health`, no UI beyond a blank shell. Feature work
starts at M1.

### Definition of Done
1. `git log` shows an initial commit
2. `pip install -r requirements.txt` succeeds on a clean venv
3. `uvicorn app.main:app --reload` starts; `/health` returns 200; `/docs` renders
4. `npm install && npm run dev` serves a blank page at :5173 with no console errors
5. `npm run type-check` and `npm run lint` both pass
6. `alembic upgrade head` succeeds against SQLite
7. `pytest` passes with at least one real test
8. `docker-compose up` builds and starts all three services
9. Every command in SETUP.md has been executed and confirmed, not merely written

### Dependencies
None. M0 can begin immediately — it requires no open decision from
[DECISIONS.md](DECISIONS.md). That is deliberate: it lets foundation work proceed in
parallel with your rulings on the M1 decisions.

---

## 6. Frontend Flows — Intended vs. Actual

**Actual state: none of these exist.** `dashboard/src/` is entirely empty, so every flow
below is a gap, not a deviation. Recorded as the target for M1–M6.

```
VISITOR
  Homepage (public feed)
    → Search  ─────────────→ owner | location | project results
    → Public project page  → progress · timeline · stages · latest image + GPS → map link
    → Public profile       → their public projects   [or "This account is private."]
    → Register / Login

ACCOUNT HOLDER
  Register (username · email · role · password)
    → /me profile          → set company · projects section (with status badges)
    → Create Project       → name · location+GPS · code · deadline · workers? · visibility
    → Project page

PROJECT OWNER (project page)
  → Images (gallery, GPS + timestamp)
  → AI results (stage + confidence, per model version)
  → Progress (4 × 20% + locked approval segment)
  → Timeline (Recharts, deadline reference line)
  → Reports (PDF / CSV modal)
  → Cameras (pair · QR · schedule · face · unpair)
  → Collaborators (add by username + role)
  → Remarks · Reference uploads

CAMERA
  Pair (token/QR) → Configure (time · interval · face)
    → Capture → Geotag → Store to SD → Check WiFi
    → Upload (retry from SD if offline)
    → Ingest → AI → Progress recomputed → Dashboard updates live
```

**Two structural notes.** The post-authentication landing is `/me`, not `/dashboard` —
the profile is the hub. And the project page carries eight distinct concerns; it needs a
tabbed or sectioned layout from the start, since retrofitting navigation onto a monolithic
page is expensive. Note that `dashboard/src/components/` already contains empty `layouts/`
and `navigation/` directories, which anticipate exactly this.
