---
type: reference
updated: 2026-08-10
---

# Status Vocabulary

Every claim in this vault carries one of these labels. They exist to keep four things apart
that are easy to blur: **what the user asked for**, **what has been settled**, **what is
merely recommended**, and **what actually exists in code**.

---

## Provenance labels — where a design element came from

Applies to requirements, decisions, and proposals.

| Label | Meaning | Who can set it |
|---|---|---|
| **USER REQUIREMENT** | Stated by the user in the product brief or a later ruling. Not open for revision by Claude. | User only |
| **DECIDED** | Settled — either ruled by the user, or locked by something already committed in the repository (a dependency, a config value). | User only |
| **PROPOSED** | A recommendation from analysis. **Not binding, reversible.** May be implemented if unobjected, but must never be described as a requirement. | Claude may propose |
| **NEEDS USER DECISION** | Cannot be responsibly settled without the user — depends on outside context, or trades off values (risk, scope, academic framing) that are theirs. | Claude may raise |

### The rule that matters most

> **Never promote PROPOSED → DECIDED.** Only the user does that, explicitly.

A proposal that has been implemented is still a proposal — it stays reversible until ruled on.
Writing code against a proposal does not ratify it. If a proposal turns out to be load-bearing
and the user has not ruled, raise it rather than quietly hardening it.

The same applies in reverse: never soften a **USER REQUIREMENT** into a proposal because it
seems technically awkward. Raise the concern, record it, and implement what was asked.

---

## Implementation labels — what actually exists

Applies to features, modules, and files. Judged by reading the code, never by the existence of
a folder or a config key.

| Label | Meaning | Test |
|---|---|---|
| **IMPLEMENTED** | Working code, exercised by passing tests | Can you run it and does a test cover it? |
| **PARTIALLY IMPLEMENTED** | Some working code; incomplete against its spec | Does part of it work end to end? |
| **SCAFFOLDED** | Directory, config, or dependency exists — **no logic** | Is the file empty or absent? |
| **DOCUMENTED ONLY** | Specified in `documentation/`, no code at all | Is there a spec but no file? |
| **NOT YET IMPLEMENTED** | Not built and not yet specified in detail | Is it only a roadmap line? |

### The rule that matters most

> **A folder is not a feature. A dependency is not a feature. A config key is not a feature.**

As of 2026-08-10 the repository contains **28 empty code directories**, a `.env.example`
describing stage weights and camera settings, and dependency manifests for FastAPI and React.
None of that is implementation. Everything is **SCAFFOLDED** or **DOCUMENTED ONLY**.

Never mark something IMPLEMENTED because it is finished-but-untested. That is
PARTIALLY IMPLEMENTED until a test covers it.

---

## Current label counts

| | Count |
|---|---|
| USER REQUIREMENT (incl. mixed-provenance entries) | 4 |
| DECIDED | 1 |
| PROPOSED | 25 |
| NEEDS USER DECISION (incl. mixed) | 7 |
| *(total entries — mixed-provenance entries counted in two rows)* | *36* |
| **IMPLEMENTED** | **0** |
| PARTIALLY IMPLEMENTED | 0 |

Decision counts are authoritative in `documentation/DECISIONS.md`; see [[Decision-Index]].
Implementation state: [[Repository-State]].

---

## Related

[[START-HERE]] · [[Current-Context]] · [[Decision-Index]] · [[Repository-State]] ·
[[Development-Rules]]
