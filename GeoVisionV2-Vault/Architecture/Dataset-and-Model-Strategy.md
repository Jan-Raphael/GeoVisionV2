---
type: architecture
updated: 2026-08-10
canonical: documentation/ARCHITECTURE.md §5.5-5.6
status: ACTIVE — annotation in progress; no dataset or model in the repository
---

# Dataset and Model Strategy

> **Canonical:** `documentation/ARCHITECTURE.md` §5.5–5.6, `DECISIONS.md` D-C4/C5/C6.
> **Status:** annotation is **actively underway** (user-reported, 2026-08-10). No dataset,
> manifest, or checkpoint exists in the repository yet.

---

## ⚠️ Annotation is on the critical path

D-C3 confirmed object detection as a required deliverable, and D-B10 made it the **primary**
perception layer. Annotation runs **in parallel with every backend milestone** — it does not
wait for M9. M9 is when the *trained* detector is integrated, not when the data work starts.

### Three distinct labelling tasks

| # | Task | Unit | Cost | Feeds |
|---|---|---|---|---|
| 1 | **Element annotation** — boxes or polygons per class | per object | **minutes/image** | YOLOv8 |
| 2 | **Stage-completion ground truth** — expert per-stage completion | per image/visit | ~1 min | **Rubric calibration + evaluation** |
| 3 | **Frame validity** — usable / dark / blurred / occluded / wrong-view | per image | seconds | ResNet18 gate, *if* adopted (D-C9) |

> **Task 2 is the one most likely to be forgotten, and nothing can be validated without it.**
> Element annotation teaches the detector to find rebar. It says nothing about whether "rebar
> covering 40% of the frame" means foundation is 55% done. That mapping is the rubric — and
> without independent stage-completion labels its weights are guesses and its output cannot be
> evaluated at all.

**Written labelling guidelines matter more than the model choice.** Inconsistent boxes across a
dozen classes is the usual failure mode and is expensive to discover late.

---

## 📄 A draft annotation spec now exists

**`documentation/ANNOTATION_SPEC.md` — PROPOSED, awaiting approval.** 15 core classes
(6 polygon / 9 box), per-class rationale and confusion risks, 10 labelling rules, the two
image-level label passes, budget estimates, and a calibration procedure.

⚠️ **Training-format constraint it resolves:** YOLOv8-seg needs segmentation labels for *every*
instance — one model cannot train on mixed box/polygon data. Fix: **store boxes as 4-point
rectangular polygons.** A box is a valid polygon; a polygon is not derivable from a box. One
model, hybrid effort, single-detector architecture intact.

---

## 🔥 Open decisions blocking annotation right now

**D-C10 — boxes or polygons, and the final class list.** Both must be fixed *before* mass
labelling; changing either invalidates completed work. **Draft ready for approval** (above).

- **Coverage fraction** is the evidence type that distinguishes "a wall exists" from "the walls
  are 70% up" — the project's core claim. An axis-aligned **box measures extent badly**: a box
  round a sloped roof includes large background regions, so coverage is overestimated and varies
  with viewing angle. **Segmentation** measures it properly.
- **Recommended: hybrid** — polygons for *continuous* elements (slab, walls, roof sheeting,
  rebar mat, formwork), boxes for *discrete* ones (columns, windows, doors, workers, equipment).
  Spend the expensive annotation only where extent actually matters.
- This requires declaring each class `discrete | continuous` **before** annotating — which is
  also exactly what the aggregation layer needs.

**D-B8 — is stage 2 called "Framing" or "Structural"?** Stage names are stored as strings, so
renaming after data exists means a migration or two names for one concept. Free now; costly
later. Affects task 2 labelling.

**D-C9 — does ResNet18 stay?** Determines whether task 3 exists at all.

**D-C11 — evaluation methodology.** Determines whether task 2 must run in parallel with task 1.
Retrofitting expert labels months later, once sites have moved on, may be impossible.

All in [[Open-Questions]].

---

## Splitting rule — PROPOSED, easy to get wrong

**Split train/test by SITE, never randomly.** Images from one site on consecutive days are
near-duplicates; a random split puts near-identical frames in both train and test and inflates
every metric, sometimes dramatically. Split by site, and hold out whole time periods where
possible. Record site and capture date in the manifest so the split is reproducible.

---

## Dataset versioning — PROPOSED (D-C4)

A manifest per version. No data platform, no DVC — overkill for a prototype.

```
dataset/
  v1/manifest.json     # {version, created_at, class_names, splits, per-file hashes}
  images/              # content-addressed, NEVER renamed
```

`AIModel.trained_on` references a manifest version, closing the loop from a production
prediction back to the exact data that produced its model. Adding a class creates a **new
version** rather than mutating the old one.

This is what lets you write *"results in §5.2 were produced by model v2 trained on dataset v3"*
and have it stay true.

---

## Model registry and historical predictions — PROPOSED (D-C5)

The hardest requirement here is not accuracy — it is that **retraining must not rewrite
history.**

1. **Every `Prediction` records `model_id`.** No exceptions. Without it, no past result is
   reproducible or explainable — fatal for a thesis.
2. **Predictions store class *names*, never indices.** When a model is retrained with a
   reordered or extended class list, stored indices silently change meaning and every
   historical prediction becomes wrong. Names survive. **Non-negotiable.**
3. **Retraining never mutates existing rows.** A new model produces new predictions going
   forward; old rows stay attributed to the model that made them.
4. **Promotion is explicit:** register inactive → evaluate on a held-out set → flip
   `is_active`. **Never overwrite a checkpoint file in place** — a silently swapped file makes
   every past result unreproducible.
5. **Re-analysis is a user action, not a migration.** "Re-run with model v3" creates *new*
   rows beside the old ones.
6. **A checkpoint whose output dimension disagrees with its declared `class_names` fails
   loudly at load.** A silently mispredicting model is far worse than a dead one.

`AIModel` carries: `name`, `task`, `version`, `checkpoint_path`, `class_names`, `num_classes`,
`confidence_threshold`, `trained_on`, `metrics`, `is_active`.

---

## Retraining and promotion — PROPOSED (D-C6)

**Training is an offline script and never runs inside the API process.** The API only loads
checkpoints. Promotion is a deliberate two-step (register inactive → evaluate → activate); a
restart to load the new checkpoint is acceptable for a prototype.

Rejected: replacing the checkpoint file in place (makes results unreproducible — the same
filename means different things over time) and hot-swapping without restart (concurrency
complexity a prototype cannot justify).

`ai/training/` exists and is empty.

---

## Stage taxonomy

**USER REQUIREMENT:** 4 stages, 20% each, **independent and overlapping**.

🔓 **Naming unresolved (D-B8):** the clarified pipeline says **Foundation, Structural, Roofing,
Finishing**; `.env.example` and older documents say **Framing**. Not yet applied — confirm
before stage-completion labelling.

⚠️ **No terminal class is needed.** An earlier proposal (D-B2) added a fifth `Complete` output
to escape a 60% ceiling. Under independent per-stage scores, `Finishing = 20/20` expresses
completion directly. **That proposal is withdrawn — do not label a `Complete` class.**

⚠️ **Migration note:** an even earlier spec used 5 stages including "Walls". It is now 4.

Stages stay a **config list, not a database table** (D-B7, PROPOSED). Because predictions store
stage names, promoting to a per-project-type `StageSet` table stays possible later.

---

## Reference assets and the 3D question — D-C12, PROPOSED

Blueprints and 3D renders (a USER REQUIREMENT — "for the AI to follow") are stored and surfaced
to the owner at M8. **Feeding them into the model is future work.**

**Assessment: 3D comparison is not necessary for v2.** The rubric works on observed evidence
alone. It would close one real gap — *absolute counts are not comparable across projects*
("6 columns" means different things for a bungalow and a 20-column building) — but 3D is a
disproportionate way to get that: it needs a per-project model most sites will not have, plus
camera-pose estimation and render-to-photo registration, a research project larger than the one
it serves.

**Proposed instead:** an optional per-project **expected quantities** input (expected column
count, storeys, bays) entered at project creation. Captures nearly all the normalisation
benefit for a form field. Where absent, indicators fall back to coverage-based evidence, which
is already normalised.

Keep assets in a separate directory from images so they can never enter the inference pipeline
by accident.

---

## Related

[[AI-Architecture]] · [[Open-Questions]] · [[Roadmap]] · [[Database-Architecture]] ·
[[Testing-Strategy]]
