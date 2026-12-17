---
name: data-source-priority
description: Decide which source may establish which fact, and apply the change so it is recorded and reversible. Use when sources disagree (official data, OSM, imagery, a model's answer, an earlier decision), when evidence should change a model or network, or when something is about to be added, removed or overwritten on the strength of one observation.
---

Every fact carries one **class**: observed, declared, inferred, or assumed. Unknown stays unknown. An existing model, an earlier decision and a map are **hypotheses** with provenance; nothing is immutable, and nothing is changed without a record.

## 1. Name the claim and its class

State the attribute, the object, the source, the class and the date. Official data is evidence with a date; a map tag is a declaration; a model's answer is an observation by that model; a default is an assumption. There is no combined confidence score: classes are kept apart, and a model's self-reported confidence is not evidence.

## 2. Judge authority per attribute and time

No source outranks the others on everything. For each attribute ask which source can establish it at all (the domain skill's source table says so: call the Skill tool with "road-space" or "aerial-street-imagery"), then which **adequate** observation is the most recent.

- **Adequate** means it covers the target, in the right direction, readable, at a resolution that can answer. One adequate observation can decide; ten inadequate ones cannot.
- Two answers from one model, or two images from one provider read by one model, are one source family.
- An old survey is not automatically more correct than a current clear image, and a recent image that does not show the target is not stronger than an older clear survey.
- Standards outrank schemas, schemas outrank tool behaviour, tool behaviour outranks project findings.

## 3. Keep conflicts and absences as they are

- Conflicting adequate observations are recorded as a conflict; the leading configuration is marked as leading and the other kept as an **alternative**. Conflicts are never averaged.
- Absence of evidence is not evidence of absence: no detection, no sign in the register, an empty mask, a missing image.
- A constraint (parcel, building line, envelope) flags a conflict. Geometry is never clipped to it automatically.
- Typology and repetition organise where to look. They never prove an object.

## 4. Change through a transaction

An observation is not an edit. Observation, interpretation, hypothesis, **proposal**, transaction, outcome:

1. Write the proposal as one configuration: one direction of one street, one facade, one junction approach.
2. Apply it to a temporary copy built from the **accepted** state, never from the initial state.
3. Diff by identity and classify every change: in scope, propagated, distant; and as legitimate (the proposal explains it), legal (a verified restriction removes it), accidental (nothing explains it).
4. Run the checks: evidence adequacy, semantics, function. An accidental change blocks.
5. Decide: accepted, deferred (kept as an observation), rejected (rolled back), confirmation (already so), superseded (a higher-ranked decision holds that object).
6. Append to the **ledger**: proposal, every attempt, flags, outcome, reason, the primitive operations and their exact inverses.

Read [TRANSACTIONS.md](TRANSACTIONS.md) for the checks, the outcome rules and the traps met.

Done when every proposal has one of the five outcomes in the ledger, and replaying the ledger's operations reproduces the model while replaying the inverses returns the starting state.

## 5. What acceptance never rests on

A valid file, a connected graph, a higher score against a reference, two models agreeing, a confidence threshold, a route that now works, or a simulator that runs. A reference dataset is read only after the candidate is frozen; to score a network against one, call the Skill tool with "road-space".

## 6. Delete nothing

An object that turns out not to be real keeps its identity and gets a status: unresolved, absent, duplicate of another, prohibited. Sources stay read-only; work happens on copies with hashes recorded.
