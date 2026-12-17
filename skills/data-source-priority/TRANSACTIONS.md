# Transactions: checks, outcomes and traps

## Checks

| Layer | Check | On failure |
|---|---|---|
| Evidence | a change with no support; support only from one source family that does not cover the target; evidence read inside a zone where the source is meaningless; evidence for another direction, side or extent | defer |
| Semantics | a change that would turn one use into another (a bus or cycle lane counted as a car lane) without semantic evidence | defer |
| Function | a relation that existed by decision disappears and the proposal does not explain it; a relation appears outside the proposal's scope; a designation is attached at the wrong node; the proposal states one thing and the rebuilt model shows another | revise within bounds, else reject |
| Function, recorded only | which lane continues is not evidenced (kept provisional, the other alignment recorded as alternative); a lane is left without a permitted movement by a verified restriction (recorded as unresolved) | accept, with the open question on the record |
| Authority | the source named in the claim may not carry that attribute | defer, nothing applied |

A lost relation is explained when: the proposal's own designation excludes it; the object still reaches the same place, re-aligned on stated evidence; or the relation was itself provisional and carried no evidence. Everything else is a loss.

## Outcomes

| Outcome | When |
|---|---|
| accepted | evidence adequate, no blocking flag, possibly after a bounded revision |
| deferred | evidence insufficient, semantic doubt, an unexplained change no revision fixes, or a contradiction with an accepted proposal of equal rank. The records stay as observations |
| rejected | a check failed after revision; the copy is rolled back |
| confirmation | the accepted state already has the configuration |
| superseded | the object was set by an accepted proposal of higher rank, or no longer exists |
| alternative | two adequate configurations conflict: the leading one is applied and marked, the other kept |

Rank, highest first: a verified legal restriction; a reviewed investigation of that object; an official reading; a declaration; an image outcome. A later proposal never silently overwrites an earlier one.

Revisions are bounded: at most two rounds, each a named strategy that changes the proposal. A strategy that changes nothing ends the attempt. An unchanged failing proposal is never run again.

## Rule lifecycle

A new rule becomes globally active only after its intended meaning, applicability, required evidence, exclusions, expected changes and side effects are written down, and it has been run through transactions on positive, negative and ambiguous cases. Status: experimental, supported, restricted, rejected, superseded. A rule is never established by optimising a reference score.

## Traps met

| Trap | What happened | Rule |
|---|---|---|
| Testing against the initial state | a ledger compared each change with the very first model; a proposal that returned an attribute to its first value skipped the evidence checks and was accepted with evidence that said "types not resolved" | every check compares with the accepted state |
| Decisions passed in as accepted | ownership of objects was empty for them, so later proposals overwrote them unnoticed | every accepted decision enters through the ledger |
| Deleting forbidden movements | a sign-forbidden movement was removed from the graph, and the physical connection went with it | keep it as a physical connection with a per-mode permission |
| Positional defaults read as decisions | a default pairing counted as a lost decided relation when it changed | only decided relations count as lost |
| Order of rules | a later rule erased an earlier rule's designations | process declarations before refinements; carry designations across count changes |
| One-hop assumption | effects were assumed local | rebuild the whole model per proposal and diff; in practice effects stayed one hop, which the diff showed |
| Hash-seed dependence | the same inputs produced 787, 794 or 797 links | pin the hash seed and every random seed in the build |

## Building-side classes

| Class | Meaning | Built |
|---|---|---|
| observed | matched in imagery and geometrically plausible | yes |
| inferred | from repetition or a partial view | only when a review approves that element; labelled |
| uncertain or unknown | neither | no; kept in a sidecar |

Official geometry is preserved. A real defect is diagnosed first and fixed with the smallest correction on a working copy.
