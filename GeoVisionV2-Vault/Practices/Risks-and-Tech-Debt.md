---
type: risk-register
updated: 2026-08-10
canonical: documentation/ROADMAP.md §2
---

# Risks and Technical Debt

> **Canonical:** `documentation/ROADMAP.md` §2 holds the verified defect list. This note adds
> risk framing and priority.

---

## Scaffold debt — ✅ CLEARED by M0

All five original defects are fixed: git initialised, both Dockerfiles written, frontend build
chain relocated and completed, dependencies corrected, Alembic wired. Detail and the smaller
items found along the way are in [[Repository-State]].

## Open debt after M0

| # | Item | Impact |
|---|---|---|
| 1 | ⚠️ **Docker never built.** Compose parses and both Dockerfiles resolve, but Docker was unavailable in the M0 environment | `docker compose up --build` is documented but **unproven**. Verify before relying on it — and before it appears in a demo |
| 2 | **AI dependencies declared but never installed.** `requirements-ai.txt` uses version *ranges*, not pins, because they could not be resolved and tested here | Freeze with `pip freeze` once the pipeline runs — a thesis needs reproducible results |
| 3 | **LICENSE holder unconfirmed.** MIT, copyright "Jan Raphael Macabulos" — chosen as a default because README referenced a LICENSE that did not exist | Confirm the name, and check whether the university has an IP policy that overrides the choice |
| 4 | **`.env` is untracked and hand-copied.** Nothing verifies it stays in step with `.env.example` | A missing key surfaces as a startup failure rather than a clear message |
| 5 | **No CI.** Tests, type-check, and lint all pass locally but nothing enforces that | Regressions land silently |

---

## Design gaps — specified nowhere

| Gap | Risk | Needed by |
|---|---|---|
| **Image serving endpoint** | Nothing fetches image files, yet the dashboard and public feed both display them. Private-project image access control is **entirely undefined** — a likely leak path | **M3** |
| **Timezone handling** | A device in Asia/Manila and a UTC server disagree about which *day* an evening capture belongs to. Corrupts daily timelines and reports | M3 |
| **Password reset** | Registration and login specified; account recovery is not | M2 |
| **Pagination** | Feed and history imply it; no strategy defined | M3 |

---

## Project risks

### Schedule

**Annotation is the dominant risk.** Detection is now a required deliverable (D-C3), and
bounding-box labelling across ~a dozen element classes costs *minutes* per image against
*seconds* for whole-image stage labels. It can consume the remaining schedule.

⚠️ **Compounded by D-B2 being unresolved.** If a terminal `Complete` class is needed,
annotation already done may need revisiting. This is why D-B2 is the highest-urgency open item
— see [[Open-Questions]].

**Mitigation already in the plan:** AI (M4) precedes devices (M5), and manual upload (M3)
precedes both, so the pipeline can be built and tested against real images without hardware.

### Hardware

Field failures the backend must survive: dead batteries, no WiFi for days, **SD card full**
(D-D5, unresolved), clock drift and loss on battery change, GPS with no fix, stolen or moved
cameras. Each is handled in [[Device-Architecture]]; none can be automated in tests.

### Academic

- **The progress formula must be defensible.** The current one is not — see
  [[AI-Architecture]]. This is the single most attackable claim in the system.
- **Historical reproducibility.** If retraining rewrites predictions, every previously reported
  figure becomes unverifiable. Prevented by D-C5 — but only if `model_id` is mandatory *from
  the first row*.
- **Provenance of design choices.** `PRODUCT_SPEC.md` and `CLAUDE.md` were written by Claude
  from the user's brief and interleave requirements with proposals. The user should be able to
  say which choices are theirs. Tracked as C-1 in [[Open-Questions]].

### Security and privacy

- **Public GPS precision** (D-F4, unresolved) — exact coordinates + stage photos + capture
  schedule together form a targeting profile for an unattended site.
- **The public surface** is reachable by anyone; a serializer mistake leaks real data. M6
  includes a dedicated leak audit asserting on serialized payloads.
- **Device tokens** are long-lived credentials. Store hashes only; never in a query string
  (D-D1).

---

## Debt to avoid creating

Cheap now, expensive later. Each has already been identified:

- **`ProjectMember` at M1**, not M7 — every permission check reads it; retrofitting means
  rewriting every query.
- **`archived_at` at M1** — retrofitting soft-delete across existing queries is far more
  expensive than including the column from the start.
- **`Prediction.model_id` mandatory from the first row** — retrofitting leaves unattributable
  predictions.
- **Tabbed project page layout from the start** — the page carries eight concerns;
  retrofitting navigation onto a monolith is expensive.
- **`firmware/` created at M0** so hardware work is never done outside the repo.

---

## Related

[[Repository-State]] · [[Open-Questions]] · [[Roadmap]] · [[Testing-Strategy]] ·
[[Development-Rules]]
