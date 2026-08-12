# GeoVision V2 — Architectural Decisions

Proposal register. Each entry states a problem, the options, a recommendation, its fit for a
thesis prototype, what changes if adopted, and whether it must be finalized before
implementation.

---

## Labels

Every item carries exactly one label. The distinction matters — a recommendation is not a
requirement, and this file must never blur the two.

| Label | Meaning |
|---|---|
| **USER REQUIREMENT** | Stated by you in the product brief. Not open for revision here. Recorded so implementation cannot drift from it. |
| **DECIDED** | Already locked by the existing repository — a dependency, config value, or committed technology choice. Changing it means changing something already in place. |
| **PROPOSED** | A recommendation. **Not binding.** Becomes DECIDED only when you say so. Implementable on the recommendation if you do not object, but reversible. |
| **NEEDS USER DECISION** | Cannot be responsibly decided without you — it depends on context outside the repository, or trades off values (risk, scope, academic framing) that are yours to weigh. |

Where an entry mixes provenance — your requirement plus a proposed mechanism — a
**Provenance** line breaks it down.

---

## Master index

| ID | Topic | Label | Needed by |
|---|---|---|---|
| **A — Access, ownership, lifecycle** ||||
| D-A1 | Account role vs. project role | PROPOSED | M1 |
| D-A2 | Permission matrix per project role | NEEDS USER DECISION | M1 |
| D-A3 | Ownership transfer, account deletion | ✅ RESOLVED — USER DECISION | — |
| D-A4 | Member removal and attribution | PROPOSED | M7 |
| D-A5 | Profile visibility vs. project visibility | PROPOSED | M2 |
| D-A7 | Project deletion vs. deactivation | ✅ RESOLVED — USER DECISION (archive only) | — |
| **B — Progress and stages** ||||
| D-B1 | The 80% + 20% approval model | USER REQUIREMENT + PROPOSED | M4 |
| D-B2 | Confidence vs. actual progress | ⚠️ **SUPERSEDED** by D-B10 | — |
| D-B3 | Progress regression handling | PROPOSED | M4 |
| D-B4 | Multi-camera aggregation | USER REQUIREMENT + PROPOSED | M5 |
| D-B5 | Camera disagreement | PROPOSED | M5 |
| D-B6 | Stage regression | PROPOSED | M4 |
| D-B7 | Global vs. per-type stage sets | PROPOSED | M4 |
| D-B8 | Stage naming — **Structural** | ✅ RESOLVED — USER DECISION | — |
| D-B9 | The stage evidence rubric | **NEEDS USER DECISION** | M4 (class list urgent) |
| D-B10 | Detection-first evidence pipeline | ✅ **USER REQUIREMENT** | — |
| **C — AI architecture** ||||
| D-C1 | One detector, never one per stage | PROPOSED | M4 |
| D-C3 | Is object detection in scope for v2? | ✅ RESOLVED — USER REQUIREMENT | — |
| D-C4 | Dataset versioning and expansion | PROPOSED | M4 |
| D-C5 | Model versioning, historical predictions | PROPOSED | M4 |
| D-C6 | Retraining and production replacement | PROPOSED | M9 |
| D-C7 | Failed inference | PROPOSED | M4 |
| D-C8 | No model / no images yet | PROPOSED | M2 |
| D-C9 | Does ResNet18 stay, and in what role? | **NEEDS USER DECISION** | **before annotation** |
| D-C10 | Annotation schema — boxes vs. polygons, class list | 🔥 **NEEDS USER DECISION** | **URGENT — now** |
| D-C11 | Evaluation methodology and ground truth | **NEEDS USER DECISION** | **decide with D-C10** |
| D-C12 | Role of a 3D reference model | PROPOSED | M2 / M9 |
| **D — Devices** ||||
| D-D1 | Device token transport | PROPOSED | M5 |
| D-D2 | Image deduplication | PROPOSED | M3 |
| D-D3 | GPS validation | PROPOSED | M5 |
| D-D4 | Timestamp / clock drift | PROPOSED | M5 |
| D-D5 | Offline camera behaviour | USER REQUIREMENT + NEEDS USER DECISION | M5 |
| D-D6 | Unpairing semantics | PROPOSED | M5 |
| D-D7 | ESP32 upload protocol | ✅ RESOLVED — DECIDED (WebSocket) | — |
| D-D9 | Firmware location | PROPOSED | M5 |
| **E / F / G — Storage, public surface, reporting** ||||
| D-E1 | Image storage backend | PROPOSED | M3 |
| D-E4 | Status computed vs. stored | PROPOSED | M7 |
| D-E5 | Deployment target and device reachability | **NEEDS USER DECISION** | M5 (lead time) |
| D-F1 | Public WebSocket | PROPOSED | M6 |
| D-F2 | Search implementation | PROPOSED | M6 |
| D-F3 | Which project fields are public | NEEDS USER DECISION | M2 |
| D-F4 | Public GPS precision | **NEEDS USER DECISION** | M6 |
| D-G1 | Report generation sync/async | PROPOSED | M8 |
| D-G2 | Reports spanning model versions | PROPOSED | M8 |

---

# Part B — Progress and Stages

## D-B1 · The 80% + manual approval model

**Label:** USER REQUIREMENT (the model) + PROPOSED (the mechanics)

**Provenance.** Your brief: four stages at 20% each totalling 80%; on completion the system
notifies the owner to inspect manually and label it finished, awarding the final 20% as a
"checking/approval stage". That is fixed. Open below is only *how* approval behaves.

### 1. Problem
The requirement fixes the arithmetic but leaves three mechanics undefined: can the owner
approve before the AI reaches 80%; is approval reversible; and what if the owner disagrees
with the AI. Without answers, the approval gate is either unusably rigid or meaninglessly
loose.

### 2. Options

| | Approach | Consequence |
|---|---|---|
| A | Hard gate — approval only enabled at ≥80% | Faithful to the requirement, but if the model underestimates a genuinely finished building, the owner can never complete their project |
| B | Soft gate — approve any time | Always usable, but the 80% threshold becomes decorative and the notification loses meaning |
| C | Hard gate + explicit override with a recorded reason | Default path matches the requirement; the escape hatch exists, is deliberate, and is auditable |

### 3. Recommendation
**Option C.** Approval is enabled at ≥80%. Below that, an "approve early" action exists but
requires a typed reason and is recorded as an override. Approval is reversible (un-approve
returns the project to Awaiting Approval), also logged.

### 4. Why it suits a thesis prototype
It demonstrates you designed for model failure rather than assuming model correctness — one
of the first things a panel probes. The override log doubles as evaluation data: every
override is a recorded instance of the model disagreeing with ground truth, which is
directly useful in your results chapter.

### 5. What changes
`Project` gains `approved_at`, `approved_by_id`, `approval_note`, `approval_was_override`.
The approval endpoint takes an optional reason and enforces the threshold unless overriding.
Reports state whether completion was gated or overridden.

### 6. Finalize before implementation?
**Not blocking.** Needed by M4. The extra columns are cheap to add then.

---

## D-B2 · AI confidence versus actual construction progress

**Label:** ⚠️ **SUPERSEDED — no longer open** · 2026-08-10

> **Resolved structurally, not by ruling.** The clarified detection-first pipeline (D-B10)
> removes the premise. Progress now derives from **aggregated element evidence**, not from
> classifier confidence, and stages carry **independent** 0–20% scores.
>
> Both defects dissolve:
> - *Confidence ≠ completion* — confidence is now only an **admission threshold** for whether a
>   detection counts as evidence. It never scales a progress value.
> - *4-class saturation at 60%* — with independent per-stage scores, "Finishing complete" is
>   directly expressible as `Finishing = 20/20`. **No terminal `Complete` class is needed.**
>
> The analysis below is retained because it explains *why* the earlier design was abandoned.
> **Do not implement anything from it.** The live decisions are D-B9 (rubric) and D-C11
> (evaluation).

**Provenance.** The 4 × 20% = 80% split is your requirement and is preserved by every option
below. The formula currently written into CLAUDE.md — `(completed × 20) + (confidence × 20)`
— was **proposed on your behalf in an earlier session, not requested by you.** It is now
believed to be wrong on two counts.

### 1. Problem

**Problem one — confidence is not completion.** A softmax confidence of 0.6 for "Roofing"
means *the model is 60% sure this photo shows the roofing stage*. It does not mean *roofing
is 60% complete*. These are different quantities and the mapping between them is not
monotonic: confidence is **highest mid-stage**, where the scene is most visually
prototypical, and **lowest at transitions**, where it is ambiguous between two stages. Using
it as progress makes reported progress rise toward mid-stage and then **fall** as the site
genuinely advances. The monotonic clamp previously proposed is a patch concealing this, not
a fix.

**Problem two — a 4-class classifier cannot reach 80%.** This is the more serious issue and
was missed in the previous analysis. The classifier reports *which stage the site is in*. Its
highest possible statement is "this is Finishing" — it has no vocabulary for "Finishing is
done". So under any honest interpretation the AI saturates at the *entry* to the last stage:

```
enters Framing   → Foundation complete → 20%
enters Roofing   → Framing complete    → 40%
enters Finishing → Roofing complete    → 60%
Finishing complete → ??? no class exists to express this
```

The AI therefore tops out at **60%**, and your specified 80% hand-off point is unreachable.
The notification that triggers manual inspection would never fire.

### 2. Options

| | Approach | Formula | Reaches 80%? | Cost |
|---|---|---|---|---|
| A | Step function, 4 classes | `progress = i × 20` | ❌ caps at 60 | none; but breaks the stated model |
| B | Step + **terminal class** | 5 outputs, 4 stages + `Complete`; `progress = i × 20` | ✅ exactly 80 | label a 5th class |
| C | **Expected value + terminal class** ⭐ | `progress = Σᵢ P(i) · i · 20` | ✅ exactly 80 | label a 5th class |
| D | Confidence-scaled *(current CLAUDE.md)* | `(i × 20) + conf × 20` | ✅ but incorrectly | none; non-monotonic, indefensible |
| E | Element checklist | detected elements vs. per-stage checklist | ✅ | needs detector + checklists — **now available**, see below |

**On the terminal class (B and C).** Add a fifth *output* — `Complete` / `Exterior Finished`
— while keeping **four stages worth 20% each**. It is a terminal marker, not a fifth stage;
your 4 × 20% requirement is untouched. It simply gives the model a way to say "the exterior
work is done", which is exactly the signal your approval gate needs.

**Worked example of C** at a Framing→Roofing transition, `P = [0, 0.5, 0.5, 0, 0]`:
`0.5·1·20 + 0.5·2·20 = 30%` — correctly between 20% (framing done) and 40% (roofing done).
Certain `Complete` (i=4): `4 × 20 = 80%`. ✅

### 3. Recommendation
**Option C**, falling back to **B** if you prefer maximum simplicity.

C uses the full probability distribution rather than the argmax alone, so it moves smoothly
across transitions instead of stepping, is monotonic in expectation, hits exactly 80%, and
degrades gracefully — an uncertain model yields a middling value rather than a confident
wrong one. It is roughly the same amount of code as the current formula.

The semantics become clean and one sentence long: **progress measures completed stages, and
the classifier's job is to identify which stage the site has entered.**

### 4. Why it suits a thesis prototype
It removes the single most attackable claim in the system. "We used the model's confidence
as a percentage of completion" invites a question you cannot answer well. "Progress is the
expected number of completed stages, derived from the classifier's output distribution" is
defensible, has a one-line formula, and can be stated precisely in your methodology chapter.
It also needs no extra model, no extra inference cost, and no detector.

### 5. What changes
- `CONSTRUCTION_STAGES` gains a terminal `Complete` output → classifier head is **5 outputs
  representing 4 stages + 1 terminal marker**.
- **Dataset:** you must label a fifth class — images of structurally complete exteriors.
  *This is the lead-time item; see §6.*
- `ProgressService` implements the expectation; `Prediction` stores the full probability
  vector in `raw_output` so progress can be recomputed if the formula is revised.
- The monotonic clamp (D-B3) becomes largely unnecessary.
- CLAUDE.md's Core Domain Rule 1 is replaced.

### 6. Finalize before implementation?
**Still open. Does not block code — blocks *annotation*, which is happening right now.**

**Updated 2026-08-10 following D-C3.** Object detection is confirmed in scope, which changes
this decision's landscape in two ways:

- **Option E is now genuinely available.** With an element detector, within-stage completion
  can be derived from physical evidence (roof sheets installed, windows fitted, painting done)
  rather than inferred from classifier confidence. That is strictly more defensible than any
  confidence-derived figure.
- **The recommendation becomes layered:** option **C** (expected value + terminal class) as
  the baseline that works from the classifier alone, refined by **E** once the detector is
  trained. C is the safety net — it must produce a sensible figure if detection underperforms.

**The terminal-class question remains live and gates your annotation schema.** If the
classifier needs a fifth `Complete` output, images of structurally complete exteriors must be
labelled as such. Since annotation is already underway, deciding this late means revisiting
work already done. **This is the highest-urgency open item.**

---

## D-B8 · Stage taxonomy — "Framing" or "Structural"?

**Label:** ✅ **RESOLVED — USER DECISION** · ruled 2026-08-10

> **Ruling.** Stage 2 is **Structural**, not "Framing". The four AI-estimated stages are:
>
> | # | Stage | Weight |
> |---|---|---|
> | 1 | **Foundation** | 20% |
> | 2 | **Structural** | 20% |
> | 3 | **Roofing** | 20% |
> | 4 | **Finishing** | 20% |
> | | **AI maximum** | **80%** |
> | | Manual Project Handler approval | 20% |
> | | **Total** | **100%** |
>
> Stage names are now **fixed for the life of the dataset**. They are stored in predictions as
> strings, so any later rename requires a migration.

### 1. Problem (as decided)
The clarified pipeline named the stages Foundation/Structural/Roofing/Finishing while every
existing artifact said "Framing".

### 2. Options considered
(A) Adopt **Structural** everywhere. (B) Keep **Framing**. (C) Same stage, display label only.

### 3. Outcome
**A.** "Structural" is the broader and more accurate term for Philippine practice —
reinforced-concrete frames, columns, and CHB walls are structural work, whereas "framing"
carries a timber-framing connotation that does not match the buildings being monitored.

### 4. Applied to
`.env.example` (`CONSTRUCTION_STAGES`) · `backend/app/core/config.py` (default) ·
`PRODUCT_SPEC.md` · `ROADMAP.md` · `CLAUDE.md` · vault notes.

Historical entries in the development log retain the old name deliberately — they record what
was true at the time.

### 5. Consequence for annotation
Stage-completion ground truth (`ANNOTATION_SPEC.md` §8a) must be labelled with these four
names. Element annotation is unaffected — element classes never reference stage names.

### 6. Status
Resolved. No further action beyond keeping the names stable.

---

## D-B9 · The stage evidence rubric

**Label:** **NEEDS USER DECISION** — requires construction-domain knowledge, not engineering

### 1. Problem
Under the clarified architecture the rubric — the weighted indicator table mapping detected
elements to each stage's 0–20% score — **is the system's definition of progress.** It
determines every number the platform reports. It cannot be derived from the code, the dataset,
or the model.

### 2. Options
(A) Expert-defined weights, fixed. (B) Expert-defined initial weights, calibrated against
stage-completion ground truth. (C) Learned weights (regression from evidence to expert labels).
(D) Equal weights across indicators.

### 3. Recommendation
**B.** Start from domain judgement, then fit against the stage-completion ground truth
collected for evaluation. Keep the result a small, readable table.

**C is deliberately not recommended**, despite being tempting: learning the weights would make
progress a model output again and reintroduce the exact opacity this architecture was designed
to avoid. The rubric's inspectability *is* the contribution.

### 4. Why it suits a thesis prototype
The rubric is what makes "why did it say 62%?" answerable in one sentence. It is also
independently defensible — a construction professional can review the table and agree or
disagree with it, which is not true of a learned mapping.

### 5. What changes
A versioned rubric artifact (`rubric_version` on every prediction, ARCHITECTURE §5.6 rule 8),
config-driven so weights can be re-tuned without redeploying. Requires the element class list
(D-C10) and stage-completion GT (D-C11) to exist first.

### 6. Finalize before implementation?
**Not before M0.** The *element class list* it depends on is urgent; the weights themselves can
be provisional until M4, but they must be treated as versioned data from the first prediction.

---

## D-B10 · Detection-first evidence pipeline

**Label:** ✅ **USER REQUIREMENT** · stated 2026-08-10

> **Ruling.** The AI pipeline is:
> `image → preprocessing → YOLOv8 → element evidence → aggregation → per-stage progress →
> overall progress → manual approval`.
>
> Recorded as a requirement, not a proposal. Full design in ARCHITECTURE §5.1–5.5.

**Carries these requirements:**
- Preprocessing includes normalization and correction of perspective/angle and lighting.
- YOLOv8's primary role is **element detection**.
- **Detecting an element does not mean the stage is complete** — progress aggregates multiple
  pieces of evidence.
- **Stages may overlap**: Foundation 11/20 with Structural 5/20 is valid. Stages are not a
  sequence with one current position.
- Four stages × 20% = 80% AI maximum; the final 20% is manual Project Handler approval.
- A 3D reference model is a **future enhancement** unless shown necessary (see D-C12 —
  assessment: not necessary for v2).
- ResNet18 must have a clearly defined role or not be used (see D-C9).

**Supersedes:** D-B2 (structurally resolved). **Revises:** the `Prediction` schema — the single
`stage` string is replaced by independent `stage_scores`.

---

## D-B3 · Progress regression

**Label:** PROPOSED

**1. Problem.** Should stored progress ever decrease? Real regressions occur — demolition,
rework, storm damage. Noise-driven regressions also occur.

**2. Options.** (A) Hard monotonic clamp, never decrease. (B) Raw values, no smoothing.
(C) Store raw, display smoothed, flag significant drops for review.

**3. Recommendation.** **C.** Never silently overwrite. A clamp hides exactly the events a
monitoring system exists to surface.

**4. Thesis fit.** "The system detects and flags regression" is a feature. "The system cannot
represent regression" is a limitation you would have to disclose.

**5. What changes.** `Prediction.progress_percent` always stores the raw value; the project
figure is a smoothed series; drops beyond a configurable threshold raise a flag on the
project. Under D-B2 option C, jitter is small enough that smoothing is light.

**6. Finalize?** Not blocking. M4.

---

## D-B4 · Multi-camera aggregation

**Label:** USER REQUIREMENT (simple average) + PROPOSED (exclusion rule)

**Provenance.** Your brief specifies averaging: `(FrontProgress + BackProgress) / 2`. That
stands. The handling of non-reporting cameras is proposed.

**1. Problem.** With several cameras, one may not have reported — flat battery, no WiFi,
unpaired mid-cycle. Counting a missing camera as 0% would halve a project's reported
progress for a hardware fault.

**2. Options.** (A) Simple mean over all paired cameras, missing = 0. (B) Simple mean over
**reporting** cameras only. (C) Weighted mean.

**3. Recommendation.** **B** — your simple average, computed only over cameras that reported
inside the aggregation window. Keep a `weight` column on `Device` defaulting to 1.0 so C
becomes available later without a migration.

**4. Thesis fit.** Matches your specified formula while being robust to the most common field
failure. Easy to state and to demonstrate.

**5. What changes.** `Device.weight` exists but is unused at 1.0. Aggregation filters by
`last_seen_at` within `MULTI_CAMERA_WINDOW_HOURS`. A project whose cameras have all gone
quiet holds its last known progress rather than collapsing.

**6. Finalize?** Not blocking. M5.

---

## D-B5 · Camera disagreement

**Label:** PROPOSED

**1. Problem.** The front camera reports Roofing, the back reports Framing. This is normal —
buildings progress unevenly and the cameras see different faces — but averaging hides it.

**2. Options.** (A) Average silently. (B) Average, but surface per-camera stages and flag
divergence beyond one stage. (C) Take the maximum. (D) Take the minimum (conservative).

**3. Recommendation.** **B.** Average for the headline number; show per-camera stages;
flag divergence of two or more stages.

**4. Thesis fit.** Divergence is real site information, not noise — it says one elevation is
lagging. Surfacing it turns a multi-camera setup from redundancy into added value, which is a
good answer to "why more than one camera?"

**5. What changes.** Project detail shows a per-camera row. A divergence flag joins the
status badges.

**6. Finalize?** Not blocking. M5.

---

## D-B6 · Stage regression from the classifier

**Label:** PROPOSED

**1. Problem.** Consecutive captures classify as Roofing then Framing. Is that noise
(weather, occlusion, night, lens dirt) or genuine rework?

**2. Options.** (A) Trust every frame. (B) Require N consecutive agreeing captures before
recording a stage change. (C) Trust advances immediately, require confirmation for regressions.

**3. Recommendation.** **C.** Advances are cheap to accept and usually real; regressions are
rarer and more often noise, so require confirmation (default 2 consecutive) before recording
one — and flag it either way.

**4. Thesis fit.** An asymmetric rule is easy to justify from the physics: construction
advances continuously and regresses rarely, so the prior differs by direction.

**5. What changes.** `ProgressService` holds a small confirmation buffer. Individual
predictions are unaffected — only the project's recorded stage is debounced.

**6. Finalize?** Not blocking. M4.

---

## D-B7 · Global stage list vs. per project type

**Label:** PROPOSED

**1. Problem.** All projects currently share one stage list. A bridge or a road would need a
different one. Your brief requires "future expansion of construction stages/classes".

**2. Options.** (A) Global config list. (B) `StageSet` table, per project type. (C) Free-form
per-project stages.

**3. Recommendation.** **A for v2.** Expansion via config satisfies the requirement. Promote
to B only when a genuine second project type appears.

**4. Thesis fit.** One building typology is a defensible scope for a prototype; over-general
schemas are harder to defend than a clearly bounded one. Because predictions store stage
*names* rather than indices (D-C5), the migration to B stays open.

**5. What changes.** Stages stay in `.env`. Adding a stage is a config edit plus a retrain,
not a schema change.

**6. Finalize?** Not blocking. M4.

---

# Part C — AI Architecture

## D-C1 · Stage classifier vs. object detector

**Label:** PROPOSED

**1. Problem.** How are classification and detection divided, and is there one detector or
one per stage? A per-stage detector set was implied by earlier planning.

**2. Options.**

| | Approach | Assessment |
|---|---|---|
| A | One YOLO per stage | **Rejected.** Circular — you must know the stage to pick the detector that identifies the stage. Cost scales linearly in training, labelling, inference, and versioning. Four models × four versions is sixteen combinations. No shared feature learning: scaffolding looks the same in every stage, yet each model learns it from a quarter of the data. |
| B | Classifier only | Sufficient for every stated progress requirement |
| C | **Classifier + one multi-class element detector + deterministic policy layer** ⭐ | Perception is learned; progress arithmetic is plain code |
| D | Detector only, stage inferred from elements | Loses the direct stage signal; more labelling |

**3. Recommendation.** **C**, built incrementally — classifier first (B), detector added
later as strictly additive.

The detector detects **construction elements, not stages**: `excavation`, `rebar`,
`formwork`, `concrete_column`, `steel_frame`, `wall_panel`, `roof_truss`, `roof_sheet`,
`window`, `door`, `scaffolding`. Elements are *evidence*; stages are *inferred*. This is what
makes it extensible — a new stage is usually a new rule over elements the detector already
knows, plus one output on the classifier.

The third tier — progress arithmetic — stays deterministic code, never a model.

**4. Thesis fit.** Separating perception from policy is the standard defensible architecture
and it directly answers the question a panel will ask: *why did the system say 62%?*
"Foundation and framing complete at 20% each, roofing 60% likely for 12% more" is an answer.
"A neural network decided" is not. The policy tier can also be corrected without retraining.

**5. What changes.** Two models maximum, not N. `ai/inference/` holds a classifier module and
an optional detector module behind one `predict()` interface. `ProgressService` consumes
evidence, never raw model internals.

**6. Finalize?** Not blocking M0. The *direction* should be settled before M4.

---

## D-C3 · Is object detection in scope for v2?

**Label:** ✅ **RESOLVED — USER REQUIREMENT** · ruled 2026-08-10

> **Ruling.** Object detection **is in scope for v2.** It is part of the stated research
> contribution, not an optional enhancement.

**1. Problem.** Does the prototype need YOLO at all? Existing config treated it as optional
(`YOLOV8_WEIGHTS_PATH=` is empty).

**2. Options considered.** (A) Classifier only. (B) Classifier now, detector as a stretch
goal. (C) Both, detection as a required deliverable.

**3. Outcome.** **C.** Detection is a required v2 deliverable.

**4. Consequences accepted.** Bounding-box annotation across the element classes is a
substantial, schedule-dominating workload — minutes per image versus seconds for whole-image
stage labels — and requires written, consistent labelling guidelines. This is now confirmed
committed work, not an avoidable cost.

**5. What changes.**
- `ultralytics` joins `requirements.txt` at **M0** (alongside `torch`/`torchvision`).
- The detector is no longer stubbed. [ROADMAP.md](ROADMAP.md) M9 is re-scoped from
  "optional/stretch" to a required milestone.
- **Annotation is now on the critical path and runs in parallel from now on** — it does not
  wait for a milestone.
- The architecture is unchanged: still **one multi-class element detector**, never one model
  per stage (see D-C1). Detection being in scope makes that distinction more important, not
  less — a per-stage detector set would now multiply the annotation burden fourfold.
- Makes option **E** of D-B2 (element-evidence progress) genuinely available.

**6. Finalize?** Resolved. Feeds M0 dependencies and the annotation schedule.

---

## D-C9 · Does ResNet18 stay, and in what role?

**Label:** **NEEDS USER DECISION**

**Provenance.** ResNet18 was never actually chosen — it is inherited from the scaffold's
`.env` (`RESNET18_WEIGHTS_PATH`). The user has explicitly declined to keep it merely because it
exists, and requires any retained role to be clearly defined.

### 1. Problem
Under the detection-first pipeline (D-B10), what genuine work is left for a whole-image
classifier?

### 2. Options

| | Role | Assessment |
|---|---|---|
| A | Whole-image **stage classification** | ❌ **Redundant and harmful.** The evidence layer already computes per-stage progress. A classifier would be a second, independently-disagreeing source of truth for the same quantity — a defect, not redundancy |
| B | **Frame-validity / capture-quality gate** — usable, dark, blurred, lens obscured, scene occluded, wrong view | ✅ Genuinely non-redundant. Protects the aggregation layer from the dominant unattended-camera failure mode |
| C | **Cross-check** — classify stage independently, flag strong disagreement with the evidence layer | ⚠️ Real thesis value (model-agreement analysis), but costs stage labels and creates ambiguity over which source wins |
| D | **Drop it.** YOLOv8 only | ✅ Legitimate. Fewer models is a feature |

### 3. Recommendation
**B, with a caveat — and D is an acceptable answer.**

The frame-validity role is the only one that does work nothing else does. It matters because a
bad frame yields *low evidence*, which the rubric reads as *regression*: without gating,
overnight rain or a parked truck produces a false progress drop.

**Honest caveat:** most of this is solvable classically — mean luminance for darkness,
Laplacian variance for blur, frame differencing for a moved camera — with no model, no labels,
and full explicability. **Recommend classical heuristics first**, adding ResNet18 only for what
they cannot separate (partial occlusion, weather obscuration).

**Why this needs your decision rather than mine:** if a submitted research proposal commits to a
CNN classification component, dropping it has an academic cost I cannot weigh. In that case
**C** is the honest way to honour the commitment — a cross-check is a real, defensible use, not
a decorative one.

### 4. Why it suits a thesis prototype
Adding a second network needs justification. "We used ResNet18 to classify stages" invites
"why, when your detector already determines stages?" — a question with no good answer under
this architecture. "We used it to reject unusable frames before aggregation" has one.

### 5. What changes
- **B:** frame-validity labels (task 3, ARCHITECTURE §5.7) — cheap, seconds per image. Gate runs
  before aggregation; rejected frames are stored and shown, but excluded from progress.
- **C:** additionally requires whole-image stage labels and a documented precedence rule.
- **D:** remove `RESNET18_WEIGHTS_PATH` from config and the classifier from all documents.

### 6. Finalize before implementation?
**Before annotation is complete**, since B and C imply different labelling tasks. Not before M0.

---

## D-C10 · Annotation schema — boxes vs. polygons, and the element class list

**Label:** **NEEDS USER DECISION** — 🔥 **most urgent open item; annotation is in progress**

### 1. Problem
Two annotation choices must be fixed *before* mass labelling, because changing either
invalidates work already done.

**(a) Detection or segmentation?** The rubric needs **coverage fraction** for continuous
elements — slab, wall surface, roof sheeting, rebar mat. An axis-aligned bounding box measures
that badly: a box around a sloped roof includes large background regions, so coverage is
systematically overestimated and varies with viewing angle. Instance **segmentation**
(YOLOv8-seg) measures extent properly.

**(b) The element class list must be final.** Adding a class later means re-reviewing every
previously annotated image for instances of it.

### 2. Options

| | Approach | Trade-off |
|---|---|---|
| A | Boxes for everything | Fastest to annotate; coverage for continuous elements is unreliable, weakening the rubric's strongest signal |
| B | **Polygons for everything** | Best measurement; substantially slower per image |
| C | **Hybrid** — polygons for continuous elements, boxes for discrete ones | Spends the expensive annotation only where extent actually matters |

### 3. Recommendation
**C.** Discrete elements (columns, windows, doors, workers) only ever need counts, so boxes
suffice. Continuous elements (slab, walls, roof sheeting, rebar mat) drive coverage and deserve
polygons.

This requires declaring each class **discrete** or **continuous** *before* annotation — which is
also exactly what the aggregation layer needs (ARCHITECTURE §5.3).

> 📄 **A full draft now exists: [ANNOTATION_SPEC.md](ANNOTATION_SPEC.md)** — 15 core classes,
> 6 polygon + 9 box, per-class rationale, labelling rules, image-level label passes, budget,
> and a calibration procedure. **Status: PROPOSED, awaiting approval.**

**⚠️ Training-format constraint discovered while drafting.** YOLOv8-seg requires segmentation
labels for *every* instance — a single model **cannot** train on mixed box/polygon annotations.
The resolution: **store boxes as 4-point rectangular polygons.** A box is a valid polygon; a
polygon is not derivable from a box. One model trains on everything, masks are ignored for
discrete classes, and the single-detector architecture survives. Without this the hybrid split
would have forced either two models or all-polygon annotation.

### 4. Why it suits a thesis prototype
Coverage is the evidence type that distinguishes "a wall exists" from "the walls are 70% up" —
the difference between detecting an element and measuring progress, which is the project's core
claim. Under-measuring it with boxes weakens the central contribution to save annotation time
on classes where extent does not matter anyway.

### 5. What changes
The class list gains a `type: discrete | continuous` column. Continuous classes need polygon
labels and `yolov8*-seg` weights. A written labelling guide is required either way —
inconsistent boxes across a dozen classes is the usual failure mode, and it is expensive to
discover late.

### 6. Finalize before implementation?
**Yes — before annotation continues.** This does not block M0 code, but it is costing
annotation time every day it is open.

---

## D-C11 · Evaluation methodology and ground truth

**Label:** **NEEDS USER DECISION** — determines what data must be collected, starting now

### 1. Problem
The system must be evaluable without ever claiming model confidence equals construction
completion. But **there is no natural ground truth for "62% built"** — no instrument measures
it. Detection can be scored against annotations; progress cannot, unless ground truth is
deliberately created.

### 2. Options

| | Approach | Cost |
|---|---|---|
| A | Evaluate detection only; present progress as a **stated definition** | Cheapest, fully honest, but makes no accuracy claim about progress |
| B | **A + expert stage-completion ground truth on a sample** | Enables a real accuracy claim; needs expert time |
| C | Compare against the project's planned schedule | Measures schedule adherence, not progress accuracy |
| D | Claim progress accuracy without ground truth | ❌ Indefensible |

### 3. Recommendation
**B — A plus expert stage-completion labels on a sample.**

Present the rubric as the **definition** of progress; evaluation then measures how closely the
system's measurement matches an expert's measurement of that same defined quantity. This
sidesteps the unanswerable "what is the true percentage?" while still supporting a genuine
accuracy claim.

Add **inter-rater agreement**: have two or more people independently label the same sample. If
experts disagree by ±8 percentage points on "is the foundation complete", that is the noise
floor of the task, and error below it cannot fairly be called failure. Without this number,
every deviation looks like a defect.

### 4. Why it suits a thesis prototype
This is the difference between "our system estimates progress" and "our system estimates
progress to within X points of expert judgement, where experts themselves agree to within Y."
The second is a result. The first is a demo.

Layered evaluation also localises blame: if overall progress is poor but detection mAP is
strong, the rubric is wrong, not the model — diagnosable, and a genuine finding.

### 5. What changes
Annotation task 2 (ARCHITECTURE §5.7) becomes required, with two annotators on an overlapping
subset. Evaluation reports per layer (§5.8) plus a rubric ablation. Requires site and capture
date in the manifest so train/test can be **split by site** — random splits leak near-duplicate
frames and inflate every metric.

### 6. Finalize before implementation?
**Not before M0, but decide alongside D-C10** — it determines whether stage-completion labelling
must run in parallel with element annotation. Retrofitting expert labels months later, once
sites have moved on, may be impossible.

---

## D-C12 · Role of a 3D reference model

**Label:** **PROPOSED** — assessment requested by the user

**Provenance.** The user proposed treating a 3D render/reference as a future enhancement
"unless you determine that it is necessary for the initial system."

### 1. Problem
Would comparing expected against observed elements — via a 3D model or blueprint — be required
for the pipeline to work?

### 2. Assessment
**Not necessary for v2.** The rubric operates on observed evidence alone.

There is one real gap it would close: **absolute counts are not comparable across projects.**
"6 columns detected" means something different for a 4-column bungalow than a 20-column
building, so a count-based indicator cannot be normalised without knowing what is expected.

But 3D is a disproportionate way to obtain that. It requires a per-project model (most sites
will not have one) plus camera-pose estimation and render-to-photo registration — a research
project in its own right, larger than the one it would serve.

### 3. Recommendation
**Defer 3D. Instead, add an optional per-project "expected quantities" input** — the owner
enters expected column count, storey count, bay count when creating the project. This captures
nearly all the normalisation benefit for a form field instead of a registration pipeline.

Where expected quantities are absent, indicators fall back to coverage-based (already
normalised) and presence-based evidence.

### 4. Why it suits a thesis prototype
It keeps the reference-comparison idea alive as clearly-scoped future work — with the data
model already accommodating it — while removing the single largest source of scope risk.

### 5. What changes
Optional numeric fields on `Project`; count indicators normalise against them when present.
Blueprint/render upload remains as specified (a USER REQUIREMENT) — stored and shown to the
owner, **not** fed to the model in v2.

### 6. Finalize before implementation?
No. M2 for the fields, M9 for use. Recorded so the rubric is not designed in a way that
forecloses it.

---

## D-C4 · Dataset versioning and expansion

**Label:** PROPOSED

**1. Problem.** The dataset will grow and change — new images, a corrected label, the new
terminal class from D-B2. Without versioning, "which data produced this model" becomes
unanswerable, and a thesis cannot report reproducible results.

**2. Options.** (A) No versioning. (B) Manifest file per version. (C) DVC or similar.
(D) Database tables.

**3. Recommendation.** **B.** `dataset/vN/manifest.json` recording version, creation date,
class names, splits, and per-file hashes. Images stored content-addressed and never renamed.
`AIModel.trained_on` references a manifest version.

**4. Thesis fit.** Enough to make every result reproducible and every model traceable to its
data, without standing up a data platform. A reviewer asking "what was this trained on?" gets
an exact answer.

**5. What changes.** A `dataset/` directory with per-version manifests. Adding a class
(D-B2's terminal class) creates a new version rather than mutating the old one.

**6. Finalize?** Not blocking. M4 — but the directory convention should exist before you
start gathering images.

---

## D-C5 · Model versioning and historical predictions

**Label:** PROPOSED

**1. Problem.** Retraining must not rewrite history. If a prediction from March is
re-interpreted by a model trained in June, every past report becomes unreproducible — and
class indices silently change meaning when a class list is reordered or extended.

**2. Options.** (A) Single active model, no history. (B) Registry, predictions record their
model. (C) Registry plus automatic re-prediction on promotion.

**3. Recommendation.** **B**, with these rules:

1. Every `Prediction` records `model_id`. No exceptions.
2. Predictions store **class names, never indices** — indices silently change meaning across
   retrains; names survive.
3. Retraining never mutates existing rows. A new model produces new predictions going forward.
4. Promotion is explicit: register inactive → evaluate on a held-out set → flip `is_active`.
   Never overwrite a checkpoint file in place.
5. Re-analysis is a *user action*, not a migration — it creates new rows beside the old ones.
6. A checkpoint whose output dimension disagrees with its declared `class_names` fails
   loudly at load. A silently mispredicting model is far worse than a dead one.

**4. Thesis fit.** This is what lets you write "results in §5.2 were produced by model v2
trained on dataset v3" and have it stay true. Option C would quietly invalidate every
recorded figure the moment you retrain.

**5. What changes.** `AIModel` carries `version`, `class_names`, `num_classes`,
`confidence_threshold`, `trained_on`, `metrics`, `is_active`. `Prediction.model_id` is
mandatory from the first row — retrofitting it later leaves unattributable predictions.

**6. Finalize?** Not blocking M0. Must be settled before the **first** prediction is stored
(M4).

---

## D-C6 · Retraining and production model replacement

**Label:** PROPOSED

**1. Problem.** Your brief requires the ability to continuously improve the model. How does a
newly trained model reach production without disrupting a running system or corrupting
history?

**2. Options.** (A) Replace the checkpoint file and restart. (B) Registry + explicit
promotion + restart. (C) Hot-swap without restart.

**3. Recommendation.** **B.** Training is an offline script that never runs inside the API
process. Promotion is a deliberate two-step: register as inactive, evaluate, then activate.
A restart to load the new checkpoint is acceptable for a prototype.

**4. Thesis fit.** Option A makes results unreproducible — the same file name means different
things over time. Option C adds concurrency complexity a prototype cannot justify. B is
simple, auditable, and demonstrates a real MLOps understanding without building an MLOps
platform.

**5. What changes.** `ai/training/` holds standalone scripts. A registration command adds an
`AIModel` row. Old predictions are untouched and remain attributed to the model that made them.

**6. Finalize?** Not blocking. M9, but the registry it depends on lands at M4.

---

## D-C7 · Failed AI inference

**Label:** PROPOSED

**1. Problem.** Inference fails — corrupt JPEG, out of memory, missing checkpoint, unreadable
file. What happens to the image and to the upload?

**2. Options.** (A) Fail the upload. (B) Store the image, drop the prediction silently.
(C) Store the image, record a failed prediction, allow retry.

**3. Recommendation.** **C.** The image is committed *before* inference runs, so a model
crash can never lose it. A `Prediction` row with `status='failed'` and the error message is
written; the image appears in the timeline marked "not analysed" and can be re-analysed later.

**4. Thesis fit.** Option A is the dangerous one: the device may already have deleted its SD
copy after a successful acknowledgement, so a later inference crash would destroy the only
copy. Option B makes failures invisible, so you would never know your model's real failure
rate — a number your evaluation chapter needs.

**5. What changes.** `Prediction.status` and `Prediction.error`. Ingestion commits before
inference. A retry path re-runs analysis on stored images.

**6. Finalize?** Not blocking. M4. The commit-before-inference ordering matters at M3.

---

## D-C8 · Projects with no images, and no trained model yet

**Label:** PROPOSED

**1. Problem.** Two empty states that will exist for most of the build. A newly created
project has no images. During M1–M3 there is no trained model at all. Both must be
first-class states, not errors.

**2. Options.** (A) Block project creation until a camera is paired. (B) Treat empty as an
error state. (C) Support both as normal states with explicit UI.

**3. Recommendation.** **C.**
- *No images:* status `Setup`. Progress reads "no data yet", not 0% — 0% falsely asserts
  nothing has been built. Timeline and stage breakdown render empty, not broken.
- *No model:* the system runs fully with inference disabled and clearly labelled. Uploads,
  GPS, timestamps, gallery, and timeline all work; progress reads "awaiting analysis".

**4. Thesis fit.** Practically necessary: without it, no frontend work can proceed until the
model is trained, which would serialise your entire schedule. It also avoids a demo failure —
an empty project is the first thing anyone sees after registering.

**5. What changes.** `load_predictor()` may return `None` and that is legal. Progress is
nullable and distinguishes "no data" from "zero". The UI needs empty states designed, not
improvised.

**6. Finalize?** **Effectively yes — assume C.** It shapes M2 and M3 and unblocks all
frontend work. Flag only if you disagree.

---

# Part D — Devices

## D-D7 · ESP32 upload protocol vs. dashboard real-time updates

**Label:** ✅ **RESOLVED — DECIDED** · ruled 2026-08-10 (supervisor guidance, user ratified)

> **Ruling.** **WebSocket for the device leg.** The camera cycles
> wake → capture → upload → deep sleep unattended, with no manual interaction, over a
> WebSocket connection. The dashboard leg is also WebSocket. Both legs stand.

**Provenance.** Supervisor guidance: a REST API will not work for the hardware camera if the
goal is automatic upload; WebSocket allows the camera to be left at the site and cycle
wake–capture–upload–deep sleep without manual input.

**1. Problem.** Which transport carries device → backend uploads. (The dashboard leg was never
in question — server-initiated push to an open browser is exactly what WebSocket is for.)

**2. Options considered.** (A) WebSocket both legs. (B) HTTP POST device, WebSocket dashboard.
(C) HTTP both.

**3. Outcome.** **A.** Both legs WebSocket.

**4. Note on the rationale — recorded so the decision rests on claims that hold.**

The decision is sound. One supporting claim is not: **HTTP/REST is technically capable of
unattended automatic upload from an ESP32** — an HTTP POST issued on wake is the most common
ESP32-CAM pattern, and "automatic" is a property of the firmware's wake/sleep cycle rather
than of the transport. Flagged only because a panel member familiar with ESP32 could challenge
it, and there are better arguments available. Use these instead:

1. **Bidirectional configuration push — the strongest argument.** Your requirement lets the
   owner set the capture schedule from the dashboard. That change must reach a device that is
   asleep almost all the time. Over a WebSocket the server pushes the new schedule and the
   server clock the moment the device connects; over plain HTTP the device must poll a
   separate config endpoint on every wake. The device genuinely does have something to
   receive — an earlier analysis in this file said otherwise and was wrong.
2. **Backlog bursts.** After an outage the device uploads many SD-buffered images at once. One
   persistent connection avoids a TLS handshake per image — a measurable battery saving on a
   powerbank-run device (see D-D5).
3. **Liveness.** A heartbeat gives Offline detection without polling, feeding the project
   status directly.
4. **Lower per-message overhead** across a burst.

**5. What changes.**
- CLAUDE.md's device WebSocket protocol **stands as specified**.
- **D-D1 applies:** authenticate in the first frame, never the query string — query strings
  are written to access logs in plaintext.
- Firmware needs a WebSocket client with reconnect and exponential backoff. Local SD deletion
  still happens **only** after an acknowledged upload (D-D5).
- The server must push schedule and clock on connect — this is now a required protocol
  feature, not an optional extra.
- The ingestion pipeline still sits behind a transport-independent service interface
  ([ARCHITECTURE.md §4.2](ARCHITECTURE.md)), so manual browser uploads and device uploads
  share one path.

**6. Finalize?** Resolved. Shapes all firmware work at M5.

---

## D-D1 · Device token transport

**Label:** PROPOSED

**1. Problem.** A long-lived pairing token in a URL query string is written to proxy and
server access logs in plaintext.

**2. Options.** (A) Query string. (B) `X-Device-Token` header. (C) First-frame authentication
if WebSocket.

**3. Recommendation.** **B** for HTTP, **C** if WebSocket is chosen. Never the query string.

**4. Thesis fit.** A one-line change that removes a genuine credential-leak path — cheap to
do and easy to point at in a security discussion.

**5. What changes.** Device auth reads a header. Firmware sets a header instead of building a
URL.

**6. Finalize?** Not blocking. M5. Follows whatever D-D7 decides.

---

## D-D2 · Image deduplication

**Label:** PROPOSED

**1. Problem.** A device that uploads successfully but loses the acknowledgement will re-send
the same file. Without dedupe, every dropped ack becomes a duplicate image, a duplicate
prediction, and a skewed progress average.

Note there are **two different duplicates**, and they need different handling:

- **Exact retry** — byte-identical file re-sent. Should be silently absorbed.
- **Near-duplicate** — the camera captured the same scene twice. Bytes differ (sensor noise
  alone guarantees it), so a content hash will not catch it. This is not necessarily an
  error — two cameras, or a deliberate double capture.

**2. Options.** (A) Filename uniqueness. (B) SHA-256 content hash, unique per project.
(C) Semantic key `(device_id, captured_at, photo_number)`. (D) Both B and C.

**3. Recommendation.** **D.** Content hash unique per project handles exact retries — a
re-upload returns the existing result rather than erroring, making the retry idempotent and
safe. The semantic key additionally catches a device re-sending after a clock-preserved
restart. Filenames alone are unreliable, since a wrong device clock (D-D4) can produce
colliding or contradictory names.

**4. Thesis fit.** Idempotent upload is what makes the offline-buffering requirement safe. If
retries create duplicates, the correct firmware behaviour (retry until acknowledged) actively
corrupts your data — and your progress averages with it.

**5. What changes.** `Image.content_hash` with `UNIQUE (project_id, content_hash)`, plus a
unique semantic key. Re-upload returns `200` with the existing record, not `409`.

**6. Finalize?** Not blocking M0. Needed at **M3**, before the first upload path exists —
retrofitting a unique constraint over dirty data is painful.

---

## D-D3 · GPS validation

**Label:** PROPOSED

**1. Problem.** The device reports coordinates. It is an unattended microcontroller in a
field; its GPS may have no fix, a bad fix, or a fix from somewhere else entirely.

**2. Options.** (A) Trust and store. (B) Reject implausible coordinates. (C) Validate against
the project location, store with a validity flag, and flag mismatches.

**3. Recommendation.** **C.** Compare against the project's registered location; accept within
a configurable radius; store outside-radius readings but flag them rather than discarding.
Handle "no fix" explicitly as null, not as `(0, 0)`.

**4. Thesis fit.** A camera reporting a location far from its site has been moved or stolen —
worth surfacing, and a nice unplanned benefit to mention. Silently storing `(0,0)` would place
sites in the Atlantic on your public map, which is exactly the kind of demo failure that
sticks in a panel's memory.

**5. What changes.** `Image.latitude`/`longitude` nullable, plus `gps_valid`. Validation radius
in config. Display falls back to the project location when a reading is absent.

**6. Finalize?** Not blocking. M5.

---

## D-D4 · Timestamps and clock drift

**Label:** PROPOSED

**1. Problem.** An ESP32 without NTP drifts, and loses its clock entirely on battery
replacement. Because the capture time appears **in the filename** and orders the timeline, a
wrong clock corrupts both — and your daily/weekly progress graph is only as good as its
ordering.

A second, separate hazard: a device in Asia/Manila and a server in UTC will disagree about
which *day* an evening capture belongs to.

**2. Options.** (A) Trust the device. (B) Use server receive time. (C) Store both, order by
device time, flag implausible drift, and sync the clock on every successful upload response.

**3. Recommendation.** **C.** Store `captured_at` (device-claimed) and `received_at` (server).
Order by `captured_at`. Flag when the gap exceeds a threshold. Return the server time in every
upload response so the device can correct itself. Store all timestamps **timezone-aware in
UTC**, converting to `Asia/Manila` only for display and reports.

**4. Thesis fit.** Option B looks safer but destroys the offline-buffering requirement — a
week of buffered images would all receive today's timestamp and collapse into a single point
on the timeline. Storing both keeps buffered uploads correctly placed in history while still
detecting a broken clock.

**5. What changes.** `Image.received_at` alongside `captured_at`; both tz-aware. A drift flag.
The upload response carries server time. The filename convention stays as specified but is no
longer the source of truth for ordering.

**6. Finalize?** Not blocking. M5. The tz-aware storage policy should be set at **M3**, when
the first timestamp column is created.

---

## D-D5 · Offline camera behaviour

**Label:** USER REQUIREMENT (buffer and retry) + NEEDS USER DECISION (SD-full policy)

**Provenance.** Your brief: the camera checks WiFi, stores locally to the microSD card, then
uploads when WiFi is available. That is fixed. Three consequences are undefined.

**1. Problem.**
- **What happens when the SD card fills?** With no connectivity for a long period, it will.
- **How long offline before the project is marked Offline?**
- **Does a large backlog flood the server and the AI pipeline?**

**2. Options for a full SD card.** (A) Stop capturing — preserves history, loses the present.
(B) Overwrite oldest — preserves the present, loses old images. (C) Reduce capture frequency
as the card fills.

**3. Recommendation.** **B**, plus: delete a local file only after an acknowledged upload;
replay backlog oldest-first; rate-limit backlog uploads so a week's catch-up does not saturate
inference; mark a project Offline after `PROJECT_OFFLINE_AFTER_MISSED_CAPTURES` missed cycles.

Overwrite-oldest is right because the oldest images are the ones most likely already uploaded,
and recent progress is what the system exists to report.

**4. Thesis fit.** Card exhaustion is the single most likely field failure in a long
deployment, and "what happens when it fills up?" is an obvious demo question. Having an
answer — with a stated rationale — is worth more than the code it takes.

**5. What changes.** Firmware gains a ring-buffer policy and a rate-limited backlog replay.
Backend accepts out-of-order historical timestamps (depends on D-D4 storing device time).
Status derivation uses the missed-cycle threshold already in `.env`.

**6. Finalize?** Not blocking M0. Needed for firmware at M5. **The SD-full policy is yours to
confirm** — it is a data-loss tradeoff, not a technical one.

---

## D-D6 · Unpairing

**Label:** PROPOSED

**1. Problem.** What happens to uploaded images when a camera is unpaired, and can a device be
re-used on another project?

**2. Options.** (A) Delete the device and its images. (B) Deactivate; images stay with the
project. (C) Transfer images with the device.

**3. Recommendation.** **B.** Unpairing revokes the token immediately and marks the device
inactive. Images already uploaded remain with the project — they are project history, not
device property. Re-use on another project issues a new token and a new device record.

**4. Thesis fit.** Matches your requirement that pairing lasts the project timeline and can be
undone by the owner, without punching a hole in the project's history. Option A would let an
unpair silently erase a project's timeline.

**5. What changes.** `Device.is_active` plus token revocation. `Image.device_id` stays valid
and nullable-safe. Historical aggregation excludes inactive devices from *current* progress
but keeps their images in the timeline.

**6. Finalize?** Not blocking. M5.

---

## D-D9 · Firmware location

**Label:** PROPOSED

**1. Problem.** The repository has no home for ESP32 code.

**2. Options.** (A) `firmware/` in this repository. (B) A separate repository. (C) Outside
version control.

**3. Recommendation.** **A.** The device contract and the backend that serves it must version
together.

**4. Thesis fit.** One repository is one artefact to submit, archive, and reference. Splitting
them is how the upload contract and its server silently drift apart — and C risks losing the
hardware work entirely, since the project is currently not under version control at all.

**5. What changes.** A top-level `firmware/` directory with its own README and the pairing
contract documented alongside the backend that implements it.

**6. Finalize?** Not blocking. M5, but create the directory at M0 so firmware work is never
done outside the repo.

---

# Part A — Access, Ownership, Lifecycle

## D-A1 · Account role vs. project role

**Label:** PROPOSED

**Provenance.** Your brief requires a role at registration (manager, project handler,
engineer, home owner) *and* separately requires collaborators with relationships
(collaborator/editor/engineer/viewer/employee/manager). Both are requirements. Whether they
are the same mechanism is the open question.

**1. Problem.** If the registration role grants permissions, anyone can self-assign "manager"
at sign-up and escalate. If it is descriptive, authorization must come from somewhere else.

**2. Options.** (A) One role, used for both. (B) Two separate concepts — account role is
descriptive, project membership role is authoritative. (C) Account role sets defaults for
project roles.

**3. Recommendation.** **B.** `User.account_role` is profile metadata and is **never** read
for an authorization decision. `ProjectMember.role` is the sole input to permission checks.

**4. Thesis fit.** Option A is a textbook privilege-escalation flaw and a self-inflicted wound
in a security discussion. B is one extra column and makes both of your requirements work as
stated: a home owner can be a *manager* on their own project; an engineer can be a *viewer* on
someone else's.

**5. What changes.** Two fields, two enums, one permission module reading only the second.

**6. Finalize?** Not blocking M0. **Needed at M1** — every permission check depends on it.

---

## D-A2 · Permission matrix per project role

**Label:** **NEEDS USER DECISION**

**1. Problem.** Your brief lists roles — collaborator, editor, engineer, viewer, employee,
manager — but not what each may do. Every authorization check depends on the answer, and
retrofitting is expensive.

**2. Options.** The proposed matrix is in [PRODUCT_SPEC.md §1.B.6](PRODUCT_SPEC.md). Three
specific cells need your ruling:

| Question | Proposed | Alternative |
|---|---|---|
| Do **editor** and **engineer** differ at all? | Currently identical rights | Collapse to one permission level with two display labels |
| Can **manager** add members? | No — owner only | Yes, managers manage people |
| Can **employee** upload images? | No | Yes — field staff photograph the site |

**3. Recommendation.** Collapse editor/engineer into one permission level exposed as two
labels, unless you want them to differ — inventing artificial differences to justify separate
roles produces a matrix nobody can remember. Keep member management owner-only. Allow
employee upload only if field staff are expected to contribute photos.

**4. Thesis fit.** A small, explicable matrix demonstrates deliberate access-control design.
Six roles with overlapping undefined rights invites the question "what is the difference
between an editor and an engineer?" — which you should be able to answer in one sentence.

**5. What changes.** `core/permissions.py` and a table-driven test with one case per cell.

**6. Finalize?** **Yes — before M1.** It is the schema and the test matrix.

---

## D-A3 · Ownership transfer and account deletion

**Label:** ✅ **RESOLVED — USER DECISION** · ruled 2026-08-10

> **Ruling.** Four rules:
> 1. User accounts are **soft-deactivated**, never immediately hard-deleted.
> 2. A project owner **can transfer ownership** to an existing project member.
> 3. A user **cannot be hard-deleted while they still own projects** — transfer first.
> 4. Existing project history and attribution are **preserved** in all cases.

### 1. Problem (as decided)
`Project.owner_id` is non-nullable. Deleting a user would either cascade their projects away —
destroying collaborators' work — or fail outright.

### 2. Options considered
(A) Block deletion while projects are owned. (B) Transfer, then delete. (C) Cascade delete.
(D) Soft-delete the user, projects keep the reference.

### 3. Outcome
**D + B + A combined**, as ruled above. Option C is explicitly rejected: one person leaving
must never destroy a shared project, and deleted images would retroactively change past
progress figures the AI had already computed.

### 4. What this fixes for the schema
It settles **foreign-key `ondelete` behaviour across the whole schema** — the reason this had
to be decided before M1. Nothing cascades from `User`:

| Reference | Behaviour |
|---|---|
| `Project.owner_id → User` | never cascades; blocked while projects are owned |
| `Image.uploaded_by_id → User` | survives independently; attribution retained |
| `ProjectMember.user_id → User` | membership removable; content untouched (D-A4) |
| `Project.approved_by_id → User` | retained — an approval record must not lose its approver |

### 5. What changes at M1
- `User.is_active` (already specified) becomes the deactivation flag
- A `POST /projects/{id}/transfer-ownership` endpoint, owner-only, target must already be a member
- Account deletion is a guarded flow that refuses while `owner_id` references exist
- Deactivated users: cannot log in; their name still renders on historical content

### 6. Status
Resolved. Implement at M1.

---

## D-A4 · Member removal and attribution

**Label:** PROPOSED

**1. Problem.** When a member is removed, what happens to images and remarks they created?

**2. Options.** (A) Delete their content. (B) Keep content, keep attribution. (C) Keep
content, anonymise attribution.

**3. Recommendation.** **B.** Removal revokes *access*, not authorship. Content belongs to the
project.

**4. Thesis fit.** Option A means removing a collaborator silently deletes part of the
project's history — including images the AI used to compute progress, which would retroactively
change past figures.

**5. What changes.** `ProjectMember` rows are removable; `uploaded_by_id` references survive
independently and must not cascade.

**6. Finalize?** Not blocking. M7, but the FK behaviour is set at M1.

---

## D-A5 · Profile visibility vs. project visibility

**Label:** PROPOSED

**Provenance.** Both toggles are your requirements: a project is public or private, and an
account can be private ("This account is private"). Whether the two *interact* is not stated.

### 1. Problem
There is one concrete interaction to resolve. Your public homepage feed names the project
handler for each construction. If an owner sets their **profile** private but leaves a
**project** public, does their name still appear in the feed?

### 2. Options

| | Approach | Effect |
|---|---|---|
| A | Fully independent axes | Public project stays public; handler's name shows but is not a link |
| B | Private profile hides the name too | Feed shows the project with no handler attributed |
| C | Private profile forces all their projects private | One toggle silently changes the visibility of every project |

### 3. Recommendation
**A**, with one refinement: show the handler's name as plain text rather than a link when the
profile is private. Your brief requires the feed to identify the project handler, so removing
the name entirely would weaken a stated requirement — but a private profile should not be
*navigable*.

**Object to this if you disagree** — B is equally defensible if you read "private account" as
"my name does not appear publicly at all."

### 4. Why it suits a thesis prototype
C is the dangerous one: a single profile toggle silently unpublishing several projects is a
surprising side effect, and surprising side effects in access control are hard to defend. A
and B are both explicable in one sentence; C requires a diagram.

### 5. What changes
The public serializer emits `handler_name` always, and `handler_url` only when the profile is
public. No schema change either way.

### 6. Finalize before implementation?
Not blocking. Needed at **M2** when the public project schema is written.

---

## D-A7 · Project deletion vs. deactivation

**Label:** ✅ **RESOLVED — USER DECISION** · ruled 2026-08-10

> **Ruling.** Projects are **archived, never permanently deleted.** Soft archival, such that:
> - project data remains intact
> - images and predictions remain available
> - collaborators' history is preserved
> - the owner can **restore** an archived project
>
> **There is no hard-delete path for projects.**

### 1. Problem (as decided)
Whether a project could be destroyed, and whether every query would need an archive filter.

### 2. Options considered
(A) Hard delete. (B) Soft archive — hidden, restorable. (C) Archive only, no deletion at all.
(D) Archive with hard delete after a grace period.

### 3. Outcome
**C.** Archive only. Stronger than the original recommendation (B) — no deletion path exists,
so there is no route by which a project's history can be lost.

Note this is distinct from the *Inactive* project **status**, which is a derived condition (no
progress for a while) computed on read. Archiving is a deliberate owner action; Inactive is an
observation. Both exist and mean different things.

### 4. What changes at M1
- `Project.archived_at` (nullable timestamp) — **added at M1**, even though the UI lands later.
  Retrofitting an archive filter across every existing query is far more expensive.
- Every listing repository filters `archived_at IS NULL` by default
- Archived projects disappear from listings, search, and the public feed
- `POST /projects/{id}/archive` and `/restore`, both owner-only (see D-A2)
- Devices on an archived project stop accepting uploads; the token is not revoked, so restore
  is clean

### 5. Why this is the safer answer for a thesis
Irreversible deletion during a live demonstration is a category of failure worth designing out
entirely. It also protects your own development and test data.

### 6. Status
Resolved. Column added at M1; endpoints when the UI needs them.

---

# Part F — Public Surface

## D-F3 · Which project fields are public

**Label:** **NEEDS USER DECISION**

**Provenance.** Your brief says *"all info that are set public by the publisher/project owner
is seen by the public users."* That phrasing is ambiguous between two quite different designs.

**1. Problem.** Does "set public" mean a single project-level toggle, or per-field control over
what is published?

**2. Options.**

| | Approach | Cost |
|---|---|---|
| A | One toggle; a fixed, documented set of public fields | Simple; owner cannot publish progress while hiding the deadline |
| B | Per-field visibility flags | Matches the literal wording; multiplies UI, schema, and every serializer |
| C | One toggle now, with the public field set defined in one place so B remains possible | Simple now, extensible later |

**3. Recommendation.** **C.** One `is_public` toggle for v2. Define the public field set
**once**, in a single public serializer — so per-field control later means changing one
module, not auditing every endpoint.

Proposed public set: name, intended use, location text, approximate GPS (see D-F4), progress,
stage breakdown, timeline, status, latest image + its timestamp, and the handler's name
(linked only if their profile is public). **Never public:** device tokens, device list, member
list, emails, exact coordinates, reference assets, reports, and remarks not explicitly marked
public.

**4. Thesis fit.** Option B is a lot of surface area for a prototype and multiplies the ways
private data can leak — each flag is another chance to get a serializer wrong. One toggle with
a single audited serializer is far easier to verify, and verification is the part that matters.

**5. What changes.** One `PublicProjectSchema` that is the *only* path to unauthenticated
output, with a test asserting on its serialized payload.

**6. Finalize?** **Before M2**, when the project schema is written.

---

## D-F4 · Public GPS precision

**Label:** **NEEDS USER DECISION** — a safety judgement, not a technical one

**Provenance.** Your brief requires public GPS location and a clickable link to the site
location. The requirement stands; only the *precision* is open.

**1. Problem.** The public feed would publish, together: exact coordinates of a construction
site, photographic evidence of its stage and what materials are on it, and — through the
capture schedule and timestamps — a strong signal of when nobody is there.

Individually harmless. Combined, that is a targeting profile for an unfinished, frequently
unattended site. Construction sites are common theft targets.

**2. Options.**

| | Approach | Effect |
|---|---|---|
| A | Exact coordinates public | Fully meets the requirement; maximum exposure |
| B | Rounded to ~neighbourhood precision (≈2–3 decimal places) publicly; exact for members | Map link still works and lands in the right area |
| C | Owner chooses per project, defaulting to approximate | Most flexible; one more decision for the owner |
| D | Location text only, no map link publicly | Weakens a stated requirement |

**3. Recommendation.** **B or C.** Publish approximate coordinates, keep exact ones for
members, and keep the "open in maps" link pointing at the approximate location. Do not publish
the capture schedule publicly.

**4. Thesis fit.** Your requirement — visitors can see where a construction is and open it on a
map — is fully satisfied at neighbourhood precision. Nobody browsing a public feed needs
metre-level accuracy. Being able to say "we deliberately reduced public location precision
because publishing exact coordinates alongside occupancy patterns creates a security risk" is
a *credit-earning* answer in an ethics or limitations section. It is also the kind of thing a
panel may raise unprompted, and you want to have already answered it.

**5. What changes.** The public serializer rounds coordinates; the member serializer does not.
The map link template consumes whichever it is given. If C, `Project` gains a precision
preference.

**6. Finalize?** Not blocking M0. **Before M6.** But it is your call and it should be a
deliberate one, not a default.

---

## D-F1 · Public WebSocket

**Label:** PROPOSED

**1. Problem.** An earlier draft proposed `ws/public` for anonymous homepage updates. Is it
needed?

**2. Options.** (A) Build it. (B) Poll. (C) Neither — plain page loads.

**3. Recommendation.** **C, dropping the endpoint.** Anonymous visitors do not need sub-second
updates. An unauthenticated socket is extra attack surface — and specifically a channel that
could be mis-subscribed to a private project — for no user benefit.

**4. Thesis fit.** Removes a component you would otherwise have to secure, test, and justify.
The real-time requirement is about the *owner's* dashboard, which is authenticated.

**5. What changes.** `ws_public.py` is removed from CLAUDE.md's route list. `ConnectionManager`
loses its public-broadcast path.

**6. Finalize?** Not blocking. M6.

---

## D-F2 · Search implementation

**Label:** PROPOSED

**1. Problem.** Your brief requires search across owners, locations, and project names.

**2. Options.** (A) SQL `ILIKE`. (B) PostgreSQL full-text. (C) External search service.

**3. Recommendation.** **A.** `ILIKE` with sensible indexing, three result types. Revisit only
if result quality proves inadequate.

**4. Thesis fit.** Search is not the contribution. C would add infrastructure to deploy,
document, and defend for no thesis value. Note `ILIKE` is PostgreSQL-specific — keep the query
in a repository method so the SQLite dev path can differ.

**5. What changes.** One search repository, three query methods, private projects excluded
entirely; private *profiles* returned but rendered as "This account is private" per your brief.

**6. Finalize?** Not blocking. M6.

---

# Part E / G — Storage and Reporting

## D-E1 · Image storage backend

**Label:** PROPOSED

**Problem.** Where do image files live? **Options.** Filesystem / object storage / database
blobs. **Recommendation.** Filesystem, content-addressed, behind a storage service interface.
**Thesis fit.** No cloud dependency to fund, configure, or explain; the interface keeps object
storage available later. Database blobs would bloat backups and slow every query.
**Changes.** `ImageStorageService`; client filenames never become paths (traversal).
**Finalize?** Not blocking. M3.

## D-E5 · Deployment target and device reachability

**Label:** **NEEDS USER DECISION** — practical blocker for the hardware demonstration

### 1. Problem
An ESP32 on a construction site opens a WebSocket to *what address*? A backend running on a
laptop at `localhost` is unreachable from the field. This is unaddressed in every document, and
it gates M5 entirely.

Compounding it: `wss://` requires TLS, and ESP32 certificate validation is fiddly enough that
it is commonly disabled — a shortcut that would have to be defended.

### 2. Options
(A) Public VPS with a domain and a real certificate. (B) Tunnel (cloudflared / ngrok) to a
local machine. (C) Device and server on the same LAN — a site router or a phone hotspot.
(D) Cloud platform.

### 3. Recommendation
**C for development, B for demonstration, A if the deployment must outlive the thesis.**

A LAN setup removes TLS and reachability from the picture entirely while firmware is being
written. A tunnel gives a real public `wss://` endpoint with a valid certificate for the demo,
without paying for or maintaining a server.

### 4. Why it suits a thesis prototype
The camera must be demonstrated working unattended. Discovering during the demonstration that
it cannot reach the backend is a category of failure worth spending an hour to prevent. Option
B in particular provides a trusted certificate, avoiding the disable-verification shortcut.

### 5. What changes
The device needs a configurable endpoint (alongside its pairing token), a documented network
setup, and a firmware TLS strategy. `.env` needs a public base URL distinct from the dev one.

### 6. Finalize before implementation?
Not before M0. **Before firmware work begins at M5** — and worth confirming early, since option
A has procurement lead time.

---

## D-E4 · Project status computed or stored

**Label:** PROPOSED

**Problem.** Status depends on time — a project becomes Offline by the *absence* of events.
**Options.** Computed on read / stored + scheduler / hybrid. **Recommendation.** Computed on
read. **Thesis fit.** A stored status needs a background scheduler purely to keep itself
honest; a computed one cannot go stale, and status is cheap to derive. **Changes.**
`StatusService`; no status column. **Finalize?** Not blocking. M7.

## D-G1 · Report generation sync or async

**Label:** PROPOSED

**Problem.** Do reports block the request? **Options.** Synchronous stream / job queue.
**Recommendation.** Synchronous. **Thesis fit.** Volumes are small; a queue means a broker and
a worker to deploy and defend. **Changes.** Streaming response. **Finalize?** No. M8.

## D-G2 · Reports spanning multiple model versions

**Label:** PROPOSED

**Problem.** A three-month report may contain predictions from two models, whose numbers are
not directly comparable. **Options.** Ignore / annotate each figure with its model version and
flag version boundaries / re-predict everything with the current model.
**Recommendation.** Annotate and flag. **Thesis fit.** Re-predicting rewrites history and
invalidates every previously reported figure (D-C5). Silently mixing versions undermines the
report's credibility; handling it explicitly is the kind of rigour that earns credit.
**Changes.** Report queries join `AIModel`; a header notes any version boundary in range.
**Finalize?** No. M8.

---

## Resolved

Entries stay in place with their rationale; this is the index.

| ID | Ruling | Label | Date |
|---|---|---|---|
| D-C3 | Object detection **is** in scope for v2 — part of the stated research contribution | USER REQUIREMENT | 2026-08-10 |
| D-D7 | **WebSocket** for the device leg (and the dashboard leg) | DECIDED | 2026-08-10 |
| D-B10 | **Detection-first evidence pipeline**; overlapping stages; evidence aggregation, not classification | USER REQUIREMENT | 2026-08-10 |
| D-B2 | ⚠️ **Superseded** by D-B10 — resolved structurally, not by ruling | — | 2026-08-10 |
| D-B8 | Stage 2 is **Structural**, not "Framing". Four stages × 20% = 80% AI max + 20% manual | USER DECISION | 2026-08-10 |
| D-A3 | Soft-deactivate accounts; owner may transfer ownership to a member; no hard delete while owning projects; history and attribution preserved | USER DECISION | 2026-08-10 |
| D-A7 | Projects are **archived, never deleted**. Data, images, predictions and collaborator history retained; owner can restore | USER DECISION | 2026-08-10 |
