---
type: risk-register
updated: 2026-08-10
canonical: documentation/ROADMAP.md §2
---

# Risks and Technical Debt

> **Canonical:** `documentation/ROADMAP.md` §2 holds the verified defect list. This note adds
> risk framing and priority.

---

## Debt inherited from the scaffold — all fail on first use

Present in the repository right now. All are M0's job.

| # | Defect | Impact |
|---|---|---|
| 1 | **No version control.** Not a git repository, despite a populated `.gitignore` | **Highest risk on this page.** No recovery from any mistake, on a project with hardware work and model retraining ahead |
| 2 | **Docker cannot start.** `docker-compose.yml` builds `Dockerfile.backend` and `Dockerfile.dashboard`; **neither exists.** Also mounts a nonexistent `./dataset` | The documented `docker-compose up` fails immediately |
| 3 | **Frontend cannot build.** `package.json` is at the repo root but docs say `cd dashboard`. No `vite.config.ts`, `tsconfig.json`, or `index.html` | No frontend work is possible |
| 4 | **AI stack has no dependencies.** No `torch`, `torchvision`, or `ultralytics` — plus `reportlab`, `qrcode`, `email-validator` missing | The central contribution has zero declared deps |
| 5 | **Alembic cannot run.** `alembic/versions/` exists with no `alembic.ini`, no `env.py` | `alembic upgrade head` (a documented deploy step) fails |

Smaller items: `.gitignore` ignores `lib/` at any depth, which would silently swallow a future
`dashboard/src/lib/`. `passlib==1.7.4` with `bcrypt>=4.1` is a known incompatibility — pin
`bcrypt<4.1`. `models/`, `dataset/`, `outputs/` are referenced by config and `.gitignore` but
do not exist. `README.md` references a `LICENSE` file that does not exist.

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
