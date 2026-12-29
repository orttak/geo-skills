# Repair procedures and what happened when they ran

General procedures with what was observed on real building data. The guides of the Atlas (see step 2 of the skill) say what is known per defect, measured on small test files; where the two differ, the stricter one holds. The catalogue of the modelling application in use is the authority for its own operators and their status; this table carries what holds across tools.

| Finding | Procedure | Moves corners | Unattended | Observed |
|---|---|---|---|---|
| open shell from corners a hair apart | merge coincident corners at 0.1 mm | no (below any real feature) | yes | closed the shells; a merge at 6 mm doubled the findings and was rejected |
| open shell from T-junctions | insert the neighbour's corner into the edge it lies on | no | yes | closes the edge; on a roof edge it adds a corner to a roof ring, which a roof check reports as a change: classify it as justified, same outline |
| open shell from a missing surface | fill with a closure surface | adds a surface | no | adds a surface nobody observed. A skew hole (corners 0.7 to 1.2 m off one plane) triangulated into 220 triangles, 215 of them needles |
| non-planar polygon | split in place into the fewest planar pieces on its own corners | no | yes | keeps every corner, surface id and outline; skip polygons that hold a hole |
| non-planar polygon | flatten onto the best-fit plane | yes | only off protected surfaces | moved shared corners into neighbours: non-planar polygons 14 to 208 on one building; on another, 289 sound polygons moved by up to 86 mm and the run was rolled back. A millimetre triangle was squashed to a line and the writer refused the file |
| degenerate polygon the writer refuses | delete it | no | yes | the polygon had no area to keep |
| needle hole along a seam | delete the hole ring and any polygon on exactly its corners; weld T-junctions | no | yes | only for holes narrower than 1 cm; real openings are wider |
| polygon bent beyond a few centimetres, needles, reversed faces | redraw planar on the same outline | no | off protected surfaces | replaces polygons, so polygon ids change; misses needle holes 1 to 8 mm wide |
| one surface with several directions | split into one surface per direction | no | never | gives official surfaces new ids and re-parents openings: 694 windows and doors in 232 buildings were written into walls without their hole, and the geometry validator in use did not see it |
| opening without a hole | relink the opening to the wall that holds its hole | no | never | moves openings between walls; needs a person to confirm each. Prefer deleting the opening and placing it again so the wall gets its hole |
| every finding at once | run all repairs in a fixed order | yes | never | the same 694 broken openings; unconditional changes to roofs and surface ids |
| any geometry finding | healer that repairs the whole building (AUTOr3pair 1.0.0, CityGmlHealer 0.4.1) | yes | never | 26 test files with a known right answer: AUTOr3pair made all of them valid and 4 of them a different building; CityGmlHealer made 20 valid, 4 of them with other corners. A cube with a gap of 1 cm came back wrapped in a hull: valid in two validators, volume 1.0 to 2.57 m3. The first rewrote all surface types in every run, the second lost ids in every file it repaired |
| roof, wall or ground with the wrong type | retype by the direction of the normal | no | never | an upward face can be a terrace, a vertical one a closure surface. In a published study of one city, buildings with semantic errors rose from 35 to 644 after such a healing |
| solid self-intersection | list the crossing polygon pairs (diagnosis only) | no | yes | read-only; check first whether the finding is a validator false positive |

## Rules that came out of these

- Valid is not right. A healer can close a shell by replacing the building. Compare extent, polygon count, ids and surface types with the input, and the volume with the source where its shell is closed.
- Before a method gets the credit, read the tool's own list of operations: files "repaired by reversing a polygon" had in fact gone through other routines.
- A healer that finds buildings by id mixes up files that repeat an id. Give it one file per folder.
- Blanket repair over a whole building or a whole batch is never the first move. Target one finding, measure, continue.
- A repair that makes the model pass one validator can break what that validator cannot see. Measure with every validator and with the opening check.
- After a cancelled or failed export, the application can keep a stale copy of the geometry and write that copy later: a repair seen in the scene never reached the file. Always judge the file read back from disk.
- Tolerances are the smallest that explains the defect. State each one with its source.
- A tool's repair that moves geometry by metres, re-creates links a rule removed on purpose, or aborts the whole run on one bad element is used as a source of proposals at most.
