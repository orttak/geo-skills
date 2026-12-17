---
name: building-lod3-facades
description: Add observed windows, doors and balconies to an existing building model to raise it from LoD2 to LoD3. Use when openings are detected, counted, placed or checked on a CityGML building, when a facade is missing windows, or when deciding whether an opening may be built from the evidence at hand.
---

A verified missing opening is a production task. An unverified one is never built. The existing shell is the source of truth: this work adds **openings** to walls and changes nothing else.

Rules come in four **levels**, and a decision can only change the middle two: **S** stated by the standard, **P** project convention, **E** evidence policy, **V** validation. Read [RULES.md](RULES.md) before placing anything.

1. **Baseline the source.** Call the Skill tool with "city-model-validation" on the unchanged building and keep the result. Fingerprint the surfaces that must not change (roofs, and walls that receive no opening). Repair a source defect only where it touches a facade that will host openings or blocks export, and then through the Skill tool with "city-model-repair".
2. **Group facades.** One wall polygon is not a facade. Build **facade groups** from wall polygons that share orientation and plane and touch; keep member ids. Give each group a frame: u along the wall, v up.
3. **Decide the evidence per facade.** Call the Skill tool with "aerial-street-imagery". Source priority is set per physical facade, never per building: a usable oblique view leads; where none is usable, street images lead; the building's own texture corroborates and never carries an opening alone. Nadir images are not a source for facades.
4. **Observe, then count, then measure.** Detect on native images and fuse in the facade frame. Count and arrangement come first (**logic first**): rows and columns may then be aligned and sizes taken from a type, each aligned value labelled and moved by no more than the project bound. Metric refinement comes later.
5. **Test eligibility, with thresholds fixed before the run.** An opening is built when: its facade is registered; it was seen in two independent channels or one registered view; every edge is measured or estimated within the bound; it fits inside one host polygon with a margin; it clears existing and newly accepted openings; its size is plausible. A threshold is never loosened to let one through. Each element is **observed** (built), **inferred** (built in drafts, labelled) or **uncertain** (kept in a sidecar, not built).
6. **Place through the one geometry engine.** Every opening is a hole in its wall plus a filling surface on the hole's corners, with new ids and a link between hole and filling. Walls are never split after they hold openings. Call the Skill tool with "blender-citygml" when the engine is a Blender add-on.
7. **Gate the written file.** Read it back and run every V check in RULES.md. A check that did not run fails the gate.
8. **Close every facade group** with one terminal state: complete and verified, complete with no openings observed, complete as existing geometry (cannot host an opening), or blocked (insufficient evidence, registration, geometry, conflicting evidence). The states sum to the number of groups. Blocked is a documented limit.

Done when every group has a terminal state, every built opening traces to its images, and the gate passed on the delivered file.

## Traps met on real buildings

- An official LoD2 roof can be a simplification of the real one (a plain gable where a hipped roof with dormers stands). Keep the source roof, place no dormer window on the gable wall, record the difference.
- The terrain line of the source separates windows from terrace doors: an opening that ends within a few centimetres of it is a door.
- A door's role (entrance or other) is decided from its position, the street side and the address, never from the detector label. Record an unsure role as unchecked.
- Roof windows in official data can be thin anonymous installations on the roof. Reuse them: no duplicate window, no cut into the roof.
- Position values built in a single-precision type shifted every window along its wall by up to 0.25 m. Call the Skill tool with "crs-and-heights".

If `LOCAL.md` exists here, read it for the local rulebook, tools and pilot cases.
