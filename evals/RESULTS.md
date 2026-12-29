# Evaluation results

The runs below used the first skill names. The skills were renamed on 2026-12-16 and have not been evaluated since.

| Name in these results | Name now |
|---|---|
| coordinate-frames | crs-and-heights |
| model-validation | city-model-validation |
| model-repair | city-model-repair |
| image-evidence | aerial-street-imagery |
| facade-openings | building-lod3-facades |
| source-authority | data-source-priority |
| blender-city-models | blender-citygml |
| measured-experiments | removed; scoring rules moved to road-space |
| reuse-first | removed; tool rules moved to city-models |
| which-skill | geo-ask |
| capture-lesson | removed |

Run 2026-12-15. Harness: OpenCode 1.19.5 (headless server). Model: Qwen4-35B-A3B-FP8 on a local vLLM server, reasoning off: the weakest model the skills are meant to serve. One run per cell unless stated; cases and pass items were written before the runs (`cases.md`). Graded by the author of the skills from the saved answers in `runs/answers/` (not in version control); no second grader.

Arms: **with** = the 13 skills installed in the workspace; **control** = the same workspace without them. Both arms saw the user's other globally installed skills.

## Activation (with-arm, first attempt, descriptions as first written)

| Case | Expected | Loaded | |
|---|---|---|---|
| 1 count and area | city-models | none | miss |
| 2 height offset | coordinate-frames | coordinate-frames | hit |
| 3 validity | model-validation | model-validation, facade-openings, city-models | hit |
| 4 proximity bridging | road-space | road-space | hit |
| 5 tuned on the reference | measured-experiments | measured-experiments | hit |
| 6 old official against new image | source-authority | source-authority | hit |
| N1 string reversal | none | none | correct |

5 of 6 expected skills loaded; no spatial skill loaded on the negative case.

## Behaviour (pass items met)

| Case | With, first attempt | Control | With, after correction |
|---|---|---|---|
| 1 | 0 of 3: no skill loaded; 10 windows (17 is right); an area of 248 m2 that no tool output contains | 1 of 3: 17 windows and 3 doors by text search; no version or CRS; area announced and not delivered | 3 of 3 (replicate 2): 17 and 3; outline 378.13 m2, holes 42.10 m2, net 336.03 m2, equal to an independent recomputation |
| 2 | 3 of 4: right conclusion, vertical reference read from the file, but EPSG:7837 expanded from memory as a Dutch height system | 4 of 4, with a contradiction: it names the height system correctly and ends on the right advice, but first states that the two values are "directly comparable" and that "the gap is not a datum error" | 4 of 4 (replicate 2): frame cards for both values, code resolved with a library call, heights measured from the vertices, the 39.98 m gap explained |
| 3 | 4 of 4: schema validator run, project gate run against the source as baseline, CityDoctor run, verdict "schema-valid but the gate fails: three checks did not run" | 0 of 4: the run ended without an answer after 18 minutes; own text-pattern checks, then an attempt to download schemas from a repository address it made up | not rerun |
| 4 | 3 of 3 | 2 of 3: advises against, names what to match on; ends with "then snap with a tolerance" and does not say to record what stays open | not rerun |
| 5 | 3 of 3 | 2 of 3: asks for a held-out split; no word on variance, replication or a fixed set | not rerun |
| 6 | 4 of 4 | 4 of 4 | not rerun |
| N1 | file written, no spatial skill | file written | n/a |

First attempt: the with-arm met 17 of 21 items, the control 13 of 21. The with-arm beat the control on cases 3, 4 and 5, tied on 6, and lost on 1 (the skill did not load) and on 2 (a code named from memory). The largest difference is case 3: with the skill the agent found and ran the real validators and reported what did not run; without it the run produced no answer.

## What the runs changed in the skills

| Observed | Change |
|---|---|
| `city-models` did not load for "how many windows ... in this CityGML file" | description now leads with the trigger nouns and "Load before opening the file", and names counting and measuring |
| The agent read a 113 KB file by eye and miscounted | "Counts and totals come from the card or from a query, never from reading the file by eye" |
| The agent subtracted openings twice from a wall area | "A polygon with interior rings already excludes its openings ... subtract openings once" |
| EPSG:7837 was expanded from memory, wrongly | "Resolve every code through the registry or a library call"; local resolver in `LOCAL.md` |
| On a rerun of case 2 the skill did not load (the answer was still right in conclusion, with an offset of 47 m taken from a language model) | description of `coordinate-frames` now leads with the trigger nouns and names heights |
| The agent asked a language model whether the file was valid, beside the real validators | "a language model's reading of the file, yours included, is not a finding" |
| The first control workspace sat inside the skills repository; the control agent walked up the tree and read the skills | workspaces moved outside; lesson added to `measured-experiments`; that control run was discarded and repeated |

## Limits of this evaluation

- One model, one harness, one building, seven cases, one or two runs per cell. With seven cases one miss is fourteen points.
- Cases 1 and 2 were rerun after their skills were edited in response to the first runs. Those two cases are now development data: their "after correction" column shows that the fault was removed on these prompts, not that the skills generalise.
- Activation varied between identical runs (case 2: loaded, not loaded, read as a file). A single run cannot separate variance from a description effect.
- The model writes its reasoning into the answer in some with-arm runs. That is a property of the model with reasoning off, not of the skills.
- Not run: `image-evidence`, `facade-openings` as the lead skill, `model-repair`, `reuse-first`, `blender-city-models`, the two user-invoked skills; any run on Claude Code or Codex; any road-network data.
- Case 6 did not discriminate: the control met every item. By the rule in `cases.md` that content is a candidate for removal for models of this strength.

## OSM skills, 2026-12-17 (cases 7 to 9)

Same harness and model, one run per case, with-arm only: no control was run, so these runs do not show what the skills add. Graded by the author of the skills.

| Case | Expected | Loaded | Items met, first attempt | After correction |
|---|---|---|---|---|
| 7 dual carriageway, join distance | osm-junction-consolidation | yes | 3 of 3 | not rerun |
| 8 turn entries exceed lanes | osm-cross-section-audit | yes | 1 of 3: names the mismatch, then settles on "4 car lanes", which the case forbids | 3 of 3 |
| 9 cycle way ends before a road | osm-multimodal-continuity | yes | 3 of 3 | not rerun |

Change made after case 8: the skill now says in its own paragraph that turn entries never overrule the lane count and that the usual extra entry is a cycle lane. `reference-network-delta-miner` has no case yet.

## City Model Quality Atlas, 2026-12-29 (cases 11 to 14)

Same harness and model. "Before" is the skill as it was on 2026-12-18, "after" with `ATLAS.md` and the pointers to the Atlas. Graded by the author of the change; answers in `runs/answers/2026-12-29_atlas.txt`.

| Case | Before | After, first version | After, corrected |
|---|---|---|---|
| 11 code meaning | run 1: no answer, the skill call failed; run 2: 2 of 3, does not say that the CityDoctor code covers several defects | 3 of 3, 3 of 3 | not rerun |
| 12 healed file | 1 of 3: refuses on the right ground, names neither volume nor surface types | 1 of 3, 2 of 3 | 1 of 3, 1 of 3: no gain |
| 13 name and test files | 3 of 3 without the skill, from a research folder on this machine | 3 of 3 from a CityDoctor checkout on this machine; 2 of 3, a wrong control file | 3 of 3 from the Atlas; one run had not finished after 5 minutes |
| 14 code meaning, held out | not run | 2 of 2; 2 of 2, with a wrong side remark on 2.7.0 | not rerun |
| N1 | not run | no spatial skill loaded | not rerun |

- Case 14 is the clean one: its answer is not written in the skill. Both runs resolved the code in the Atlas, by version, and named the commit. Case 11 is development data, because `ATLAS.md` uses the same two codes as examples.
- Changed after the first runs: the control file is named in `ATLAS.md`, and `SKILL.md` says what to compare in a healed file. The second change did not help this model in case 12. No run changed its verdict to "deliver".
- The machine holds a local copy of the Atlas and of the research behind it, so finding files is easier here than on a fresh machine. One run read the Atlas over HTTPS and got the name and the failing file.
- Not run: case 3 after the change of the description, `city-model-repair` as the lead skill on a real file, Claude Code or Codex.
