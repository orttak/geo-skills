# Opening rules

Rules are paraphrased with the section where each can be read; the standard's text is not copied. Sections were checked against the OGC documents on 2026-12-14. Review when CityGML publishes a new version.

Documents: **12-019** CityGML 2.0 Encoding; **20-010** CityGML 3.0 Conceptual Model; **21-006r2** CityGML 3.0 GML Encoding; **20-066** CityGML 3.0 Users Guide. Links are in the "city-models" skill.

## S. Stated by the standard (no project decision changes these)

| Rule | Where to read it |
|---|---|
| An opening that lies inside a polygon of a boundary surface is a hole in that polygon, written as an interior ring | 12-019 10.3.3; 10.3.9 requirement 8 |
| Interior rings run opposite to the exterior ring | 12-019 10.3.3 |
| The surface that seals the hole may use the same points as the interior ring | 12-019 10.3.3 |
| The hole rule covers openings inside a polygon. For an opening that meets the polygon's boundary the standard prescribes no form | 12-019 10.3.3; 10.3.9 requirement 8 |
| CityGML 3.0 has two forms: a filling surface on a construction surface, and a filling element, a space with its own geometry | 20-010 8.15.1.2 to 8.15.1.5, 8.15.1.9, 8.15.1.10, 8.15.1.19, 8.15.1.20 |
| A door closes an opening meant for access; a window one meant for light or ventilation | 20-010 8.15.1.9, 8.15.1.19; 12-019 10.3.4 |
| A door may carry addresses; a window has none | 12-019 10.3.4; 20-010 8.15.1.9, 8.15.1.10 |
| CityGML 2.0 has openings only in LoD3 and LoD4; 3.0 allows them in every LoD | 12-019 10.3.4; 20-066 7.4.4 |
| A solid of a building whose shell is decomposed into boundary surfaces references their polygons by XLink | 12-019 10.3.9 requirement 4 |
| Reveal surfaces of an opening belong to the adjacent boundary surface | 12-019 10.3.3 |
| An unfilled opening may be sealed by a closure surface | 12-019 10.3.3; 6.4 |
| A balcony is a building installation | 12-019 10.3.2; 20-010 8.17.1.6 |
| Which surface classes may bound an installation, a window, a door | 12-019 10.3.9 requirement 7; 20-010 7.15 Table 56 |
| Installation function values come from a code list; 3.0 declares the list without values | 12-019 Annex C.1; 20-010 8.17.4.10 |
| The LoD3 accuracy of 0.5 m is a discussion proposal | 12-019 6.2 Table 3 |

Open point: the hole rule is explicit in 2.0. Neither the 3.0 conceptual model nor its encoding restates it for filling surfaces. Applying it to 3.0 is a project convention, chosen because a solid with openings closes only with holes and fillings.

## P. Project conventions (changed only by a recorded decision)

| Convention |
|---|
| Wall openings use the filling-surface form: interior ring in the wall polygon plus one window or door polygon in the wall plane on the ring's corners. Thickness is display only |
| Each filling and its ring share a link id minted at authoring time; geometric matching is a fallback for imported data |
| Every new element gets new ids; ids are never copied |
| A wall is not split after it has openings |
| The building keeps its solid; the shell lists wall polygons and filling polygons once each |
| Entrance door: stands on the ground, is cut as a notch of the wall outline, carries the building's address |
| Other doors float like a window and carry no address; a door just above a balcony floor sits on that floor |
| Balcony: slab top is an outer floor, slab bottom an outer ceiling, faces against the wall are closure surfaces, sides are walls; function 1000 with the SIG3D code space |
| The standard sets no opening size; preset sizes are defaults |

## E. Evidence policy (changed only by a recorded decision)

| Policy |
|---|
| Only windows, doors and balconies are added. No roofs, chimneys, dormers or other features |
| Existence classes: observed (built), inferred (built in drafts, labelled), uncertain (not built, kept) |
| Logic first: count and arrangement, then alignment within the stated bound, metric accuracy later. The bound is a project choice validated on labelled data |
| Door or window, entrance or other door: from evidence, not from the detector label |
| A language model counts, ranks and vetoes. It never supplies coordinates, sizes or a yes or no on one opening |
| Sources are street images, oblique images and the texture atlas. Nadir imagery is not a source |
| Source priority per physical facade; texture alone never carries an opening |
| Usable means visible by ray cast and readable on a look at the image |
| Newer street images lead; an older one leads only when no newer one is usable |
| Camera position never establishes which building an image shows: project the known geometry |
| Existing evidence is exhausted first; an unresolved facade gets no openings and is listed |

## V. Validation gate (only ever extended)

| Check | Zero tolerance |
|---|---|
| Schema-valid for its version | yes |
| Geometry valid: rings, planarity, closed shell | no introduced finding against the source baseline |
| Every filling has its hole | yes |
| Roofs, and walls without new openings, identical to the source per polygon in 3D | yes |
| Solid kept; every shell reference resolves | yes |
| Ids unique | yes |
| Each filling coplanar with its wall and equal to its ring within 1 mm | yes |
| Entrance door: notch present, address written when the building has one | yes |
| Every new opening traces to its evidence and lies within the stated distance of its measurement | yes |
| A check that did not run fails the gate | yes |

Size plausibility used so far: window 0.4 to 4.0 m each way; door 0.7 to 3.5 m wide and 1.9 to 4.5 m high with its bottom within 0.3 m of the ground level; 0.10 m margin to wall edges and between openings; no opening across a storey line of the source.
