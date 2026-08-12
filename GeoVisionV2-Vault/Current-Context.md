---
type: session-bootstrap
updated: 2026-08-10
---

# Current Context

> **Claude Code: read this note first, every session.** It is the fastest complete picture of
> where GeoVisionV2 stands. Then read [[START-HERE]] for where everything else lives.

---

## What GeoVisionV2 is

A construction-site monitoring platform, built as an academic thesis prototype.

Solar/battery ESP32 cameras are left unattended at construction sites. They wake on a
schedule, photograph the site, geotag the image, buffer it to microSD, and upload it
automatically over WebSocket when WiFi is available. A backend runs the image through an AI
pipeline (stage classifier + object detector) which estimates construction progress. Owners
see progress, timelines, and reports on a dashboard; the public can browse projects the owner
has chosen to publish.

**V2 is a restart.** Nothing from GeoVision V1 carries over. Do not assume V1 files, models,
schemas, or APIs exist here.

---

## What is currently implemented

**Infrastructure only — no product features.** M0 is complete.

| Working | |
|---|---|
| Backend | FastAPI app, `Settings` with startup validation, async engine + session factory, typed errors, `/health`, `/docs` |
| Database | Alembic wired to `Settings`; baseline revision applies cleanly to SQLite |
| Frontend | Vite + React + TS + Tailwind build chain; dev server; `@/` alias; M0 status shell |
| Tests | 25 passing (`pytest`) |
| Repo | Under git, remote `github.com/Jan-Raphael/GeoVisionV2` |

**Not implemented:** every product feature. No models beyond `Base`, no routes beyond
`/health`, no auth, no projects, no AI, no firmware. `app.state.predictor` is `None` by design.

Do not infer that a feature exists because a folder or config key mentions it.
See [[Repository-State]].

---

## Active milestone

**M0 — COMPLETE** (2026-08-10). 8 of 9 DoD items verified; Docker unverified (unavailable in
this environment) — see [[Risks-and-Tech-Debt]].

**Next: M1 — Identity and access.** 🔴 **Blocked on D-A2 only.** D-A3 and D-A7 were ruled
2026-08-10; D-A2 (the permission matrix) remains open and is the schema's last blocker.

Unblocked work available now: none in the milestone sequence. The critical path runs through
**annotation** (blocked on D-C10) and the M1 decisions.

---

## What has been completed

Seven sessions, all 2026-08-10. See [[Development-Log]].

1. Product requirements transcribed into `documentation/PRODUCT_SPEC.md`
2. Full repository analysis; `ARCHITECTURE.md`, `DECISIONS.md`, `ROADMAP.md` created
3. All decisions written up as labelled proposals
4. D-C3 and D-D7 ruled; this vault established
5. AI pipeline inverted to detection-first (D-B10); D-B2 superseded
6. `ANNOTATION_SPEC.md` drafted (proposed)
7. **M0 implemented and verified**

---

## What remains

Everything. Milestones **M0 → M9**, summarised in [[Roadmap]].

Running in parallel and **outside** the milestone sequence: **dataset annotation is active
right now** and is on the critical path. It is currently **blocked on D-C10** (boxes vs.
polygons, final class list) — every day that is open risks annotation that must be redone.
See [[Dataset-and-Model-Strategy]].

**AI pipeline revised 2026-08-10 (D-B10):** detection-first. YOLOv8 is the primary perception
layer; progress comes from aggregated element evidence via a deterministic rubric, not from
classification. ResNet18 has **no assigned role** (D-C9). See [[AI-Architecture]].

---

## Architectural constraints that must not be violated

These cause the most expensive rework if missed. Full reasoning in `ARCHITECTURE.md`.

1. **The device never sends a project ID.** It presents a pairing token; the backend resolves
   the project. Otherwise any device could write into any project.
2. **The AI runtime never touches the database.** It takes an image path, returns a result
   object. Persistence is the caller's job.
3. **Repositories own visibility filtering** — never a hand-written `WHERE is_public` in a
   route. That is how private data leaks when someone adds an endpoint.
4. **Never return an ORM object from a route.** Always a Pydantic schema. ORM models carry
   `token_hash` and `hashed_password`.
5. **Commit the image before running inference.** Inference is the most failure-prone step; if
   it runs inside the upload transaction a model crash loses an image the device may have
   already deleted from its SD card.
6. **Predictions store class *names*, never indices.** Retraining reorders class lists and
   silently changes what an index means.
7. **Every prediction records its `model_id` AND `rubric_version`.** Under the detection-first
   pipeline the *rubric* determines the reported percentage, so it is as load-bearing as the
   network. Without both, no historical result is reproducible — fatal for a thesis.
8. **Detector confidence ADMITS evidence; it never scales progress.** A detection either counts
   or it does not. Progress comes from *how much* was found — counts and coverage.
9. **Stages are INDEPENDENT and overlap.** There is no single "current stage." `Unobserved` is
   not `0%` — scoring a hidden roof as zero reports a finished roof as not started.
10. **Account role ≠ project role.** `User.account_role` is profile metadata and must **never**
    drive an authorization decision. Only `ProjectMember.role` does.
11. **Project code parsing splits from the RIGHT.** The code itself contains an underscore
    (`NG_00`), so `split("_")[0]` is wrong. Use `stem.rsplit("_", 3)`.
12. **The AI can never complete a project.** 80% is a hard ceiling; the last 20% is a human
    inspection gate.
13. **Projects are archived, never deleted** (D-A7). Accounts are soft-deactivated; ownership
    transfers rather than cascading (D-A3). Nothing cascades from `User`.

---

## Unresolved decisions — 9 open

Do not implement anything that depends on these. Details in [[Open-Questions]].

| ID | Question | Needed by |
|---|---|---|
| **D-C10** | Boxes vs. polygons; final element class list | 🔥 **blocks annotation now** |
| **D-C9** | Does ResNet18 stay, and in what role? | **before annotation** |
| **D-C11** | Evaluation methodology and ground truth | **decide with D-C10** |
| **D-B9** | The stage evidence rubric (domain knowledge) | M4 |
| D-A2 | Exact permission matrix per project role | M1 |
| D-F3 | Which project fields are public | M2 |
| D-D5 | SD-card-full policy on the device | M5 |
| D-E5 | Deployment target / ESP32 reachability | M5 (lead time) |
| D-F4 | Public GPS coordinate precision | M6 |

**Resolved:** D-B10 (**detection-first evidence pipeline**, overlapping stages —
USER REQUIREMENT) · D-C3 (object detection **is** in scope — USER REQUIREMENT) ·
D-D7 (**WebSocket** for the device leg — DECIDED).
**Superseded:** D-B2 — dissolved by D-B10; **no terminal `Complete` class is needed.**

**Ruled 2026-08-10:** D-B8 (stage 2 is **Structural**) · D-A3 (soft-deactivate, transfer
ownership, no hard delete while owning) · D-A7 (**archive only, never delete**).

---

## Where the canonical documentation lives

The vault is a navigation and continuity layer. **`documentation/` is authoritative.** If the
vault and a canonical document disagree, the canonical document wins and the vault is wrong —
fix the vault.

| Canonical file | Authoritative for |
|---|---|
| `documentation/PRODUCT_SPEC.md` | What the product does — user-facing behaviour |
| `documentation/ARCHITECTURE.md` | Technical design — boundaries, data model, AI, storage |
| `documentation/DECISIONS.md` | All 44 decisions, their status and rationale |
| `documentation/ROADMAP.md` | Current state, gap analysis, milestones, M0 scope |
| `documentation/ANNOTATION_SPEC.md` | Dataset contract — classes, geometry, labelling rules *(PROPOSED, awaiting approval)* |
| `CLAUDE.md` | Implementation guide — API signatures, schema shapes, phases |
| `README.md` | Quick start (describes intent; commands do not work yet) |

---

## Inspect before making changes

Never edit from memory or from this vault alone.

**Always, before any code change:**
1. `documentation/ROADMAP.md` — is this milestone's turn? Is the work already scoped?
2. `documentation/DECISIONS.md` — is anything here still **NEEDS USER DECISION**? Stop if so.
3. `documentation/ARCHITECTURE.md` — the settled design for the area being touched.
4. `CLAUDE.md` — exact API signatures and schema shapes.

**Also, depending on area:**

| Touching | Read first |
|---|---|
| Dependencies | `backend/requirements.txt`, `package.json` |
| Config / env | `.env.example` |
| Containers | `docker-compose.yml` (broken — see [[Risks-and-Tech-Debt]]) |
| Anything user-facing | `documentation/PRODUCT_SPEC.md` |

**Verify the file's real contents.** The repository contains several claims that are not true
of the code — Docker references Dockerfiles that do not exist, `package.json` is in the wrong
directory, Alembic has no config. See [[Risks-and-Tech-Debt]].

---

## Working rules

Full list in [[Development-Rules]]. The three most often broken:

- **Inspect before modifying.** Never assume a file's contents from its name.
- **Never mark something complete unless it is implemented *and* tested.** Status labels are
  defined in [[Status-Vocabulary]] and are not aspirational.
- **A PROPOSED decision is not a requirement.** Do not implement a proposal as though it were
  settled, and never silently promote one to DECIDED.

---

## Related

[[START-HERE]] · [[Repository-State]] · [[Roadmap]] · [[Open-Questions]] ·
[[Development-Rules]] · [[Status-Vocabulary]]
