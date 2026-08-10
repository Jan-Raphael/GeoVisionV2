---
type: architecture
updated: 2026-08-10
canonical: documentation/ARCHITECTURE.md §3
status: DOCUMENTED ONLY — no models, no migrations
---

# Database Architecture

> **Canonical:** `documentation/ARCHITECTURE.md` §3 owns the full schema.
> **Status: DOCUMENTED ONLY.** `backend/app/models/` is empty; Alembic cannot run (no
> `alembic.ini`, no `env.py`).

---

## Seven tables — and only seven

The requirements suggest many entities. Most are **not needed**. Creating a table for
something derivable is the cheapest way to introduce a consistency bug: two sources of truth
that silently drift.

| Entity | Verdict | Milestone |
|---|---|---|
| **User** | ✅ Required | M1 |
| **Project** | ✅ Required | M2 |
| **ProjectMember** | ✅ Required — **at M1**, even though the UI lands at M7, because *every* permission check reads it. Retrofitting means rewriting every query. | M1 |
| **Device** | ✅ Required | M5 |
| **Image** | ✅ Required | M3 |
| **Prediction** | ✅ Required | M4 |
| **AIModel** | ✅ Required — **from the first prediction**, not later | M4 |

**M1 core = 3 tables.** Full system = 7. That leanness is deliberate and defensible.

---

## Deliberately NOT tables

| Considered | Verdict | Why |
|---|---|---|
| **StageProgress** | ❌ **Derive** | Fully computable from prediction history (`max` per stage). A table would be a cache that can disagree with its source. |
| **ProjectStatus** | ❌ **Compute on read** | A pure function of deadline, progress, and device timestamps. Storing it needs a scheduler to keep it fresh; computing it cannot go stale. |
| **ConstructionStage** | ❌ **Config list** | An ordered list in `.env` satisfies "future expansion of stages" (D-B7). |
| **Notification** | ⏸️ **Deferred — probably never** | The only required notification ("you reached 80%, go inspect") is a *computed state* — `progress >= 80 AND approved_at IS NULL` — not an event needing a log. |
| **Report** | ❌ **Do not store** | Generate on demand and stream. The underlying data is already persisted; storing PDFs adds a lifecycle problem for no benefit. |
| **DatasetVersion** | ❌ **File manifest** | Keeps datasets versionable outside the app database. |

Deferred to their milestones: `ProjectAsset` (M8), `DelayRemark` (M7), `ContactMessage` (M6).

---

## Schema choices that are easy to get wrong

**`Project.owner_id` is a column, not a `ProjectMember` row with `role='owner'`.**
Exactly one owner then becomes a *structural* guarantee rather than something application code
has to police.

**`Image.content_hash` with `UNIQUE (project_id, content_hash)`.** A device that loses the
acknowledgement will retry the same file. Without this, every dropped ack becomes a duplicate
image, a duplicate prediction, and a corrupted progress average. A second **semantic** key
`(device_id, captured_at, photo_number)` catches a device re-sending after a restart (D-D2).

> Note there are **two** kinds of duplicate. A content hash catches an *exact retry*. It does
> **not** catch a *near-duplicate* — the same scene captured twice differs byte-wise, since
> sensor noise alone guarantees it. Near-duplicates are not necessarily errors.

**`Prediction` has no single `stage` column** (revised, D-B10). One string cannot express
overlapping stages — `Foundation 11/20` while `Structural 5/20`. Instead:

```
element_evidence     JSON   per-class counts + coverage fractions + confidences
stage_scores         JSON   {"Foundation": 11.0, ...} four INDEPENDENT 0–20 scores
stage_observability  JSON   {"Foundation": 1.0, ...} 0–1; unobserved != zero
overall_progress     FLOAT  sum of stage_scores, capped at 80
rubric_version       STRING which rubric produced these scores
preprocess_params    JSON   transforms applied — required for reproducibility
```

Any "current stage" label is **derived for display only** and must be marked as such.

**Class and stage names, never indices.** Retraining reorders or extends class lists; stored
indices then silently change meaning and every historical prediction becomes wrong.
**Non-negotiable.**

**`element_evidence` is stored, not just the scores.** Rubric weights *will* change during
evaluation; storing evidence means progress can be recomputed without re-running inference.

**`rubric_version` is as load-bearing as `model_id`.** Under the detection-first pipeline the
rubric — not the network — determines the reported percentage, so changing a weight changes
every figure the system has produced.

**`Prediction.model_id` is mandatory** from the first row. Retrofitting leaves unattributable
predictions.

**`Image` stores both `captured_at` (device-claimed) and `received_at` (server).** Ordering
uses `captured_at` so SD-buffered backlogs land correctly in history; `received_at` detects a
broken device clock (D-D4). Both **timezone-aware in UTC**, converted to `Asia/Manila` only
for display.

**`Project.archived_at` for soft archive** (D-A7, NEEDS USER DECISION). Add the column at M1
even if the UI comes later — retrofitting soft-delete across existing queries is far more
expensive than including it from the start.

---

## Conventions

- Always `Mapped[Type]` with `mapped_column()`. **Never bare `Column()`.**
- Enums in `models/enums.py`: `AccountRole`, `MembershipRole`, `ProjectStatus`, `CameraFace`,
  `AssetKind`, `RemarkType`.
- `UNIQUE (owner_id, code)` — project codes are unique **per owner**, not globally.
- Visibility filtering lives in repositories, never in routes.

---

## Two roles, never conflated

- **`User.account_role`** — job title from registration (engineer, manager, home owner).
  Profile metadata. **Never** read for an authorization decision.
- **`ProjectMember.role`** — per-project permission level. The **only** input to permission
  checks.

Conflating them is a textbook privilege-escalation flaw: anyone could self-assign "manager" at
registration.

---

## Related

[[Backend-Architecture]] · [[AI-Architecture]] · [[Data-Flows]] · [[Open-Questions]] ·
[[System-Architecture]]
