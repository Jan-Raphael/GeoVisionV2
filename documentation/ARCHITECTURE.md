# GeoVision V2 — Technical Architecture

Canonical technical design: system boundaries, data model, AI architecture, storage.

**Document responsibilities — do not duplicate across files:**

| Document | Owns |
|---|---|
| [PRODUCT_SPEC.md](PRODUCT_SPEC.md) | **What** the product does — user-facing behaviour |
| **ARCHITECTURE.md** (this file) | **How** it is built — settled technical design |
| [DECISIONS.md](DECISIONS.md) | **What is not yet settled** — open decisions awaiting a ruling |
| [ROADMAP.md](ROADMAP.md) | **Where we are and what is next** — state + gap analysis + milestones |
| [../CLAUDE.md](../CLAUDE.md) | Implementation guide for AI coding sessions |
| [../README.md](../README.md) | Quick start |

> **Status of this document.** Unless a line is marked **USER REQUIREMENT**, everything here
> is **PROPOSED** — a recommendation, not a requirement, and reversible. Items marked 🔓
> depend on an entry in [DECISIONS.md](DECISIONS.md) labelled **NEEDS USER DECISION** and
> must not be implemented before that ruling. See the label definitions at the top of
> DECISIONS.md.

---

## 1. System Boundaries

Five components with deliberately hard boundaries. Each owns its data and talks to the
others only through the named interface.

```
┌─────────────┐   WebSocket    ┌──────────────────────────────┐
│  ESP32-CAM  │───────────────>│           BACKEND            │
│  + GPS + SD │   (upload)     │       FastAPI + async        │
└─────────────┘                │                              │
                               │  ┌────────────────────────┐  │
┌─────────────┐   REST + WS    │  │  API  ·  Services      │  │
│  DASHBOARD  │<──────────────>│  │  Repositories          │  │
│ React + TS  │                │  └───────────┬────────────┘  │
└─────────────┘                └──────────────┼───────────────┘
                                              │
                              ┌───────────────┼───────────────┐
                              │               │               │
                        ┌─────▼─────┐   ┌─────▼─────┐  ┌──────▼──────┐
                        │ POSTGRES  │   │  STORAGE  │  │  AI RUNTIME │
                        │ (SQLite   │   │  images/  │  │  in-process │
                        │  in dev)  │   │  assets   │  │  inference  │
                        └───────────┘   └───────────┘  └─────────────┘
```

**Boundary rules**

1. The **dashboard never talks to the AI runtime or storage directly.** Everything goes
   through the backend API. No signed direct-upload URLs in v2.
2. The **device never sends a project ID.** It presents a pairing token; the backend
   resolves the project. A device that could name its own project could write into any project.
3. The **AI runtime never touches the database.** It takes an image path and returns a
   plain result object. Persistence is the caller's job. This keeps the model testable
   without a database and swappable without touching the schema.
4. **Training never runs inside the API process.** Training is an offline script that
   produces a checkpoint file; the API only ever loads checkpoints. 🔓 *(see D-C6)*
5. **Repositories own visibility filtering.** A route must never hand-write a
   `WHERE is_public` clause — that is how private data leaks when a new endpoint is added.

---

## 2. Backend Layering

```
routes/        HTTP + WS handlers. Parse, authorize, delegate, serialize. No business logic.
services/      Business logic. Progress math, status derivation, storage, reports, auth.
repositories/  All database access. Visibility filtering lives here.
models/        SQLAlchemy ORM.
schemas/       Pydantic request/response. Never return an ORM object from a route.
core/          Config, dependencies, permissions, exceptions, ws_manager.
```

A route handler that contains an `if` about *business* meaning (not authorization) belongs
in a service. A service that writes SQL belongs in a repository.

**Why separate `schemas/` from `models/`:** the ORM model has fields the public must never
see (`token_hash`, `hashed_password`, private coordinates). Serialising ORM objects directly
is the single most common way these leak. A route returns a Pydantic schema, always.

---

## 3. Data Model

### 3.1 What is actually required

The requirements suggest many entities. Most are not needed yet. Creating a table for
something derivable is the cheapest way to introduce a consistency bug — two sources of
truth that silently drift.

| Entity | Verdict | Reasoning |
|---|---|---|
| **User** | ✅ Required — M1 | Identity |
| **Project** | ✅ Required — M1 | Core unit |
| **ProjectMember** | ✅ Required — M1 | Collaboration + access control. Needed at M1 even if the UI comes later, because *every* permission check reads it. Retrofitting it later means rewriting every query. |
| **Device** | ✅ Required — M3 | Camera pairing |
| **Image** | ✅ Required — M2 | Upload record + GPS/timestamp metadata |
| **Prediction** | ✅ Required — M4 | AI output, one row per image per model version |
| **AIModel** | ✅ Required — M4 | Version registry. Required *from the first prediction*, not later — see §5.4. |
| **StageProgress** | ❌ **Derive, do not store** | Fully computable from the prediction history (`max` per stage). A table would be a cache that can disagree with its source. Materialise only if profiling shows a real problem. |
| **ProjectStatus** | ❌ **Compute on read** | A pure function of deadline, progress, and device timestamps. Storing it needs a scheduler to keep it fresh; computing it cannot go stale. |
| **ConstructionStage** | ❌ **Config, not a table** 🔓 | An ordered list in config satisfies "future expansion of stages". Promote to a table only if different project types need different stage sets *(D-B7)*. |
| **Notification** | ⏸️ **Deferred — probably never** | The only required notification is "you have reached 80%, go inspect". That is a *computed state* (`progress >= 80 AND approved_at IS NULL`), not an event needing a log. Add the table only if a genuine multi-event history is required. |
| **ProjectAsset** | ⏸️ Deferred — M6 | Blueprints/renders. Not on the critical path. |
| **DelayRemark** | ⏸️ Deferred — M5 | Simple; no dependencies. |
| **Report** | ❌ **Do not store** | Generate on demand and stream. Storing generated PDFs adds a storage lifecycle problem for no benefit — the underlying data is already persisted. |
| **DatasetVersion** | ❌ **File manifest, not a table** | A CSV/JSON manifest per dataset version is enough for a prototype and keeps datasets versionable outside the app database. |
| **ContactMessage** | ⏸️ Deferred — M7 | Trivial. |

**M1 core = 3 tables** (User, Project, ProjectMember). The full system needs **7**.
That leanness is deliberate and defensible.

### 3.2 Core schema

Types are indicative; `Mapped[T]` + `mapped_column()` throughout, never bare `Column()`.

```
User
  id, username (unique), email (unique), hashed_password
  display_name, account_role, company (nullable)
  is_public (profile visibility), is_active, created_at

Project
  id, code, name, intended_use (nullable)
  location_text, latitude, longitude
  owner_id -> User
  is_public, worker_count (nullable), deadline
  approved_at (nullable), approved_by_id (nullable -> User)
  approval_note (nullable), approval_was_override    🔓 D-B1
  archived_at (nullable)                             🔓 D-A7 — soft archive, never hard delete
  created_at
  UNIQUE (owner_id, code)          # codes are unique per owner, not globally

ProjectMember
  id, project_id -> Project, user_id -> User
  role (manager|editor|engineer|employee|viewer)
  added_at, added_by_id -> User
  UNIQUE (project_id, user_id)
  # The owner is NOT a row here. Ownership lives on Project.owner_id — exactly one
  # owner, enforced structurally rather than by convention.

Device
  id, project_id -> Project
  token_hash (unique), name, face
  capture_time_of_day, capture_interval_minutes, weight
  is_active, last_seen_at, created_at

Image
  id, project_id -> Project, device_id (nullable) -> Device
  filename, storage_path, content_hash (sha256)
  latitude, longitude, gps_valid          🔓 D-D3 — nullable; no fix is NULL, never (0,0)
  captured_at (device-claimed, tz-aware)  🔓 D-D4
  received_at (server, tz-aware)          🔓 D-D4 — both stored; order by captured_at
  photo_number
  source (device|manual), uploaded_by_id (nullable) -> User
  uploaded_at
  UNIQUE (project_id, content_hash)              # exact retry — idempotent, see §4.3
  UNIQUE (device_id, captured_at, photo_number)  # semantic key, 🔓 D-D2

Prediction                                       # revised for overlapping stages, §5.5
  id, image_id -> Image, model_id -> AIModel
  element_evidence    (JSON)  per-class counts, coverage fractions, confidences
                              — class NAMES, never indices (§5.6)
  stage_scores        (JSON)  {"Foundation": 11.0, ... } each 0–20, INDEPENDENT
  stage_observability (JSON)  {"Foundation": 1.0, ... } 0–1; unobserved != zero
  overall_progress    (FLOAT) sum of stage_scores, capped at 80
  rubric_version      (STRING) which rubric produced these scores
  preprocess_params   (JSON)  transforms applied — required for reproducibility
  status (success|failed), error (nullable)      🔓 D-C7
  created_at

  # NOTE: the single `stage` string is REMOVED. It cannot express overlapping stages
  # (Foundation 11/20 while Structural 5/20). Any "current stage" label is DERIVED
  # for display only and must be marked as such.
  # element_evidence is stored so the rubric can be re-tuned and progress recomputed
  # WITHOUT re-running inference — rubric weights will change during evaluation.

AIModel
  id, name, task (classification|detection), version
  checkpoint_path, class_names (JSON array), num_classes
  confidence_threshold, trained_on (dataset manifest ref)
  metrics (JSON), is_active, created_at
  UNIQUE (name, version)
```

### 3.3 Deliberate schema choices

- **`Project.owner_id` is a column, not a `ProjectMember` row with `role='owner'`.**
  Exactly one owner is then a structural guarantee, not something a `CHECK` constraint or
  application code has to police. Permission code reads
  `project.owner_id == user.id or membership.role == …`.
- **`Image.content_hash` with a unique constraint per project.** A device that loses the
  acknowledgement will retry the same file. Without this, every dropped ack becomes a
  duplicate image, a duplicate prediction, and a corrupted progress average. 🔓 *(D-D2)*
- **`Prediction.stage` stores the class *name*, not the index.** When a model is retrained
  with a reordered or extended class list, stored indices silently change meaning and every
  historical prediction becomes wrong. Names survive retraining. This is non-negotiable.
- **`Prediction.status`** lets a failed inference be recorded rather than dropped, so an
  image is never silently absent from the timeline. 🔓 *(D-C7)*
- **`Prediction.model_id` is mandatory.** Without it no historical result is reproducible or
  explainable, which is fatal for a thesis defence.

---

## 4. Device Integration

### 4.1 Transport — DECIDED (D-D7, 2026-08-10)

| Channel | Transport | Rationale |
|---|---|---|
| **Device → backend upload** | ✅ **WebSocket** | Persistent connection avoids a TLS handshake per image when replaying an SD backlog (battery); the server pushes capture-schedule changes and clock sync on connect; heartbeat gives Offline detection without polling |
| **Backend → dashboard live update** | ✅ **WebSocket** | Server-initiated push to an open browser — removes the refresh |
| **Backend → anonymous public feed** | ❌ **None** | Visitors do not need sub-second updates; an unauthenticated socket is attack surface for no benefit (D-F1) |

The device leg is genuinely bidirectional: the owner sets the capture schedule from the
dashboard, and that change must reach a device that is asleep almost all the time. Pushing
schedule and server clock **on connect is a required protocol feature**, not an optional extra.

Authentication happens in the **first frame, never the query string** (D-D1) — query strings
are written to access logs in plaintext.

The device leg still sits behind a transport-independent ingestion service (§4.2), so manual
browser uploads and device uploads share one code path.

### 4.2 Ingestion pipeline

Transport-independent. Every path — device upload, manual browser upload, backlog replay —
runs the same sequence:

```
receive bytes + metadata
  → authenticate (token → device → project)
  → validate (size, extension, magic bytes, filename convention)
  → hash (sha256)
  → dedupe check ────────────── already present? return existing result, stop
  → persist file to storage
  → create Image row (GPS, captured_at, photo_number)
  → COMMIT                      ← image is durable before inference runs
  → run inference
  → create Prediction row
  → recompute project progress
  → broadcast to dashboard listeners
```

**The commit before inference is deliberate.** Inference is the slowest and most
failure-prone step. If it runs inside the upload transaction, a model crash loses the
image — and the device may already have deleted it. Persist first, analyse second; a
failed prediction can always be retried against a stored image.

### 4.3 Trust boundary

The device is an unattended microcontroller in a field. Treat its input as untrusted:

- **Token** → the only proof of identity. Store the hash, never the plaintext.
- **GPS** → 🔓 *(D-D3)* validate against the project location; reject or flag implausible
  coordinates rather than storing them silently.
- **Timestamp** → 🔓 *(D-D4)* an ESP32 without NTP drifts. A wrong clock corrupts filenames
  *and* timeline ordering. Record the server receive time alongside the claimed capture
  time so the two can be reconciled.
- **Size** → reject before buffering, not after.

---

## 5. AI Architecture

### 5.1 Pipeline — USER REQUIREMENT (2026-08-10)

Detection-first and evidence-driven. The classifier is no longer the source of progress.

```
IMAGE
  → PREPROCESSING          normalization; perspective/angle and lighting correction
  → YOLOv8                 construction-element DETECTION  (primary perception)
  → ELEMENT EVIDENCE       what is physically visible, and how much of it
  → EVIDENCE AGGREGATION   deterministic rubric, per stage
  → STAGE-LEVEL PROGRESS   four independent scores, each 0–20%
  → OVERALL PROGRESS       sum, capped at 80%
  → MANUAL APPROVAL        Project Handler inspects → final 20%
```

Two principles carried by this design, both USER REQUIREMENTS:

1. **Detecting an element does not mean the stage is complete.** Progress comes from
   aggregating *multiple* pieces of visual evidence, never from a single detection.
2. **Stages may overlap.** Foundation 11/20 while Structural 5/20 while Roofing 0/20 is a
   valid, expected state. Stages are **not** a sequence with one "current" position.

> **This supersedes the previous classifier-first design and resolves D-B2.** Under
> independent per-stage evidence scores, "Finishing is complete" is directly expressible as
> `Finishing = 20/20`. The 60%-saturation problem and the proposed terminal `Complete` class
> both **dissolve** — no terminal class is needed. Progress no longer derives from softmax
> confidence, so the confidence-is-not-completion defect is designed out rather than patched.

### 5.2 One detector, never one per stage — PROPOSED (D-C1)

Still true, and now more important. A per-stage detector set (`yolo_foundation`,
`yolo_framing`, …) fails on its own terms:

1. **It is circular.** To choose the right detector you must already know the stage — the
   thing you are trying to determine.
2. **It does not extend.** A new stage means training, validating, and versioning a whole new
   model.
3. **Cost scales linearly** in training, labelling, inference, and version management.
4. **No shared learning.** Scaffolding looks like scaffolding in every stage; separate models
   each learn it from a fraction of the data.
5. **It quadruples annotation** — now the dominant cost (§5.6).

One multi-class element detector. Stages are *inferred* from elements, never detected directly.

### 5.3 What each layer outputs

#### Preprocessing — USER REQUIREMENT

Prepares a field-captured frame for inference: pixel normalization, and correction of
perspective/angle and lighting differences where applicable.

Two cautions:
- **Correction must be deterministic and recorded.** Whatever transform is applied changes what
  the detector sees, so the transform parameters belong in the prediction record — otherwise a
  result cannot be reproduced.
- **Perspective correction needs a reference** (known camera pose, or detected planar features).
  A fixed, permanently-mounted camera makes this tractable: the geometry is constant per device,
  so a one-time per-device calibration is more reliable than per-frame estimation.

#### YOLOv8 — element detection

**Per detection:** class name (never an index), bounding box (or polygon, see D-C10),
confidence.

**Aggregated per image, per element class:**

| Output | For | Why |
|---|---|---|
| **instance count** | *discrete* elements — columns, windows, doors, workers, equipment | "6 of 8 columns" is meaningful |
| **coverage fraction** | *continuous* elements — slab, wall surface, roof sheeting, rebar mat, formwork | A wall is an extent, not a count. "Wall detected" says nothing; "wall covers 60% of the façade" does |
| **max / mean confidence** | all | Detection quality, **not** progress |
| **observability flag** | all | Was this element's region visible at all? |

**PROPOSED — two element types, treated differently.** Every element class must be declared
*discrete* or *continuous*; the aggregation rule differs. Counting a wall is meaningless and
measuring a window's coverage is nearly so.

**PROPOSED — coverage uses union of area, not sum.** Overlapping boxes for the same class
must be unioned before computing a fraction, or coverage double-counts and can exceed 100%.

**YOLO never outputs a stage.** Stage is inferred downstream.

#### ResNet18 — role must be justified or dropped (D-C9, NEEDS USER DECISION)

Under the clarified architecture, whole-image **stage classification is redundant**: it would
be a second, independently-disagreeing source of truth for a quantity the evidence layer
already computes. Two sources of truth for one number is a defect, not redundancy.

The one genuinely non-redundant role is a **frame-validity / capture-quality gate**:

```
usable | too dark | blurred | lens obscured (rain, dust, condensation)
       | scene occluded (vehicle/material in front) | wrong view (camera moved)
```

This matters because it protects the aggregation layer from the dominant failure mode of an
unattended outdoor camera: a bad frame produces *low evidence*, which the rubric would read as
*regression*. Gating bad frames out is what prevents false progress drops.

**Honest caveat:** much of this is achievable classically — mean luminance for darkness,
Laplacian variance for blur, frame differencing for a moved camera — with no model, no
labelling, and full explicability. A learned gate is only justified for the harder cases
(partial occlusion, weather obscuration).

A second possible role is a **cross-check**: classify stage independently and flag strong
disagreement with the evidence layer. This has genuine thesis value (model-agreement analysis)
but costs stage labels and creates ambiguity about which source wins.

**Recommendation:** classical quality gating first; add ResNet18 only for the failure classes
heuristics cannot separate. **Dropping ResNet18 entirely is a legitimate outcome** — but see
D-C9, since a submitted research proposal may commit to a classification component.

#### Deterministic evidence layer — the policy tier

Plain code, no ML. Calculates, in order:

1. **Indicator satisfaction** — for each stage's indicator elements, map evidence to `0..1`
   (presence, count vs. expected, coverage vs. target)
2. **Stage fraction** — weighted sum of that stage's indicators, clamped `0..1`
3. **Stage score** — `fraction × 20`, per stage, independently
4. **Per-camera stage vector** — four scores from one viewpoint
5. **Project stage vector** — averaged across *reporting* cameras only (D-B4)
6. **Temporal handling** — ratchet per stage; flag significant drops rather than hiding them
7. **Overall progress** — sum of four stage scores, **capped at 80**
8. **Approval state** — `>= 80% AND not approved` → prompt the Project Handler

> **The governing rule: detector confidence is an ADMISSION THRESHOLD, never a progress
> multiplier.** A detection either counts as evidence or it does not. Once admitted, progress
> comes from *how much* was found — counts and coverage — not from how sure the model was.
> This single rule is what keeps the system from re-introducing the confidence-equals-
> completion error.

### 5.4 Stage rubric — the core artifact (D-B9, NEEDS USER DECISION)

Each stage is defined by weighted indicators. **This table is the system's definition of
progress**, and it requires construction-domain knowledge to set — it is not a modelling
choice. Illustrative only:

```
FOUNDATION (max 20%)
  excavation present            weight 0.15   satisfied by: presence
  rebar mat coverage            weight 0.35   satisfied by: coverage >= target
  formwork present              weight 0.20   satisfied by: presence
  poured slab coverage          weight 0.30   satisfied by: coverage >= target

stage_fraction = Σ(weight × satisfaction)      → 0..1
stage_score    = stage_fraction × 20           → 0..20
```

Three properties the rubric must have:

**Transient elements count as evidence of activity, and their absence as evidence of
completion.** Formwork, scaffolding, and cranes appear *during* a stage and are removed when it
finishes. A rubric that only rewards presence would score a finished foundation *lower* than an
in-progress one. Transient indicators need explicit "present → in progress" and
"was present, now absent, with the permanent element present → complete" semantics.

**Unobserved is not zero.** If a stage's indicators are not visible — wrong camera face,
occlusion, unusable frame — the stage must be marked *unobserved*, not scored 0%. Scoring
zero for "cannot see" would report a completed roof as not started. Renormalize weights over
observed indicators and record an observability score.

**Physically impossible orderings are flagged, not enforced.** Roofing cannot genuinely precede
foundation. Rather than forbidding it, flag a later stage advancing far ahead of an earlier one
— it almost always indicates detector error or occlusion, which is exactly what you want
surfaced.

### 5.5 Representing overlapping stages — PROPOSED

The sequential single-stage model is **replaced**. `Prediction.stage` as one string cannot
express the required state.

```
Prediction
  stage_scores  JSON   {"Foundation": 11.0, "Structural": 5.0, "Roofing": 0.0, "Finishing": 0.0}
  stage_observability JSON {"Foundation": 1.0, "Structural": 0.8, "Roofing": 0.0, "Finishing": 0.0}
  element_evidence    JSON   per-class counts, coverage, confidences
  overall_progress    FLOAT  sum of stage_scores, capped 80
```

Consequences:

- **There is no "current stage."** UI shows four independent bars, not one badge. Where a
  single label is unavoidable (a status chip, a report header), derive a *dominant* stage — the
  highest-ordered stage above a threshold — and label it as derived.
- **Element evidence is stored, not just the scores.** The rubric will be re-tuned during
  evaluation; storing evidence means progress can be recomputed without re-running inference.
  This matters more than it sounds — rubric weights *will* change.
- **`Prediction.stage` (single string) is removed** from the schema in §3.2.

### 5.6 Versioning and reproducibility

The hardest AI requirement here is not accuracy — it is that **retraining must not rewrite
history.** Rules:

1. **Every prediction records its `model_id`.** No exceptions.
2. **Class names, never indices**, in stored predictions (§3.3).
3. **Retraining never mutates existing rows.** A new model produces new predictions going
   forward. Old rows stay valid, attributed to the model that made them.
4. **Promotion is explicit**: register the checkpoint as inactive → evaluate on a held-out
   set → flip `is_active`. Never overwrite a checkpoint file in place; a silently swapped
   file makes every past result unreproducible.
5. **Re-analysis is a user action, not a migration.** "Re-run with model v3" creates *new*
   prediction rows alongside the old ones.
6. **Reports state the model version** behind each figure, and flag any span covering more
   than one version — otherwise a report silently mixes incomparable numbers. 🔓 *(D-G2)*
7. **A checkpoint whose output dimension disagrees with its declared `class_names` fails at
   load**, loudly, at startup. A silently mispredicting model is far worse than a dead one.
8. **The rubric is versioned like a model.** Under §5.1 the rubric — not the network —
   determines the reported percentage. Changing an indicator weight changes every figure the
   system produces, so `rubric_version` is stored on every prediction and reports state it
   alongside `model_id`. **Re-tuning the rubric must not silently restate past results.**

### 5.7 Dataset versioning and annotation

A manifest per version. No data platform — overkill for a prototype.

```
dataset/
  v1/manifest.json      # {version, created_at, class_names, splits, per-file hashes}
  images/               # content-addressed, never renamed
```

`AIModel.trained_on` references a manifest version, closing the loop from a production
prediction back to the exact data that produced its model.

#### Annotation required by the clarified pipeline

Three distinct labelling tasks, with very different costs. 🔓 *(D-C10, D-C11)*

| # | Task | Unit | Cost | Feeds |
|---|---|---|---|---|
| 1 | **Element annotation** — boxes or polygons per element class | per object | **minutes/image** | YOLOv8 training |
| 2 | **Stage-completion ground truth** — expert per-stage completion for a sample | per image/visit | ~1 min/image | Rubric calibration **and** evaluation |
| 3 | **Frame validity** — usable / dark / blurred / occluded / wrong-view | per image | seconds | ResNet18 gate, if adopted (D-C9) |

**Task 2 is the one most likely to be forgotten, and the pipeline cannot be validated without
it.** Element annotation teaches the detector to find rebar; it says nothing about whether
"rebar covering 40% of the frame" means foundation is 55% done. That mapping is the rubric, and
without independent stage-completion labels the rubric's weights are guesses and its output
cannot be evaluated at all.

#### Splitting rule — PROPOSED, and easy to get wrong

**Split train/test by SITE, never randomly.** Images from one site on consecutive days are
near-duplicates; a random split puts near-identical frames in both train and test and inflates
every metric, sometimes dramatically. Split by site, and where possible hold out whole time
periods too. Record the site and capture date in the manifest so the split is reproducible.

### 5.8 Evaluation — PROPOSED (D-C11)

The system must be evaluable **without ever claiming that model confidence equals construction
completion.** Evaluate each layer against its own ground truth.

| Layer | Measures | Against | Metrics |
|---|---|---|---|
| **1. Detection** | Can it find elements? | Held-out element annotations | mAP@50, mAP@50-95, per-class P/R |
| **2. Stage estimation** | Does the rubric match expert judgement? | Expert stage-completion GT | MAE / RMSE in percentage points, per stage; ordinal confusion matrix |
| **3. Overall progress** | Is the headline figure right? | Expert overall estimate | MAE; **monotonicity over time** (needs no GT) |
| **4. System behaviour** | Does it behave sanely in the field? | Its own history | Spurious-regression rate; approval-gate timing; performance under rain/low-light/occlusion |

Three things that make this defensible rather than merely numeric:

**Establish the human noise floor.** Have two or more people independently label stage
completion on the same sample and report inter-rater agreement. If experts disagree by ±8
percentage points on "is the foundation complete", the system cannot be faulted for error below
that — and you can say so with evidence. Without this number, any error looks like failure.

**Present the rubric as a definition, not a prediction.** Progress is *defined* by the stated
indicator table. Evaluation then asks how closely the system's *measurement* matches an
expert's measurement of that same defined quantity. This sidesteps the unanswerable question
"what is the true percentage?" entirely — there is no natural ground truth for "62% built", and
pretending otherwise is the weakest point of any progress-estimation claim.

**Ablate the rubric.** Report progress accuracy with indicators removed one at a time. This
demonstrates the weights carry information and are not arbitrary — the obvious challenge to any
hand-designed rubric.

**Confidence is reported only as a detection-quality metric.** It never appears as, or inside,
a progress figure.

---

## 6. Access Control

Two distinct concepts, never interchangeable:

- **`User.account_role`** — job title from registration. Profile metadata. **Never read for
  an authorization decision.**
- **`ProjectMember.role`** — per-project permission level. The only input to permission checks.

The matrix lives in [PRODUCT_SPEC.md §1.B.6](PRODUCT_SPEC.md) and is implemented **once** in
`core/permissions.py`. Routes call it; routes never re-derive it.

```python
def can_view_project(project, user):        # visitors pass user=None
    return project.is_public or is_member(project, user)

def can_view_profile(profile, viewer):
    return profile.is_public or (viewer is not None and viewer.id == profile.id)
```

Visibility filtering for *lists* happens in repositories, not routes (§1, rule 5).

**Public/private are two independent axes** — project visibility and profile visibility do
not constrain each other. A public project owned by a private account still appears
publicly; only the handler's name stops being a link. 🔓 *(D-A5)*

---

## 7. Storage

| Data | Location | Notes |
|---|---|---|
| Images | Filesystem under `UPLOAD_DIR`, content-addressed | 🔓 *(D-E1)* object storage only if deployment demands it |
| Thumbnails | Generated on upload | The public feed shows many images at once; serving full-size JPEGs to a grid is the first thing that will feel slow |
| Assets (blueprints/renders) | `ASSET_UPLOAD_DIR`, separate from images | Different size limits, different extensions, must never enter the AI pipeline |
| Checkpoints | `models/`, git-ignored | Immutable once registered |
| Reports | Not stored — streamed | §3.1 |

Path traversal: a client-supplied filename must never become a storage path. Derive the
stored path from the content hash and keep the original name as metadata only.

---

## 8. Configuration

All tunables come from environment variables via a Pydantic `Settings` object
(see `.env.example`). Stage weights, status thresholds, and confidence thresholds are
config, **not literals in code** — they will be tuned during evaluation, and a thesis needs
those values stated in one auditable place.

Settings are validated at startup. A missing or malformed value fails the process, never a
request.

---

## 9. Known Contradictions in the Current Repository

Recorded here because they are architectural facts, not opinions. Full detail in
[ROADMAP.md §2](ROADMAP.md).

- `docker-compose.yml` builds `Dockerfile.backend` and `Dockerfile.dashboard` — **neither
  file exists**; it also mounts `./dataset`, which does not exist. `docker-compose up`
  cannot succeed.
- `package.json` sits at the repository **root**, but README and CLAUDE.md both instruct
  `cd dashboard && npm run dev`. There is no `dashboard/package.json`.
- `backend/requirements.txt` contains **no AI dependencies at all** — no `torch`,
  `torchvision`, or `ultralytics` — despite the AI pipeline being central.
- `backend/alembic/versions/` exists with **no `alembic.ini` and no `env.py`**; migrations
  cannot run.
- The repository is **not under version control**.
