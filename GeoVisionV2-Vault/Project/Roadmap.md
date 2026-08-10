---
type: plan
updated: 2026-08-10
canonical: documentation/ROADMAP.md
---

# Roadmap

> **Canonical:** `documentation/ROADMAP.md` §4–5 owns milestone scope and Definitions of Done.
> This note is the map and the current position.

---

## Current position

**M0 — ✅ COMPLETE** (2026-08-10). 8 of 9 DoD items verified; Docker unverified.

**M1 — 🔴 BLOCKED** on D-A2, D-A3, D-A7. All three shape the database schema and are expensive
to retrofit. See [[Open-Questions]].

---

## Milestones

Each is a **vertical slice** — backend, API, and frontend together — so every milestone ends
with something demonstrable.

| # | Milestone | Size | Depends on | Blocked by |
|---|---|---|---|---|
| ~~**M0**~~ | ~~Foundation repair~~ ✅ **DONE** | S | — | — |
| **M1** | Identity and access | M | M0 ✅ | 🔴 D-A2, D-A3, D-A7 |
| M2 | Projects | M | M1 | D-F3, D-A5 |
| M3 | Images (manual upload) | M | M2 | image serving undesigned |
| M4 | AI and progress | L | M3 | **D-B2** |
| M5 | Devices and firmware | L | M4 | D-D5 |
| M6 | Public surface | M | M4 | **D-F4** |
| M7 | Collaboration, remarks, status | M | M5 | D-A2, D-A4 |
| M8 | Reports and assets | M | M7 | — |
| M9 | Detector integration, retraining, polish | L | M8 | — |

Open decisions: [[Open-Questions]].

---

## Why this order

Two sequencing choices are deliberate and should not be casually reordered:

**Manual image upload (M3) precedes devices (M5).** It exercises storage, metadata, dedupe,
and serving with **no hardware**, so the AI can be built and tested against real images before
an ESP32 exists. The device leg then becomes one more entry point into an already-proven
pipeline.

**AI (M4) precedes devices (M5).** The AI is the thesis's novel contribution and its largest
risk. Proving it early — against manually uploaded images — means hardware delays cannot
threaten the core result.

---

## M0 — complete

A developer can clone, run two commands, and get a working backend and frontend that talk to
each other. All five scaffold defects fixed ([[Repository-State]]).

**Verified:** `pip install` · `alembic upgrade head` · `uvicorn` serving `/health`, `/docs`,
`/openapi.json` (200) · CORS from `localhost:5173` · `pytest` (25 passed) · `npm install` ·
`type-check` / `lint` / `build` (exit 0) · Vite dev server with `@/` alias resolving.

⚠️ **`docker compose up --build` was NOT verified** — Docker is unavailable in the environment
where M0 was completed. Compose parses and both Dockerfiles resolve, but no image has been
built. Tracked in [[Risks-and-Tech-Debt]].

## M1 — next, but blocked

Identity and access: `User`, `ProjectMember`, auth service, permission matrix, register/login,
`/me` profile.

🔴 **Do not start.** D-A2 (permission matrix), D-A3 (ownership transfer / account deletion),
and D-A7 (delete vs. archive) each change the schema, and `ProjectMember` must land at M1
because every permission check reads it.

---

## Running outside the sequence

**Dataset annotation is active now** and is on the critical path — it does not wait for M9.
D-C3 confirmed object detection as a required deliverable, so bounding-box labelling proceeds
in parallel with every backend milestone. M9 is when the *trained* detector is integrated, not
when the data work begins.

⚠️ **D-B2 is unresolved and gates the annotation schema.** If the classifier needs a fifth
terminal `Complete` class, images of structurally complete exteriors must be labelled as such.
Deciding late means revisiting annotation already done. See [[Dataset-and-Model-Strategy]].

---

## Related

[[Current-Context]] · [[Repository-State]] · [[Open-Questions]] ·
[[Dataset-and-Model-Strategy]] · [[Testing-Strategy]] · [[Development-Log]]
