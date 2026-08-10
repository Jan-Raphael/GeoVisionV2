---
type: log
updated: 2026-08-10
---

# Development Log

Append-only record of what changed and why. **Newest first.**

> **Claude Code: add an entry at the end of every working session.** This is the only record
> of *why* things are the way they are — the repository has no git history to fall back on.
>
> Record what changed, what was decided, and what was deliberately left alone. Do not
> retroactively edit past entries; append corrections instead.

---

## Provenance note

The repository is **not under version control**, so there is no commit history. This log
begins at the first documented session. **The origin of the original scaffold is unknown** —
the empty directory tree, `.env.example`, `package.json`, `docker-compose.yml`,
`requirements.txt`, and `.gitignore` predate this log. Nothing about their history should be
assumed or invented.

---

## 2026-08-10 · Session 7 — M0 implemented

**First code in the repository.** Repo initialised and connected to
`github.com/Jan-Raphael/GeoVisionV2` (confirmed empty beforehand — nothing was overwritten).
Four commits: baseline, backend, frontend, Docker/docs.

**Built:** `Settings` with startup validation · async engine + session factory · FastAPI app
with lifespan, CORS, typed errors, `/health` · Alembic wired to `Settings` with an empty
baseline revision · `Base` with an explicit constraint naming convention · test harness
(in-memory DB via StaticPool, credential-free client) · relocated and completed the frontend
build chain · both Dockerfiles · `documentation/SETUP.md`.

**Verified:** 25 tests pass · `alembic upgrade head` · `/health`, `/docs`, `/openapi.json` all
200 · CORS from `localhost:5173` · `type-check`, `lint`, `build` all exit 0 · dev server serves
and the `@/` alias resolves.

⚠️ **NOT verified: Docker.** Unavailable in this environment. Compose parses and both
Dockerfiles resolve, but no image was built. Marked UNVERIFIED in SETUP.md and
[[Risks-and-Tech-Debt]] rather than presented as working.

**Bugs found and fixed during implementation, none previously recorded:**

- **Relative SQLite paths resolve against the cwd**, so `uvicorn` from `backend/` and `alembic`
  from the repo root would have silently used *different database files*. Now anchored to the
  repo root inside `Settings` — a data-loss-shaped bug that would have been baffling to debug.
- **`email-validator==2.1.0` is yanked upstream** → 2.2.0.
- **`.gitignore` ignored `lib/` and `dist/` at any depth**, which would have swallowed a future
  `dashboard/src/lib/`.
- **No `.gitattributes`** — CRLF line endings would have broken scripts inside Linux containers.
- **`tsconfig.node.json` cannot set both `composite` and `noEmit`** (TS6310) — caught by
  type-check, which is exactly why it runs.
- **The production secret-key check missed the `.env.example` placeholder**, since it only
  matched the `config.py` default. Now catches every shipped placeholder plus short keys.

**Judgement calls worth flagging:** AI deps split into `requirements-ai.txt` (the roadmap left
this open) so the API installs without ~2 GB of torch. `App.tsx` is a status shell that pings
`/health` rather than a blank page — it proves both halves talk, which is what DoD item 4
actually means. MIT LICENSE added with an assumed copyright holder; **confirm it**.

**Next: M1 — blocked** on D-A2, D-A3, D-A7.

---

## 2026-08-10 · Session 6 — Annotation spec drafted

Drafted `documentation/ANNOTATION_SPEC.md` (**PROPOSED**) to unblock D-C10, which is holding up
annotation already in progress. 15 core classes — 6 polygon, 9 box — with per-class rationale,
confusion risks, 10 labelling rules, the two image-level label passes, budget estimates, and a
calibration procedure. 7 further classes listed as deferred extensions.

**Training-format constraint found while drafting, previously unrecorded:** YOLOv8-seg requires
segmentation labels for *every* instance, so a single model **cannot** train on mixed
box/polygon annotations. Resolution: **store boxes as 4-point rectangular polygons** — a box is
a valid polygon, a polygon is not derivable from a box. One model trains on all classes, masks
are ignored for discrete classes, and the single-detector architecture (D-C1) survives. Had this
surfaced after annotation, it would have forced either two models or re-labelling everything as
polygons.

Design calls worth recording: classes must be persistent *states*, not *events* (a three-hour
concrete pour will never appear in a once-daily capture); the wall family
(`masonry → plaster → paint`) are three states of one surface and must never overlap on a
region; polygon effort is concentrated on the six classes where coverage actually drives a stage
score.

**Not done:** no code. M0 still not started — next up, pending the go-ahead.

---

## 2026-08-10 · Session 5 — AI pipeline inverted to detection-first

**User clarified the intended AI architecture (D-B10, USER REQUIREMENT):**

```
image → preprocessing → YOLOv8 → element evidence → aggregation
      → per-stage progress → overall progress → manual approval
```

YOLOv8 becomes the **primary** perception layer. Progress derives from **aggregated element
evidence** through a deterministic rubric, not from classification. **Stages are independent
and may overlap** (Foundation 11/20 while Structural 5/20) — they are no longer a sequence with
one current position. ResNet18 must have a defined role or be dropped.

**D-B2 superseded, not answered.** The clarified pipeline removes its premise. Confidence is now
only an *admission threshold* for whether a detection counts as evidence, and independent
per-stage scores make `Finishing = 20/20` directly expressible — so the 60%-saturation problem
and the proposed terminal `Complete` class both dissolve. **No terminal class is to be
labelled.** This is the second time a proposal made on the user's behalf has been withdrawn in
favour of their own design; both were recorded as proposals precisely so this could happen
cleanly.

**Seven new decisions recorded** (six needing a ruling): D-B8 stage naming (Framing vs.
Structural), D-B9 the evidence rubric, D-C9 ResNet18's role, D-C10 annotation schema, D-C11
evaluation methodology, D-C12 3D reference (proposed: defer, use an expected-quantities form
instead), D-E5 deployment reachability. Open decisions: 7 → **12**. Total: 36 → **44**.

**Analysis added, not previously recorded anywhere:**
- **Boxes measure extent badly.** A box round a sloped roof includes background, so coverage is
  overestimated and varies with viewing angle. Hybrid annotation proposed — polygons for
  continuous elements, boxes for discrete ones.
- **Transient elements invert.** Formwork and scaffolding appear *during* a stage and are removed
  when it finishes; a presence-only rubric would score a finished foundation lower than an
  in-progress one.
- **Unobserved ≠ 0%.** Scoring an unseen stage zero reports a hidden completed roof as not
  started.
- **The rubric must be versioned like a model** — it, not the network, determines the reported
  percentage.
- **Split train/test by site, never randomly** — consecutive-day frames are near-duplicates and a
  random split inflates every metric.
- **There is no natural ground truth for "62% built."** Recommended framing: the rubric is a
  *definition*; evaluation measures agreement with expert judgement, bounded by inter-rater
  agreement as the noise floor.

**Canonical docs updated:** `ARCHITECTURE.md` §5 rewritten (§5.1–5.8, adding evaluation and
annotation requirements) and the `Prediction` schema replaced — the single `stage` string is
removed in favour of independent `stage_scores`, `stage_observability`, `element_evidence`,
`rubric_version`, `preprocess_params`. `DECISIONS.md`, `PRODUCT_SPEC.md`, `CLAUDE.md`,
`.env.example` all updated. **Stage name left as `Framing` in config pending D-B8** — flagged,
not silently changed.

**Not done:** no code. M0 not started. Awaiting rulings.

---

## 2026-08-10 · Session 4 — Decisions ruled; vault established

**User rulings recorded:**

- **D-C3 → RESOLVED (USER REQUIREMENT).** Object detection **is** in scope for v2 — part of
  the stated research contribution, not optional.
- **D-D7 → RESOLVED (DECIDED).** **WebSocket** for the device upload leg, per supervisor
  guidance, so the camera can cycle wake–capture–upload–deep-sleep unattended.
- **D-B2 → still open.** Dataset annotation is ongoing; the progress-formula and terminal-class
  question is deferred. Now flagged as the **highest-urgency** open item because it gates the
  annotation schema.

**Canonical documentation updated** to match:
- `DECISIONS.md` — D-C3 and D-D7 rewritten as resolved with rationale; a Resolved index added;
  D-B2 updated (option E is now viable since a detector is in scope; urgency raised).
- `ARCHITECTURE.md` — §4.1 transport table now records WebSocket for both legs, with the
  bidirectional config-push requirement; §5.2 diagram marks the detector REQUIRED; §5.4
  rewritten from "not on the critical path" to the resolved scope, with annotation on the
  critical path.
- `CLAUDE.md` — device-protocol banner changed from UNDER REVIEW to DECIDED, adding two
  required protocol features (first-frame auth; server pushes schedule + clock on connect).
- `ROADMAP.md` — `ultralytics` added to M0 dependencies; detection reprioritised P3 → P1;
  M9 rescoped to detector *integration*; annotation noted as running outside the sequence.

**Recorded but not acted on.** The supervisor's supporting claim that "REST API won't work for
automatic upload" is **not technically accurate** — an unattended HTTP POST on wake is the
standard ESP32-CAM pattern, and "automatic" is a property of the firmware's sleep cycle, not
the transport. The decision itself stands and is sound; better justifications were recorded in
D-D7 (bidirectional schedule/clock push, TLS-handshake savings on backlog replay, heartbeat
liveness) so the choice rests on claims that survive scrutiny.

**Vault established.** `GeoVisionV2-Vault/` populated with 21 notes. Obsidian's stock
`Welcome.md` was deleted — it was the unmodified default placeholder ("delete this note and
make the vault your own") and contained a dangling sample wikilink that would have polluted
the link graph.

**Not done:** no application code. M0 not started.

---

## 2026-08-10 · Session 3 — Decisions refined into proposals

`DECISIONS.md` rewritten as a proposal register: all 36 entries given a 6-part structure
(problem / options / recommendation / thesis fit / what changes / finalize-before-
implementation) and exactly one provenance label.

**Significant finding — corrected an earlier recommendation.** Beyond the known
confidence-vs-completion problem, a **4-class classifier can never reach 80%**: its strongest
statement is "this is Finishing", and no class means "Finishing is done". The AI therefore
saturates at 60%, and the 80% hand-off that triggers owner inspection could never fire.
Proposed fix: a fifth *terminal* output (`Complete`) preserving four stages at 20% each, with
progress as the expected count of completed stages. Recorded as D-B2.
*(Correction, Session 5: D-B2 was never ruled on — it was **superseded** by the detection-first
pipeline, and the terminal-class proposal is withdrawn.)*

`ARCHITECTURE.md` gained §5.3 (progress semantics) and schema fields implied by the refined
proposals — `received_at`, `gps_valid`, `archived_at`, approval-override fields, the semantic
dedupe key, and the full probability vector in `raw_output`.

**Not done:** no code.

---

## 2026-08-10 · Session 2 — Repository analysis

Full recursive inspection. Established that **the repository contains zero source code** and
that all 28 code directories are empty — nothing from V1 carried over.

Created the three canonical analysis documents: `ARCHITECTURE.md` (technical design),
`DECISIONS.md` (36 open decisions), `ROADMAP.md` (state, gap analysis, milestones M0–M9).
Minimal edits to `CLAUDE.md`, `README.md`, `PROJECT_SCAFFOLD.md` — doc map, status banners,
broken-link fixes.

**Five config defects found:** Docker references nonexistent Dockerfiles; `package.json` is in
the wrong directory; the AI stack has no declared dependencies; Alembic has no config; the
project is not under version control. All assigned to M0.

**Not done:** no code.

---

## 2026-08-10 · Session 1 — Product requirements captured

User supplied the full product brief. `CLAUDE.md` was rewritten to carry the expanded
architecture, and `documentation/PRODUCT_SPEC.md` was created to hold the functional spec with
section numbers mirroring the brief for traceability. `README.md`, `PROJECT_SCAFFOLD.md`, and
`.env.example` updated for consistency.

**Key change:** the stage taxonomy moved from 5 stages (including "Walls") to **4**
(Foundation, Framing, Roofing, Finishing), matching the user's 20% × 4 = 80% requirement. This
changes the classifier head and makes any 5-class checkpoint incompatible.

⚠️ **Provenance caveat.** `PRODUCT_SPEC.md` and the current `CLAUDE.md` were *written by
Claude* from the user's brief. They interleave stated requirements with proposals made on the
user's behalf. Items proposed, not requested: the confidence-scaled progress formula, the
monotonic clamp, status precedence, the offline/inactive distinction, camera weighting, and
`ws_public`. All are now tracked in `DECISIONS.md` so they can be ratified or rejected
individually. See [[Status-Vocabulary]].

**Not done:** no code.

---

## Related

[[Current-Context]] · [[Repository-State]] · [[Decision-Index]] · [[Roadmap]]
