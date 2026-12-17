# Invariants

What must hold whatever an agent decides. Each is enforced by software in the repository that owns the data; a skill only names it. An invariant without an enforcing check is marked open. A project decision can add an invariant and cannot loosen one.

| Invariant | How it is checked | Open |
|---|---|---|
| The source file is unchanged | hash before and after every run | |
| Protected source geometry (official roofs; walls without new openings) is identical per polygon, in 3D, within a stated millimetre tolerance | per-polygon fingerprint comparison of source and output, run by the controller independently of the tool that made the change | |
| Every window and door polygon sits in a hole of its wall | the modelling application's opening check on the written file; zero tolerance | |
| No finding is introduced against the source baseline | same validators and versions on source and output; counts split into inherited and introduced | |
| A check that did not run fails the gate | the gate lists every expected check and its verdict | |
| Schema validity of every delivered file | schema validation after every export and conversion | CityJSON side depends on a project script; no standard validator installed |
| Ids are unique and every reference resolves | schema check plus reference check | |
| Semantic and visual products come from the same approved geometry version | geometry hash named in every product; a geometry change marks later stages stale | |
| Evidence changes a model only through a transaction checked against the accepted state | the ledger wrapper and its tests | |
| Nothing is deleted from a network model; objects get a status | replaying inverses returns the starting model, hash for hash | |
| No silent loss between pipeline stages | per-mode counts of spaces and links before and after each stage, with every drop listed | foot and cycle exports are not yet covered |
| A frozen result stays as it was | freeze manifest verification, failing on unlisted or changed files | |
| Tests never start the real modelling application | the test configuration points at a stand-in and asserts it | |
| A repair runs on a working copy with a snapshot and is restored exactly on any violation | the repair wrapper measures roofs, identity, opening walls, source hash and findings after each attempt | |
| An unattended agent cannot approve its own repair | review operations need a one-time token from a dialog a person opens | arbitrary code execution inside the application can bypass it |
| A language model's output never becomes a coordinate | observation contracts carry no coordinate fields; geometry comes from metric tools | relies on the contract schema, not on a runtime guard |

Changing this file needs the user's explicit approval for every line.
