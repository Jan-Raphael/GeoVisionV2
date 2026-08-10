---
type: blockers
updated: 2026-08-10
canonical: documentation/DECISIONS.md
---

# Open Questions

The **12** items awaiting a user ruling, plus contradictions found but deliberately unresolved.

> **Claude Code: do not implement anything that depends on an item here.** Do not pick a
> default and proceed. Raise it, then work on something unblocked.
>
> **M0 is blocked by none of these** and can start immediately.

---

## 🔥 Blocks annotation, which is happening now

### D-C10 · Boxes or polygons? And the final element class list

**The most urgent open item.** Both must be fixed *before* mass labelling — changing either
invalidates work already done.

> 📄 **Draft ready for approval: `documentation/ANNOTATION_SPEC.md`** — 15 core classes,
> 6 polygon / 9 box, labelling rules, budget, calibration procedure. Approve, edit, or reject.

**Coverage fraction** is what distinguishes "a wall exists" from "the walls are 70% up" — the
project's core claim. An axis-aligned **box measures extent badly**: a box round a sloped roof
includes large background regions, so coverage is overestimated and varies with viewing angle.
**Segmentation** measures it properly.

**Recommended: hybrid** — polygons for *continuous* elements (slab, walls, roof sheeting, rebar
mat, formwork), boxes for *discrete* ones (columns, windows, doors, workers, equipment). This
requires declaring each class `discrete | continuous` **before** annotating, which is also what
the aggregation layer needs.

### D-B8 · "Framing" or "Structural"?

The clarified pipeline says **Structural**; `.env.example` and older docs say **Framing**. Stage
names are stored as strings, so renaming after data exists means a migration or two names for
one concept. **Free now, costly later.** Affects stage-completion labelling.

### D-C9 · Does ResNet18 stay, and in what role?

Stage classification is **redundant** under the detection-first pipeline — it would be a second,
disagreeing source of truth for a number the evidence layer already computes.

The one non-redundant role is a **frame-validity gate** (dark / blurred / obscured / occluded /
wrong view), which prevents bad frames from reading as progress *regression*. But much of that
is solvable classically with no model at all. **Dropping it entirely is legitimate.**

Needs your call because a submitted research proposal may commit to a classification component —
in which case a documented *cross-check* role is the honest way to honour it. Determines whether
frame-validity labelling is needed.

### D-C11 · Evaluation methodology and ground truth

**There is no natural ground truth for "62% built."** Detection can be scored against
annotations; progress cannot, unless ground truth is deliberately created.

Recommended: present the rubric as the **definition** of progress, and collect **expert
stage-completion labels** on a sample to measure how closely the system's measurement matches an
expert's. Add **inter-rater agreement** to establish the human noise floor — error below it is
not failure.

Decide alongside D-C10: it determines whether stage-completion labelling must run in parallel
with element annotation. Retrofitting expert labels months later, once sites have moved on, may
be impossible.

### D-B9 · The stage evidence rubric

The weighted indicator table **is the system's definition of progress**. It needs
construction-domain knowledge, not engineering. Weights can be provisional until M4, but the
**element class list it depends on is urgent** (D-C10).

Background for all five: [[AI-Architecture]], [[Dataset-and-Model-Strategy]].

---

### ⚠️ D-B2 is no longer open

The old confidence-vs-progress question was **superseded, not answered**, by the detection-first
pipeline. Independent per-stage scores make `Finishing = 20/20` directly expressible, so the
60%-saturation problem and the proposed terminal `Complete` class both dissolve. **Do not label
a `Complete` class.**

---

## Needed before M1 — these shape the database schema

### D-A2 · Permission matrix per project role
Three specific cells need a ruling: do **editor** and **engineer** differ at all (currently
identical)? Can **manager** add members (currently owner-only)? Can **employee** upload
(currently no)?

### D-A3 · Ownership transfer and account deletion
`Project.owner_id` is non-nullable. If a user deletes their account, their projects either
cascade away — destroying collaborators' work — or deletion fails. Determines foreign-key
`ondelete` behaviour across the schema.

### D-A7 · Project deletion vs. soft archive
Hard delete destroys images, predictions, and collaborators' history irreversibly. Also decides
whether every query needs an archive filter — cheap now, expensive to retrofit.

---

## Needed before M2

### D-F3 · Which project fields are public
Your brief says *"all info that are set public by the publisher/project owner"* — ambiguous
between a **single project-level toggle** and **per-field visibility control**. Recommended:
one toggle, with the public field set defined in a single serializer so per-field control
stays possible later.

---

## Needed before M5 / M6

### D-E5 · Deployment target and device reachability
An ESP32 on a construction site opens a WebSocket to *what address*? A backend on a laptop at
`localhost` is unreachable from the field. Compounding it, `wss://` needs TLS and ESP32
certificate validation is fiddly enough that it is commonly disabled — a shortcut that would
have to be defended. Recommended: LAN for development, a tunnel for the demonstration, a VPS if
it must outlive the thesis. **Discovering this during the demo is the failure mode to avoid.**

### D-D5 · SD-card-full policy
With no connectivity for long enough, the card **will** fill. **Overwrite oldest** (lose old
history, keep the present) or **stop capturing** (keep history, lose the present)?
A data-loss tradeoff, not a technical one.

### D-F4 · Public GPS precision
The public feed would publish exact coordinates + photos showing what is on site + a schedule
implying when nobody is there. Individually harmless; combined, a targeting profile for an
unattended construction site. Recommended: approximate coordinates publicly, exact for
members. Your requirement (visitors can see the location and open a map) is fully satisfied at
neighbourhood precision. **A safety judgement — yours to make deliberately.**

---

## Contradictions found — recorded, NOT resolved

Discovered during analysis and vault construction. **None have been silently fixed.**

### C-1 · `PRODUCT_SPEC.md` and `CLAUDE.md` were written by Claude, not by the user
They transcribe the user's brief but **interleave stated requirements with proposals made on
the user's behalf**. Proposed, not requested: the confidence-scaled progress formula, the
monotonic clamp, status precedence, the offline/inactive distinction, camera weighting,
`ws_public`. Each is now individually tracked in `DECISIONS.md`.
**Matters for the thesis:** the user should be able to say which design choices are theirs.

### C-2 · The device WebSocket rationale is technically inaccurate
The supervisor's supporting claim — *"REST API won't work for automatic upload"* — does not
hold: an unattended HTTP POST on wake is the standard ESP32-CAM pattern, and "automatic" is a
property of the firmware's sleep cycle, not the transport. **The decision (WebSocket) stands
and is sound**; sound justifications were recorded in D-D7 instead (bidirectional schedule and
clock push, TLS-handshake savings on backlog replay, heartbeat liveness). Flagged because a
panel member familiar with ESP32 could challenge the original claim.

### C-3 · Image serving is specified nowhere
No endpoint fetches an image file, yet the dashboard and the public feed both display images.
Access control for a private project's images is entirely undefined. Needed at **M3**.

### C-4 · Documented workflows do not work
`README.md` and `CLAUDE.md` instruct `cd dashboard && npm run dev`, but `package.json` is at
the repository root and the build config is missing. `docker-compose up` references
Dockerfiles that do not exist. `alembic upgrade head` has no config to run against. See
[[Risks-and-Tech-Debt]].

### C-5 · Requirements with no design at all
**Password reset** (registration and login are specified; recovery is not), **timezone
handling** (a device in Asia/Manila and a UTC server disagree about which *day* an evening
capture belongs to), **pagination strategy**.

### C-6 · `PROJECT_SCAFFOLD.md` partially superseded
Its "what exists / what to do next" role is now owned more accurately by `ROADMAP.md`. A
pointer was added rather than deleting the file. **Retiring it is the user's call.**

---

## Related

[[Decision-Index]] · [[Current-Context]] · [[Risks-and-Tech-Debt]] · [[Roadmap]] ·
[[Status-Vocabulary]]
