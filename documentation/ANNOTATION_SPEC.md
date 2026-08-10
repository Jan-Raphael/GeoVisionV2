# GeoVision V2 — Dataset Annotation Specification

> ## Status: **PROPOSED** — awaiting approval (D-C10)
>
> This is a draft for you to approve, edit, or reject. **It is not a requirement.** Nothing
> here is settled until you say so. Once approved it becomes the contract that annotators work
> from and that the evidence rubric (D-B9) is built against.
>
> **Canonical for:** the element class list, geometry per class, and labelling rules.
> **Depends on:** [ARCHITECTURE.md §5](ARCHITECTURE.md) (detection-first pipeline, D-B10).

---

## 1. What this has to satisfy

The detector's output feeds a deterministic rubric that scores four stages independently
(0–20% each). So the class list is not "things that exist on a construction site" — it is
**the evidence the rubric needs, that a fixed exterior camera can actually see.**

Three filters every candidate class must pass:

| Filter | Rejects |
|---|---|
| **Visible from a fixed exterior viewpoint** | interior work, foundations once backfilled, anything inside the envelope |
| **Large enough at capture distance** | rebar ties, bolts, fasteners, small fixtures |
| **Persistent across capture cycles** | momentary events — a concrete pour lasting three hours will never appear in a once-daily capture |

That third filter is the one most often missed. **Classes must be persistent *states*, not
*events*.** "Formwork installed" is a good class; "pouring concrete" is not.

---

## 2. Design principles

**Annotate what is visually distinct, not what is semantically meaningful.** If two classes
cannot be told apart reliably in a photograph, merge them and let the rubric disambiguate using
other evidence. Semantically clean classes that annotators confuse produce a worse dataset than
coarser classes they apply consistently.

**Discrete vs. continuous decides the geometry.**

- *Discrete* elements matter as a **count** — "6 of 8 columns". A box suffices.
- *Continuous* elements matter as **extent** — "the walls are 70% up". A box measures this
  badly: an axis-aligned box round a sloped roof includes large background regions, so coverage
  is overestimated and varies with viewing angle. These need **polygons**.

**Transient elements invert.** Formwork, scaffolding, and shoring appear *during* a stage and
are removed when it completes. The rubric must read their *disappearance* as progress, so they
are flagged here and must never be treated as presence-only evidence.

---

## 3. ⚠️ Training format — read before annotating anything

**YOLOv8-seg requires segmentation labels for every instance.** You cannot train one model on a
mix of box-labelled and polygon-labelled classes. Discovering this after annotation is a
project-derailing surprise, so:

> **Annotate boxes as 4-point rectangular polygons.** A box is a valid polygon; a polygon is
> not derivable from a box. Everything is stored in segmentation format, one model trains on
> all classes, and for discrete classes the mask is simply ignored — only the count is used.

This keeps the single-detector architecture (D-C1) intact while spending polygon effort only
where coverage actually drives a score. Bounding boxes for any class can always be derived from
the polygons later; the reverse is impossible.

---

## 4. Core class list — 15 classes

`Geom` = what you draw. `Evidence` = what the rubric consumes. `T` = transient.

### Foundation

| Class | Geom | Type | Evidence | T | Notes |
|---|---|---|---|---|---|
| `excavation` | box | discrete-ish | presence | ✅ | Open earth, trench, or pit. Disappears once backfilled |
| `rebar_mat` | **polygon** | continuous | coverage | ✅ | Exposed reinforcement grid before pour. Coverage is the key foundation signal |
| `formwork` | box | — | presence | ✅ | Timber/metal forms. Removal after curing is evidence of *advance* |
| `concrete_slab_ground` | **polygon** | continuous | coverage | — | Poured slab **at or near ground level** |

### Structural

| Class | Geom | Type | Evidence | T | Notes |
|---|---|---|---|---|---|
| `column` | box | discrete | **count** | — | Vertical members. Countable → benefits most from the expected-quantities input (D-C12) |
| `wall_masonry` | **polygon** | continuous | coverage | — | Bare CHB/block — visible block pattern and mortar lines |
| `floor_slab_elevated` | box | discrete | **count** | — | Slabs **above ground level**. Count ≈ storeys completed |
| `scaffolding` | box | — | presence | ✅ | Trace the outer envelope. Presence per face; removal signals finishing complete |

### Roofing

| Class | Geom | Type | Evidence | T | Notes |
|---|---|---|---|---|---|
| `roof_framing` | box | — | presence | ✅ | Exposed trusses/purlins before covering |
| `roof_sheet` | **polygon** | continuous | coverage | — | Installed roofing. **The** roofing signal — coverage drives the whole stage |

### Finishing

| Class | Geom | Type | Evidence | T | Notes |
|---|---|---|---|---|---|
| `wall_plaster` | **polygon** | continuous | coverage | — | Rendered/skim-coated — smooth, uniform grey, no block pattern |
| `wall_paint` | **polygon** | continuous | coverage | — | Painted — colour or white, uniform |
| `window` | box | discrete | **count** | — | **Installed** glazing/frame only. An empty opening is not a window |
| `door` | box | discrete | **count** | — | **Installed** door leaf or frame only |

### Activity (not stage evidence)

| Class | Geom | Type | Evidence | T | Notes |
|---|---|---|---|---|---|
| `worker` | box | discrete | count | — | Indicates *activity*, **not progress**. Feeds the Inactive status check, never a stage score |

**Totals: 6 polygon classes, 9 box classes.** The expensive work is concentrated exactly where
coverage drives a score.

---

## 5. The wall class family — the one that needs care

`wall_masonry`, `wall_plaster`, and `wall_paint` are three **states of the same physical
surface**, and this is deliberate: as a wall progresses, its region changes class, and the
coverage split across the three tells you finishing progress directly.

> **Rule: label the outermost visible finish state, once.** A painted wall is `wall_paint`
> only — never also `wall_plaster` or `wall_masonry` underneath. The three must never overlap
> on the same region.

Distinguishing them:

| | Appearance |
|---|---|
| `wall_masonry` | Visible block pattern, mortar lines, grey and uneven |
| `wall_plaster` | Smooth, uniform grey/cement, no block pattern |
| `wall_paint` | Uniform colour or white, visibly coated |

If you genuinely cannot tell plaster from paint at capture distance — a plausible outcome for
white paint on grey plaster — **merge them into one `wall_finished` class** rather than guessing.
Consistency beats granularity. Flag it and the rubric will adapt.

---

## 6. Optional extension classes — do NOT annotate yet

Deferred to keep the initial budget viable. Add only if the core set proves insufficient, and
only as a **new dataset version** (D-C4).

`beam` · `shoring_props` · `crane_or_lift` · `fascia_gutter` · `material_stack` ·
`vehicle_equipment` · `exterior_fixture`

Each was cut for a reason: too thin to detect at distance, too rare on residential sites, too
hard to annotate consistently, or evidence the rubric does not need.

---

## 7. Labelling rules

1. **Annotate only what is visible.** Never infer an element you know is there but cannot see.
2. **Occlusion:** annotate the visible portion only. Do not complete a shape behind an obstruction.
3. **Installed means installed.** `window` and `door` mean a fitted unit, not an opening.
4. **Ground vs. elevated:** `concrete_slab_ground` is at or near ground level;
   `floor_slab_elevated` is above it. Use the ground line in frame as the boundary.
5. **Minimum size:** skip instances smaller than ~20 px on the long edge — too small to learn from.
6. **When unsure between two classes, skip the instance.** A missing label costs less than a
   wrong one, which actively teaches the model an error.
7. **Never annotate** reflections, shadows, or buildings on signage/hoardings/other sites.
8. **Transient elements** are labelled whenever visible. Never infer removal — absence is
   recorded by the *lack* of a label, which is what the rubric reads.
9. **Polygons trace the actual extent**, not a convenient rectangle. That is the entire reason
   those six classes are polygons.
10. **One class per region.** Especially in the wall family (§5).

---

## 8. Image-level labels — required alongside

Detection labels alone cannot validate the system. Two additional passes:

### 8a. Stage-completion ground truth — REQUIRED (D-C11)

Per image (or per site visit), an expert records each stage:

```
Foundation:  not started | in progress | complete      (or 0–100%)
Structural:  not started | in progress | complete
Roofing:     not started | in progress | complete
Finishing:   not started | in progress | complete
```

**Without this the rubric cannot be calibrated or evaluated at all.** Element annotation
teaches the detector to find rebar; it says nothing about whether "rebar covering 40% of the
frame" means foundation is 55% done. That mapping is the rubric, and this is its only ground
truth.

**Have two people label an overlapping subset independently.** The agreement between them is
the noise floor of the task — system error below it is not failure, and you can prove it.

⚠️ Stage names here depend on **D-B8** (Framing vs. Structural). Settle it before this pass
begins; renaming after labelling means a migration or two names for one concept.

### 8b. Frame validity — only if D-C9 keeps ResNet18

```
usable | too dark | blurred | lens obscured | scene occluded | wrong view
```

Seconds per image. Do not start until D-C9 is ruled.

---

## 9. Dataset split — PROPOSED, and easy to get wrong

**Split by SITE, never randomly.** Images from one site on consecutive days are near-duplicates.
A random split puts near-identical frames in both train and test and inflates every metric,
sometimes dramatically — a result that will not survive scrutiny.

Record `site_id` and `captured_at` in the manifest so the split is reproducible. Hold out whole
time periods as well as whole sites where the data allows.

---

## 10. Budget and sequencing

Planning estimates, not commitments — they depend heavily on image complexity:

| | Estimate |
|---|---|
| Instances per class for usable performance | ~300–500 |
| Images needed (multiple instances each) | ~800–1,500 |
| Time per image (mixed box + polygon) | ~2–4 min |
| **Total element annotation** | **~40–100 hours** |
| Stage-completion GT (subset, 2 annotators) | ~10–20 hours |

### Run a calibration round first

**Before scaling, have two people independently annotate the same ~50 images.** Compare, find
where the guide is ambiguous, fix it, then scale. This costs a day and routinely saves weeks —
discovering that two annotators interpreted `wall_plaster` differently after 1,000 images means
re-reviewing all of them.

---

## 11. What still needs your decision

| | Question |
|---|---|
| **D-C10** | Approve, edit, or reject this class list and the hybrid geometry split |
| **D-B8** | "Framing" or "Structural"? Blocks §8a |
| **D-C9** | Does ResNet18 stay? Determines whether §8b happens |
| **D-C11** | Is expert stage-completion GT (§8a) obtainable? If not, the evaluation strategy must change |
| — | Can plaster and paint be distinguished at your capture distance (§5)? |

**If you approve only one thing, approve the class list and geometry (§4).** That is what
annotation is blocked on today.
