# GeoVision V2 - Complete Implementation Guide

## Project Overview
GeoVision is a construction site monitoring platform that combines:
- **AI Pipeline**: ResNet18 (stage classification) + optional YOLOv8 (object detection)
- **Backend**: FastAPI with SQLAlchemy async ORM
- **Frontend**: React + TypeScript + Tailwind CSS
- **Real-time**: WebSocket for device uploads and dashboard live updates
- **Database**: PostgreSQL (production) / SQLite (local dev)

**Target**: Full-featured academic prototype with production-ready behavior.

### Documentation map — read in this order

| Document | Owns | Read when |
|---|---|---|
| [documentation/PRODUCT_SPEC.md](documentation/PRODUCT_SPEC.md) | **What** the product does | always, first |
| [documentation/ARCHITECTURE.md](documentation/ARCHITECTURE.md) | **How** it is built — settled technical design | before writing code |
| [documentation/DECISIONS.md](documentation/DECISIONS.md) | **What is not settled** — open decisions | before implementing anything marked 🔓 |
| [documentation/ROADMAP.md](documentation/ROADMAP.md) | Current state, gap analysis, milestones | to find what to work on next |
| **CLAUDE.md** (this file) | Implementation guide for AI coding sessions | while implementing |

> ⚠️ **Status: the repository contains no source code.** All 28 code directories are empty.
> Nothing in this guide has been implemented or validated. Sections below marked
> **UNDER REVIEW** conflict with an open entry in DECISIONS.md — **do not implement them
> until that decision is ratified.** Start from [ROADMAP.md §5](documentation/ROADMAP.md)
> (Milestone M0), which is unblocked and can begin immediately.

---

## Core Domain Rules

These four rules drive most of the schema and are easy to get subtly wrong. Read them before
writing any model.

### 1. Progress = 4 INDEPENDENT AI stages (80%) + 1 manual gate (20%)

**Revised 2026-08-10 — D-B10 (USER REQUIREMENT). Supersedes the previous sequential,
confidence-scaled model, which is withdrawn.**

```python
CONSTRUCTION_STAGES = ["Foundation", "Structural", "Roofing", "Finishing"]  # 🔓 D-B8: name
STAGE_WEIGHT_PERCENT = 20      # each stage, INDEPENDENTLY
AI_PROGRESS_CAP = 80           # 4 x 20 — the AI can never exceed this
APPROVAL_WEIGHT_PERCENT = 20   # Project Handler sign-off only
```

**Stages are NOT sequential.** Each carries its own score, and they overlap:

```
Foundation 11/20 · Structural 5/20 · Roofing 0/20 · Finishing 0/20  →  16%
```

Progress comes from **aggregated element evidence**, not from classifier confidence:

```
image → preprocessing → YOLOv8 → element evidence (counts + coverage)
      → per-stage rubric → 4 independent scores → sum (cap 80) → manual approval
```

> **The governing rule: detector confidence is an ADMISSION THRESHOLD, never a progress
> multiplier.** A detection either counts as evidence or it does not. Once admitted, progress
> comes from *how much* was found — counts and coverage — never from how sure the model was.

Three rules that follow, each easy to get wrong:

- **Unobserved ≠ 0%.** A stage whose indicators are not visible (wrong face, occlusion,
  unusable frame) is *unobserved*. Scoring it zero reports a hidden completed roof as not
  started.
- **Transient elements invert.** Formwork and scaffolding appear *during* a stage and are
  removed when it finishes. Rewarding only presence would score a finished foundation lower
  than an in-progress one.
- **Store the evidence, not just the scores.** Rubric weights will change during evaluation;
  stored evidence lets progress be recomputed without re-running inference.

🔓 The rubric itself (indicator weights and thresholds) is **D-B9 — NEEDS USER DECISION**;
it requires construction-domain knowledge. Full design:
[ARCHITECTURE.md §5.1–5.5](documentation/ARCHITECTURE.md).

At `>= 80%` the project moves to `AWAITING_APPROVAL` and the owner is notified. Only
`POST /projects/{id}/approve` (owner only) awards the last 20% and sets `COMPLETED`.

> ⚠️ **Model roles**: **YOLOv8 is primary** — element detection (D-C3, in scope).
> **ResNet18 has no assigned role** and may be dropped; it is *not* a stage classifier under
> this architecture, which would duplicate the evidence layer. See **D-C9**. Do not build
> against it until ruled.

### 2. Multi-camera aggregation

Aggregation is **per stage**, across each **reporting** device, inside the window (default 24h):

```python
# for each stage independently
stage_score[s] = sum(w_d * score_d[s] for d in reporting) / sum(w_d for d in reporting)
overall = min(sum(stage_score.values()), AI_PROGRESS_CAP)
```

Devices that did not report in the window are **excluded, not zeroed** — a flat battery on
one camera must not drag project progress down.

### 3. Naming conventions

| Thing | Format | Example |
|---|---|---|
| Project code | `{INITIALS}_{NUMBER}` | `NG_00`, `BM_01`, `AYU_05` |
| Image filename | `{CODE}_{YYYYMMDD}_{HHMMSS}_{NN}.jpg` | `NG_00_20260810_143000_01.jpg` |
| Device name | `ESP_{CODE}_{FACE}` | `ESP_NG_00_FD` |

Face initials: `F` (Front, 1 face), `FD` (Front Diagonal, 2 faces — **default**),
`B` (Back), `BD` (Back Diagonal).

**Filename parsing gotcha**: the project code itself contains an underscore, so never
`split("_")[0]`. Split from the **right** — the last three segments are date, time, and
photo number; everything before them is the code.

```python
stem = Path(filename).stem
code, date_s, time_s, seq = stem.rsplit("_", 3)   # -> "NG_00", "20260810", "143000", "01"
```

Project code is immutable once the project has images — changing it orphans stored filenames.

### 4. Two kinds of "role"

- **`User.account_role`** — job title from registration (engineer, manager, home owner…).
  Profile metadata. **Never** read it for an authorization decision.
- **`ProjectMember.role`** — per-project permission level (owner/manager/editor/engineer/
  employee/viewer). This is the only thing permission checks consult.

---

## Architecture Overview

### Backend (FastAPI)

**Public — no authentication**
```
GET  /api/v1/public/projects          → Homepage feed (public projects only)
GET  /api/v1/public/projects/{id}     → Public project folder view
GET  /api/v1/public/users/{username}  → Public profile, or {"is_private": true}
GET  /api/v1/public/search            → q + type=owner|location|project
POST /api/v1/contact                  → Contact Us submission
```

**Auth**
```
POST /api/v1/auth/register            → username, email, account_role, password
POST /api/v1/auth/login               → JWT token
GET  /api/v1/auth/me                  → Current user
```

**Profiles**
```
GET   /api/v1/users/{username}        → Profile (respects is_public + own-account bypass)
PATCH /api/v1/users/me                → account_role, company, is_public, display_name
```

**Projects**
```
GET    /api/v1/projects               → Owned + member-of + public
POST   /api/v1/projects               → Create (name, location, lat/lng, code, deadline,
                                         worker_count?, is_public)
GET    /api/v1/projects/{id}          → Detail + stats + stage breakdown + status
PATCH  /api/v1/projects/{id}          → Settings (deadline, workers, visibility, location)
DELETE /api/v1/projects/{id}          → Owner only
POST   /api/v1/projects/{id}/approve  → Owner only: final 20%, status=COMPLETED
```

**Collaboration**
```
GET    /api/v1/projects/{id}/members            → List members + roles
POST   /api/v1/projects/{id}/members            → Add by username + role (owner only)
PATCH  /api/v1/projects/{id}/members/{user_id}  → Change role (owner only)
DELETE /api/v1/projects/{id}/members/{user_id}  → Remove (owner only)
```

**Devices**
```
GET    /api/v1/projects/{id}/devices            → List paired cameras
POST   /api/v1/projects/{id}/devices            → Pair: face + schedule → token (once) + QR
PATCH  /api/v1/devices/{id}                     → capture_time_of_day, interval, weight
POST   /api/v1/devices/{id}/rotate-token        → New token, invalidates old
DELETE /api/v1/devices/{id}                     → Unpair (revokes token immediately)
```

**Assets, images, remarks**
```
POST /api/v1/projects/{id}/assets     → Blueprint / 3D render / reference upload
GET  /api/v1/projects/{id}/assets     → List assets
POST /api/v1/projects/{id}/remarks    → Delay / weather / note (owner + manager)
GET  /api/v1/projects/{id}/remarks    → List (public ones visible to visitors)
POST /api/v1/upload                   → Store image, no inference
POST /api/v1/predict                  → Upload + classify in one call
GET  /api/v1/history                  → Prediction history (filterable, paginated)
```

**Reports, notifications, model registry**
```
POST /api/v1/reports/csv              → CSV download
POST /api/v1/reports/pdf              → PDF download (ReportLab)
GET  /api/v1/notifications            → In-app notifications
POST /api/v1/notifications/{id}/read  → Mark read
GET  /api/v1/model/status             → AI model availability
POST /api/v1/models/register          → Register checkpoint (must declare num_classes)
```

**WebSocket**
```
GET /api/v1/ws/device                 → ESP32 upload channel   [DECIDED D-D7; auth in 1st frame, D-D1]
GET /api/v1/ws/dashboard?token=<JWT>  → Browser live updates
GET /api/v1/ws/public                 → Anonymous feed updates  [UNDER REVIEW — D-F1: recommend dropping]
```

> Also missing from this list and required: **`GET /images/{id}/file`** — nothing currently
> serves image files to the browser, and access control for a private project's images is
> undesigned. See [ROADMAP.md §2.8](documentation/ROADMAP.md).

### Frontend routes

| Route | Access | Purpose |
|---|---|---|
| `/` | public | Homepage — public construction feed |
| `/search` | public | Owner / location / project search |
| `/contact` | public | Contact Us |
| `/login`, `/register` | public | Auth |
| `/u/:username` | public | Profile, or "This account is private." |
| `/projects/:id` | public\* | Project folder — renders public or member view |
| `/me` | auth | **Post-registration/login landing** — own profile + projects + Create Project |
| `/dashboard` | auth | Aggregate stats across all accessible projects |
| `/projects/:id/upload` | auth | Drag-drop upload + immediate prediction |

\* public projects only; private projects require membership.

> Changed from the earlier spec: the post-auth landing is `/me` (profile), **not**
> `/dashboard`. Dashboard remains as a separate aggregate view.

### Key Entities

- **User**: username, email, hashed_password, `account_role`, `company` (nullable),
  `display_name`, `is_public` (profile visibility), is_active
- **Project**: `code` (`NG_00`), name, `intended_use`, location, `latitude`, `longitude`,
  owner, is_public, worker_count, `deadline`, `status`, `is_delayed`, `ai_progress`,
  `approved_at`, `approved_by_id`
- **ProjectMember**: project FK, user FK, `role` (owner/manager/editor/engineer/employee/
  viewer), added_at, added_by
- **Device**: project FK, token_hash, `name` (`ESP_NG_00_FD`), `face`, is_active,
  last_seen_at, capture_time_of_day, capture_interval_minutes, `weight`
- **Image**: project FK, `device_id` (nullable — manual uploads), filename, `latitude`,
  `longitude`, `captured_at`, `photo_number`, `source` (device/manual), uploaded_at
- **Prediction**: image FK, model FK, `element_evidence` (JSON: per-class counts + coverage),
  `stage_scores` (JSON: 4 independent 0–20 scores), `stage_observability` (JSON),
  `overall_progress`, `rubric_version`, `preprocess_params` (JSON), status, created_at
  — **no single `stage` string**; it cannot express overlapping stages (D-B10)
- **ProjectAsset**: project FK, `kind` (blueprint/render/reference), file_path, uploaded_by
- **DelayRemark**: project FK, `remark_type` (delay/weather/note/inspection), remark,
  `expected_delay_days`, `is_public`, author
- **ContactMessage**: name, email, subject, body, created_at
- **AIModel**: model_name, checkpoint_path, `num_classes`, `class_names`, `version`, is_active

> ⚠️ **Revised — see [ARCHITECTURE.md §3.1](documentation/ARCHITECTURE.md).**
> **StageProgress** and **Notification** were listed here and are now **cut**. StageProgress
> is fully derivable from the prediction history, so a table would be a cache that can
> disagree with its source. The only required notification ("you reached 80%, go inspect")
> is a *computed state*, not an event needing a log. Project status is likewise computed on
> read, never stored. Required tables: **User, Project, ProjectMember, Device, Image,
> Prediction, AIModel** — seven, of which only three are needed at M1.

---

## Permission Matrix

Implement once in `core/permissions.py`; call it from every route. Never inline these checks.

| Capability | Owner | Manager | Editor | Engineer | Employee | Viewer | Public\* | Visitor\* |
|---|---|---|---|---|---|---|---|---|
| View project | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| View devices / tokens | ✅ | ✅ | — | — | — | — | — | — |
| Upload image / asset | ✅ | ✅ | ✅ | ✅ | — | — | — | — |
| Pair / unpair device | ✅ | ✅ | — | — | — | — | — | — |
| Edit project settings | ✅ | ✅ | — | — | — | — | — | — |
| Add / remove members | ✅ | — | — | — | — | — | — | — |
| Add remark | ✅ | ✅ | — | — | — | — | — | — |
| Generate report | ✅ | ✅ | — | — | — | — | — | — |
| Final approval (+20%) | ✅ | — | — | — | — | — | — | — |
| Delete project | ✅ | — | — | — | — | — | — | — |

\* only when `project.is_public`.

```python
def can_view_project(project, user) -> bool:
    return project.is_public or is_member(project, user)

def can_view_profile(profile, viewer) -> bool:
    return profile.is_public or (viewer is not None and viewer.id == profile.id)
```

Private profiles remain **searchable** — search returns the row, the profile page returns
`{"is_private": true}`. Private *projects* are excluded from search entirely.

---

## Status Derivation

Computed by `ProjectStatusService`, not stored ad-hoc. Precedence, first match wins:

```python
COMPLETED           if project.approved_at is not None
AWAITING_APPROVAL   if ai_progress >= AI_PROGRESS_CAP
SETUP               if no active device or no images yet
OFFLINE             if every active device missed >= PROJECT_OFFLINE_AFTER_MISSED_CAPTURES cycles
INACTIVE            if images still arriving but ai_progress unchanged for PROJECT_INACTIVE_AFTER_DAYS
ACTIVE              otherwise
```

`is_delayed` is computed **independently** and can coexist with any status — the UI badge
renders "Offline · Delayed". Raised when projected completion exceeds `deadline`, or when
elapsed-schedule % exceeds actual progress % by `PROJECT_DELAYED_BEHIND_SCHEDULE_PERCENT`.

Offline and inactive are deliberately distinct: offline dispatches a technician to the
camera, inactive dispatches a manager to the site.

---

## Device WebSocket Protocol

> ✅ **DECIDED — [D-D7](documentation/DECISIONS.md), 2026-08-10.** WebSocket confirmed for the
> device leg. Two required additions to the protocol below:
> 1. **Authenticate in the first frame, never the query string** (D-D1) — query strings land
>    in access logs in plaintext.
> 2. **The server pushes capture schedule + server clock on connect.** The owner changes the
>    schedule from the dashboard and the device is asleep almost always, so this is a required
>    protocol feature, not an extra.

The ESP32 firmware and the backend must agree exactly on this. Uploads are automatic — no
user action, no page refresh.

```
1. Device connects  ws://host/api/v1/ws/device?device_token=<token>
2. Server validates → {"type":"ready","device":"ESP_NG_00_FD","project_code":"NG_00"}
3. Device TEXT      {"type":"capture_meta","filename":"NG_00_20260810_143000_01.jpg",
                     "captured_at":"2026-08-10T14:30:00+08:00","lat":14.5995,"lng":120.9842,
                     "photo_number":1,"bytes":184320}
4. Device BINARY    raw JPEG bytes (chunked; server buffers)
5. Device TEXT      {"type":"capture_end","sha256":"…"}
6. Server           runs pipeline → {"type":"result","status":"success","image_id":123,
                     "prediction":{…},"project_progress":62.4}
7. Server           broadcasts the event to dashboard + public listeners
```

Rules:
- The device **never sends a project id** — the folder is resolved from the token.
- On `{"status":"error","retry":true}` the device **keeps the file on SD** and retries at the
  next wake. Never delete a local file before a success acknowledgement.
- Backlog is uploaded **oldest-first** on reconnect so the timeline stays ordered.
- Heartbeat ping/pong keeps `last_seen_at` fresh; it drives OFFLINE detection.
- Reject frames exceeding `MAX_UPLOAD_SIZE_MB` before buffering, not after.

---

## Implementation Steps

### Phase 1: Backend Foundation

#### 1.1 Project Setup
- `requirements.txt`: FastAPI, SQLAlchemy, asyncpg/aiosqlite, pydantic, python-jose, passlib,
  pillow, reportlab, qrcode
- `.env.example`: all env vars (DATABASE_URL, SECRET_KEY, CORS_ORIGINS, model paths, stage
  weights, status thresholds)
- `docker-compose.yml`: PostgreSQL + Redis (optional)

Use SQLite locally (`sqlite+aiosqlite:///./geovision_dev.db`), PostgreSQL in production.

#### 1.2 Database Models (`backend/app/models/`)
`base.py` (declarative base + CreatedAt mixin), `user.py`, `project.py`, `project_member.py`,
`device.py`, `image.py`, `prediction.py`, `stage_progress.py`, `project_asset.py`,
`delay_remark.py`, `notification.py`, `contact_message.py`, `ai_model.py`

**Rule**: always `Mapped[Type]` with `mapped_column()`, never bare `Column()`.

Enums live in `models/enums.py`: `AccountRole`, `MembershipRole`, `ProjectStatus`,
`CameraFace`, `AssetKind`, `RemarkType`, `NotificationType`.

#### 1.3 Auth Service (`backend/app/services/auth_service.py`)
- `hash_password()` — bcrypt
- `decode_access_token()` — JWT validation
- `AuthService.register()` — uniqueness check, hash, insert; **requires `account_role`**
- `AuthService.authenticate()` — look up username, verify password, return JWT

#### 1.4 Database Session (`backend/app/db/session.py`)
`create_engine_from_settings()`, `build_session_factory()` (expire_on_commit=False), lifespan
management in `main.py`. Single engine + factory per process, not per request.

#### 1.5 Dependencies (`backend/app/core/dependencies.py`)
`get_current_user()`, `get_current_user_optional()` (**required for every public route** —
public pages must render for anonymous callers and enrich for signed-in ones),
`get_current_device()` (X-Device-Token → hash → lookup), `get_db_session()`,
`get_predictor()`, `get_settings()`

#### 1.6 Permissions (`backend/app/core/permissions.py`)
`is_member()`, `member_role()`, `can_view_project()`, `can_edit_project()`,
`can_manage_devices()`, `can_manage_members()`, `can_approve()`, `can_view_profile()`.
Single source of truth for the permission matrix above.

#### 1.7 Main App (`backend/app/main.py`)
```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.db_engine = create_engine_from_settings(settings)
    app.state.db_session_factory = build_session_factory(engine)
    app.state.predictor = load_predictor()          # may be None if weights missing
    app.state.connection_manager = ConnectionManager()
    yield
    # shutdown: dispose engine, close sockets
```
Add CORSMiddleware with `allow_origins=settings.cors_origins_list`.

### Phase 2: API Routes

Route modules under `backend/app/api/routes/`: `auth.py`, `users.py`, `public.py`,
`projects.py`, `members.py`, `devices.py`, `assets.py`, `remarks.py`, `upload.py`,
`predict.py`, `history.py`, `reports.py`, `notifications.py`, `contact.py`, `search.py`,
`ws_device.py`, `ws_dashboard.py`, `ws_public.py`

Notes per module:

- **`public.py`** — the visitor surface. Every query filters `is_public == True` at the
  repository level, never in the route. Anonymous callers must never trigger an auth error.
- **`search.py`** — three result types (owner, location, project). Private projects excluded;
  private profiles included but returned with `is_private: true`.
- **`projects.py`** — `POST` validates the code against `PROJECT_CODE_PATTERN` and uniqueness
  per owner; rejects a code change once images exist. `POST /{id}/approve` is owner-only,
  requires `ai_progress >= 80`, sets `approved_at`, `approved_by_id`, status `COMPLETED`.
- **`devices.py`** — `POST` generates the token, stores only its **hash**, returns the plaintext
  **once** alongside a QR payload; auto-derives `name` from project code + face.
- **`upload.py` / `predict.py`** — validate filename against the naming convention, size, and
  extension; persist GPS + `captured_at`; after `commit()` recompute project progress, update
  `StageProgress`, re-derive status, emit notifications, then
  `connection_manager.broadcast(project_id, event)`.
- **`ws_device.py`** — implements the protocol above.
- **`ws_dashboard.py`** — JWT-authenticated; registers the browser for every accessible project.
- **`ws_public.py`** — unauthenticated; public-project events only. **Never** attach a private
  project to this channel.

**ConnectionManager** (`backend/app/core/ws_manager.py`):
```python
class ConnectionManager:
    async def register(project_id, ws, *, public: bool = False)
    async def unregister(project_id, ws)
    async def broadcast(project_id, event)        # members + dashboard listeners
    async def broadcast_public(project_id, event) # public listeners; only if is_public
```

### Phase 3: AI Integration

**Revised for the detection-first pipeline (D-B10).** Order: preprocessing → YOLOv8 →
element evidence → rubric aggregation → per-stage scores.

- **`ai/inference/preprocess.py`** — normalize; correct perspective/angle and lighting.
  **Record the transform parameters** — they change what the detector sees, so a result is not
  reproducible without them. Per-device calibration is more reliable than per-frame estimation,
  since a mounted camera's geometry is constant.
- **`ai/inference/detect.py`** — YOLOv8 element detection. Returns per-class **counts**
  (discrete elements) and **coverage fractions** (continuous elements, union-of-area). Class
  **names**, never indices. Never returns a stage.
- **`ai/inference/predict.py`** — orchestrates preprocess → detect → evidence. Loaded once in
  lifespan. May return `None` when no checkpoint exists (D-C8 — a legal state).
- 🔓 **ResNet18** — **no assigned role**. Not a stage classifier under this architecture. See
  **D-C9** before writing any classifier code.
- **`ai/utils/stages.py`**
  ```python
  CONSTRUCTION_STAGES = ["Foundation", "Structural", "Roofing", "Finishing"]  # 🔓 D-B8
  STAGE_WEIGHT_PERCENT = 20        # per stage, independently
  AI_PROGRESS_CAP = 80
  APPROVAL_WEIGHT_PERCENT = 20
  DETECTION_ADMISSION_THRESHOLD = 0.5   # admits a detection as evidence — NOT a progress scale
  ```
- **`backend/app/services/progress_service.py`** — the **only** home for the rubric
  aggregation, per-stage scoring, observability handling, and multi-camera aggregation.
  🔓 Rubric weights are **D-B9**.
- **`backend/app/services/status_service.py`** — status precedence and `is_delayed`.

Reference assets (blueprints/renders) are stored and surfaced to the owner in this phase;
feeding them to the model is future work (D-C12 — 3D deferred; an optional per-project
*expected quantities* input is proposed instead). Record the linkage now.

### Phase 4: Frontend Foundation

- **Setup**: React 18, TypeScript, Vite, Tailwind, React Router, Axios, Recharts;
  `@/` path alias; `VITE_API_BASE_URL`, `VITE_WS_BASE_URL`, `VITE_MAP_TILE_PROVIDER`
- **API client** (`src/api/client.ts`): Axios instance + request interceptor attaching the
  bearer token. Public endpoints must work with **no** token attached.
- **Hooks**: `useAuth` (module-level token + `useSyncExternalStore`), `useApi<T>`,
  `useWebSocket`, `usePublicFeed`, `useDisclosure`
- **Pages**: `HomePage` (public feed), `SearchPage`, `ContactPage`, `LoginPage`,
  `RegisterPage` (with account-role select), `ProfilePage` (`/u/:username`, handles the
  private state), `MyProfilePage` (`/me` — landing, projects section, Create Project),
  `DashboardPage`, `ProjectDetailPage`, `UploadPage`
- **Components**:
  - common: `Button`, `Card`, `Input`, `Select`, `Modal`, `Table<T>`, `StatusBadge`,
    `ErrorBoundary`
  - public: `PublicProjectCard` (thumbnail, GPS, last-image timestamp, progress),
    `MapLink` (opens external maps at the coordinates), `SearchBar`
  - project: `StageBreakdown` (four 20% bars + the approval segment),
    `ApprovalPanel` (owner-only, unlocks at 80%), `DeviceList`, `PairDeviceModal`
    (token + QR, shown once), `RemarksPanel`, `AssetUploader`, `ReportModal`,
    `MembersPanel` (add by username + role)
  - charts: `ProgressChart` (timeline, with the deadline as a reference line),
    `StageDistribution`
- **Styling**: Tailwind + token colors (blueprint, signal, concrete)

The stage bar renders five segments — four 20% AI stages plus a visually distinct 20%
approval segment that stays locked until the owner signs off. That the last fifth is a
human gate should be legible at a glance.

### Phase 5: Integration & Polish

- **Errors** (`core/exceptions.py`): AuthenticationError, PermissionDeniedError,
  InvalidUploadError, NotFoundError, DevicePairingError — each with an HTTP status
- **Validation**: Pydantic on every request/response; frontend form validation
- **Notifications**: emit on 80% reached, delay detected, device offline, member added
- **Testing**:
  - `tests/unit/`: auth, `progress_service` (formula, clamp, multi-camera), `status_service`,
    filename parsing (**including the underscore-in-code case**), permissions matrix
  - `tests/integration/`: project CRUD + privacy, public endpoints as an anonymous caller,
    profile privacy, membership access to private projects, device pairing + token
    revocation, approval flow
- **Documentation**: `documentation/API.md`, `SETUP.md`, `ARCHITECTURE.md`

### Phase 6: Public Surface Hardening

Do this as its own pass — public endpoints are the ones an unauthenticated stranger reaches.

- Audit every `public/*` response for leaked private fields (device tokens, member lists,
  emails, private remarks, asset paths). Assert on the serialized payload in tests.
- Rate-limit search and contact endpoints.
- Confirm the public WebSocket cannot be subscribed to a private project.
- Confirm a private profile leaks nothing beyond username and display name.

---

## Development Workflow

### Local Development
1. Backend: `cd backend && uvicorn app.main:app --reload`
2. Frontend: `cd dashboard && npm run dev`
3. Database: SQLite at `./geovision_dev.db` (auto-created)
4. Access: http://localhost:5173 → http://localhost:8000

### Adding a New Endpoint
1. Define the Pydantic schema in `schemas/`
2. Add the repository method (visibility filtering belongs **here**, not in the route)
3. Add the route handler, calling `core/permissions.py` for any access decision
4. Register the router in `router.py`
5. Add the frontend API call in `services/`
6. Wire it into the component

---

## Key Design Principles

1. **Single Source of Truth**: settings in `Settings`, queries in repositories, AI logic in
   services, permissions in `core/permissions.py`, progress math in `progress_service.py`
2. **Fail Fast**: missing env vars and mismatched checkpoints throw at startup, not at request time
3. **Type Safety**: full TypeScript on the frontend, Pydantic + type hints on the backend
4. **Privacy by default**: new fields are private unless deliberately published; every project
   read runs `can_view_project()`, every profile read runs `can_view_profile()`
5. **Async Everything**: SQLAlchemy async + asyncio throughout
6. **Reusable Components**: generic `<T>` hooks and components
7. **No Hardcoding**: model paths, upload dirs, API URLs, stage weights, status thresholds all from `.env`
8. **The AI never finishes a project**: 80% is a hard ceiling; the last 20% is a human decision

---

## Folder Structure

```
geovisionV2/
├── backend/app/
│   ├── api/routes/      # auth, users, public, projects, members, devices, assets,
│   │                    # remarks, upload, predict, history, reports, notifications,
│   │                    # contact, search, ws_device, ws_dashboard, ws_public
│   ├── core/            # config, dependencies, permissions, exceptions, ws_manager
│   ├── db/              # engine, session factory
│   ├── models/          # SQLAlchemy models + enums
│   ├── repositories/    # data access (visibility filtering lives here)
│   ├── schemas/         # Pydantic request/response models
│   ├── services/        # auth, image_storage, prediction, progress, status,
│   │                    # notification, report, search
│   └── main.py
├── dashboard/src/       # api, components (common/public/project/charts), hooks,
│                        # pages, services, types, utils, styles, config
├── ai/                  # inference, training, utils
├── documentation/       # PRODUCT_SPEC.md, API.md, SETUP.md, ARCHITECTURE.md
└── CLAUDE.md
```

---

## Next Steps for a New Claude Session

1. Read [documentation/PRODUCT_SPEC.md](documentation/PRODUCT_SPEC.md), then this file
2. Internalize the four **Core Domain Rules** above — they cause the most rework if missed
3. Follow the phases in order; each builds on the previous
4. Keep to the exact API signatures and schema shapes defined here
5. Test as you go: unit tests for services, integration tests for routes, browser testing for UI

**This is a complete blueprint. Stick to it.**
