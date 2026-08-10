---
type: architecture
updated: 2026-08-10
canonical: documentation/ARCHITECTURE.md §5
status: DOCUMENTED ONLY — no code, no dependencies declared
---

# AI Architecture

> **Canonical:** `documentation/ARCHITECTURE.md` §5. Decisions in `DECISIONS.md` Part B/C.
> **Status: DOCUMENTED ONLY.** `ai/` is empty and no AI dependency is declared.
>
> ⚠️ **Revised 2026-08-10 (D-B10).** Detection-first. The previous classifier-first design is
> **withdrawn** — do not implement anything from it.

---

## Pipeline — USER REQUIREMENT

```
IMAGE
  → PREPROCESSING          normalization; perspective/angle + lighting correction
  → YOLOv8                 element DETECTION  (primary perception)
  → ELEMENT EVIDENCE       what is visible, and how much of it
  → EVIDENCE AGGREGATION   deterministic rubric, per stage
  → STAGE PROGRESS         four INDEPENDENT scores, each 0–20%
  → OVERALL PROGRESS       sum, capped at 80%
  → MANUAL APPROVAL        Project Handler inspects → final 20%
```

Two principles, both USER REQUIREMENTS:

1. **Detecting an element does not mean the stage is complete.** Progress aggregates *multiple*
   pieces of evidence.
2. **Stages may overlap.** `Foundation 11/20 · Structural 5/20 · Roofing 0/20 · Finishing 0/20`
   is valid. There is **no single "current stage."**

---

## This dissolved D-B2

The old design (classifier → sequential stage → confidence-scaled progress) had two defects.
Both **disappear** under evidence-based independent scores:

| Old defect | Why it is gone |
|---|---|
| Confidence ≠ completion | Confidence is now only an **admission threshold** for whether a detection counts. It never scales a progress value. |
| 4 classes saturate at 60% | `Finishing = 20/20` is directly expressible. **No terminal `Complete` class needed.** |

D-B2 is marked **SUPERSEDED**, not answered. The live decisions are now D-B9 (rubric) and
D-C11 (evaluation).

---

## The governing rule

> **Detector confidence is an ADMISSION THRESHOLD, never a progress multiplier.**
> A detection either counts as evidence or it does not. Once admitted, progress comes from
> *how much* was found — counts and coverage — not from how sure the model was.

This one rule is what stops the confidence-equals-completion error from returning.

---

## What each layer outputs

### Preprocessing — USER REQUIREMENT
Normalization plus perspective/angle and lighting correction.
**Record the transform parameters** in the prediction — they change what the detector sees, so
a result is not reproducible without them. A permanently mounted camera has constant geometry,
so per-device calibration beats per-frame estimation.

### YOLOv8 — element detection
Per detection: class **name** (never index), box or polygon, confidence.
Aggregated per class:

| Output | For | Why |
|---|---|---|
| **instance count** | *discrete* — columns, windows, doors, workers, equipment | "6 of 8 columns" is meaningful |
| **coverage fraction** | *continuous* — slab, walls, roof sheeting, rebar mat, formwork | A wall is an extent, not a count |
| max/mean confidence | all | Detection quality — **not** progress |
| observability | all | Was the region visible at all? |

**PROPOSED:** every class is declared `discrete` or `continuous`; coverage uses **union of
area**, never sum, or overlapping boxes double-count past 100%.

**YOLO never outputs a stage.**

### ResNet18 — 🔓 no assigned role (D-C9)
Stage classification would be **redundant and harmful** — a second, disagreeing source of truth
for a number the evidence layer already computes.

The one non-redundant role is a **frame-validity gate** (usable / dark / blurred / lens
obscured / occluded / wrong view). It matters because a bad frame yields low evidence, which
the rubric reads as *regression* — gating is what prevents false progress drops.

**Caveat:** much of that is solvable classically (luminance, Laplacian variance, frame
differencing) with no model and full explicability. **Dropping ResNet18 entirely is a
legitimate outcome.** See [[Open-Questions]].

### Deterministic layer — the policy tier
Plain code, no ML. See [[Data-Flows]] for the ordering.

1. Indicator satisfaction per stage → `0..1`
2. Stage fraction = weighted sum of indicators
3. **Stage score = fraction × 20**, independently per stage
4. Per-camera vector → project vector (reporting cameras only, D-B4)
5. Ratchet + flag drops (D-B3)
6. Overall = sum, capped 80
7. `>= 80% AND not approved` → prompt the Project Handler

---

## The rubric — 🔓 D-B9, the core artifact

The weighted indicator table **is the system's definition of progress.** It cannot be derived
from code, data, or the model — it needs construction-domain knowledge.

```
FOUNDATION (max 20%)
  excavation present       0.15   presence
  rebar mat coverage       0.35   coverage >= target
  formwork present         0.20   presence
  poured slab coverage     0.30   coverage >= target
```

Three properties it must have:

- **Transient elements invert.** Formwork, scaffolding, and cranes appear *during* a stage and
  are removed when it finishes. Rewarding only presence would score a finished foundation
  *lower* than an in-progress one.
- **Unobserved ≠ 0%.** Not visible → mark unobserved and renormalize over observed indicators.
  Scoring zero would report a hidden completed roof as not started.
- **Impossible orderings are flagged, not forbidden.** Roofing far ahead of Foundation almost
  always means detector error or occlusion — surface it.

⚠️ The rubric is **versioned like a model** (`rubric_version` on every prediction). Changing a
weight changes every figure the system has ever reported.

---

## Evaluation — 🔓 D-C11

Evaluate each layer against its own ground truth. Never claim confidence equals completion.

| Layer | Against | Metrics |
|---|---|---|
| Detection | Held-out element annotations | mAP@50, mAP@50-95, per-class P/R |
| Stage estimation | **Expert stage-completion GT** | MAE/RMSE in points; ordinal confusion matrix |
| Overall progress | Expert estimate | MAE; **monotonicity over time** (needs no GT) |
| System behaviour | Its own history | Spurious-regression rate; approval timing; weather/occlusion robustness |

Three things that make it defensible:
- **Inter-rater agreement** establishes the human noise floor — error below it is not failure.
- **The rubric is a definition, not a prediction.** Evaluation compares the system's
  *measurement* to an expert's measurement of the same defined quantity, sidestepping the
  unanswerable "what is the true percentage?"
- **Ablate the rubric** to show the weights carry information.

---

## Model roles summary

| Model | Role | Status |
|---|---|---|
| **YOLOv8** | Element detection — **primary** | ✅ USER REQUIREMENT (D-C3, D-B10) |
| **ResNet18** | Undefined — gate, cross-check, or dropped | 🔓 **D-C9** |
| **Rubric** (not a model) | Evidence → per-stage progress | 🔓 **D-B9** |
| 3D reference | Deferred; expected-quantities form proposed instead | PROPOSED (D-C12) |

---

## Related

[[Dataset-and-Model-Strategy]] · [[Data-Flows]] · [[Database-Architecture]] ·
[[Open-Questions]] · [[System-Architecture]]
