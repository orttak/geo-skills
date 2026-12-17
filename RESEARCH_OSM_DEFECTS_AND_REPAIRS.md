# OSM road network defects and local repairs: evidence

2026-12-17. Basis for the skills `osm-junction-consolidation`, `osm-cross-section-audit`, `osm-multimodal-continuity` and `reference-network-delta-miner`. Scope: raw OSM to a clean local base network, before any lane generator or simulator. All repairs are local; nothing here is for upload to openstreetmap.org.

How to read the evidence marks:

- **[P]** paper, read in full text or in the cited passage. **[D]** tool documentation or OSM wiki, read. **[C]** source code, read at a fixed commit. **[F]** forum thread, read: practice and opinion.
- **[M]** measured here with the scripts of these skills. Five surveyed OpenDRIVE maps (Hamburg TAVF, Braunschweig inner ring, Schwarzer Berg and ViVre, Wolfsburg), five curated SUMO networks (Braunschweig, Bad Hersfeld, Hamburg, two of Ingolstadt), OSM of 2026-11-12 except Braunschweig SUMO and Bad Hersfeld, which use the OSM file shipped with them.

**Every number marked [M] is an empirical prior.** All maps are German, were used to choose the thresholds, and are older than the OSM data by up to 11 years. None is a held-out result. Recalibrate with the delta miner before use elsewhere.

## 1. What matters most

1. **A surveyed junction is often several OSM nodes, and that is correct OSM.** The wiki prescribes two nodes where a single carriageway meets a dual one and four nodes where two dual carriageways cross [D1]. The defect arises when a consumer takes each node for a junction. Converters then build several signal controllers and deadlocks [P1].
2. **OSM has no approach end.** The way runs to the node in the junction's middle. Surveyed stop lines lie 20 m (median; P10 to P90 12 to 29 m) before the first crossing node. netconvert, left to itself, cuts the same approaches back by 7 m [M].
3. **Where a mapper drew the signal before the junction, it marks the stop line**: median deviation 0.1 m, 88 % within 3 m, 139 cases [M]. This is the cheapest improvement in the whole chain.
4. **The lane count is right about five times in six, and wrong in both directions.** At the line OSM has too few lanes in 12 to 13 % of decided cases; 45 to 60 m upstream it has too many in up to 16 %, because the tagged way starts before the pocket does [M]. The wiki itself tells consumers to read `lanes` as a minimum [D2].
5. **Sidewalks and cycle ways exist in two representations**, and the link between them (`separate`, `use_sidepath`) is missing on up to a third of sidewalk sides and, in one city, 70 % of cycle sides [M].
6. **Unshared nodes and doubled ways, the classic topology errors, are nearly gone** in the German city centres tested: 7 and 5 cases in six areas [M]. Neis et al. saw them fall from 2007 to 2011 and stay high only for foot and cycle routes [P2]. Effort belongs elsewhere.

## 2. Literature and tool review

### 2.1 OSM quality against reference data

| Finding | Source |
|---|---|
| Street network about 83 % complete worldwide (2017); Germany among the countries rated complete. Completeness is no longer the question in central Europe; structure and attributes are | Barrington-Leigh and Millard-Ball 2017 [P3] (abstract and reviews read) |
| Germany 2011: 9 % less car network than TomTom, 31 % more pedestrian network; about 21 000 turn restrictions against 176 000. Three topology error types: no common node (tested at 1 m), duplicates, crossings without a node, some of which are missing bridge tags | Neis, Zielstra, Zipf 2012 [P2] |
| Attribute completeness for car driving 92 % in central Munich; accuracy tested only for speed limits; work in progress | Wang, Zipf, Meng 2025 [P4] |
| Freeway extraction: wrong lane counts were the most common OSM error (20 cases) **although every way had a lanes tag**; only 3 ramp errors | arXiv 2606.31857 [P5] |
| Bicycle data: networks are fragmented in reality, so a separate component is no proof of an error; undershoots within 3 m were real in 36 of 40 inspected cases; in OSM most come from a **missing bicycle tag on the connecting way**, not from geometry | Vierø et al. 2023, 2024 [P6, P7] |
| A cycle gap must be told from a parallel path: 49 % of candidate gaps with a detour factor under 1.5 were parallel edges | Vybornova et al. 2022 [P8] |

No study was found that benchmarks OSM lane counts against surveyed lanes for city streets; section 3.3 fills that gap for five areas.

### 2.2 Simulation and HD map groups

| Finding | Source |
|---|---|
| Three causes of bad conversion: OSM has no junction object, so shape, waiting lines and lane links are guessed; human error; the same thing is drawn in different ways. Default netconvert turned one junction into four with four controllers; the recommended options solved the simple case and still split a wide one. The paper's own remedy loses detail: no cycle lanes, crossings or bus lanes | Meng et al. 2022, TSMM [P1] |
| InTAS: 7 966 edges and 3 341 nodes compared with imagery by hand. Named defects: wrong lane numbers, missing left-turn lanes, missing bus lanes. Cycle lanes and sidewalks were **removed**, so this network says nothing about them | Lobo et al. 2020 [P9] |
| MoST: every intersection checked by hand in a JOSM, netconvert, SUMO loop; default road and sidewalk widths were too large | Codecá and Härri 2018 [P10] |
| BeST: regenerating was "not an option" after the manual work; no fully programmatic way to add bus lanes was found, because lane positions, turns and signals at junctions had been adjusted by hand | Schweppenhäuser et al. 2025 [P11] |
| netconvert joins only with `--junctions.join`; some clusters are "too complex for the heuristic", others are joined wrongly; unjoined short edges carry a high risk of jams and deadlock. Lanes without a turn mark are read as through lanes | SUMO documentation [D3] |
| The join distance is compared with the edge **after** cutting at the junction shapes, so nodes 10 m apart join at a 3 m setting, and it chains through any number of nodes. Clusters with more than five incoming edges are refused by a constant | netconvert 1.27.1, `NBNodeCont.cpp` [C1] |
| Joining silently drops a `no_*` restriction whose target lies inside the cluster (run: the prohibited left turn reappears without a warning) and adds U-turns. Restrictions with a via **way** are never applied | netconvert 1.27.1 [C1] |
| `turn:lanes` is used only with `--osm.turn-lanes`, only if the entries equal the lane count, and only on the last piece before the way's end node | netconvert 1.27.1 [C1] |
| CommonRoad designer names as recurring faults: short pieces without lane information, junctions with more than four arms, streets close together (cut back far too much), narrow bends. Lane links come from entry angles | crdesigner documentation [D4] |
| osm2streets collapses pieces tagged `junction=intersection` and pieces that vanish when roads are trimmed; merging dual carriageways and snapping cycle ways are marked experimental; turn restrictions are only partly carried over | osm2streets `how_it_works.md`, `collapse_short_road.rs` at `fc119c4` [C2], SotM 2022 talk [D5] |
| Intersection counts are 14 % too high in the median urban area without simplification. Merging by distance alone also joins streets under an overpass, so nodes must be connected as well | Boeing 2025, OSMnx [P12] |
| Dual carriageways and complex junctions leave small compact or long thin faces between the lines; a shape index, tested on 131 cities, finds them in 89 % of cases. The follow-up (neatnet) simplifies only where such a face exists. Output is for morphology: carriageways are merged into one line | Fleischmann and Vybornova 2024, Fleischmann et al. 2025 [P13, P14] |
| MATSim practice removes links shorter than a chosen minimum (20 m in the Melbourne study) by merging their nodes, and fills lanes and capacity from the road class | Jafari et al. [P15] |

PTV Visum import rules were not found in an open primary source and are not used.

**Lesson for the skills.** Simplifiers (OSMnx, neatnet, TSMM) answer "how many intersections are there". A lane generator needs the nodes, the pieces and the restrictions kept, and a label that says which belong together. So our repair tags and groups; it does not merge geometry. An earlier test here supports this: OSMnx consolidation at 15 m, tuned on one city, left 43 % of junctions on three other surveyed maps with exactly one node, the same share as no consolidation [M].

### 2.3 OSM conventions that look like errors

| Convention | Consequence | Source |
|---|---|---|
| `lanes` counts motor lanes of both directions. Bus lanes count, cycle and parking lanes do not (marked "not settled" in the wiki) | `turn:lanes` and `change:lanes` often do include the cycle lane, so entries exceed `lanes` | [D2], [F1], [F2] |
| `lanes` is "widely misused" for lanes per direction | an odd or too small total on a two-way street | [D2] |
| A way is split where a new lane **starts** or has **finished** disappearing | the tapers belong to the wider piece: the count is right, its extent is not the pocket | [D2] |
| `width` runs from kerb to kerb, parking and cycle lanes included, street-side bays excluded; "for a long time there was no consensus" | divide it only after subtracting the strips | [D6] |
| A street is drawn as two lines only where something physical separates the directions | two lines in one undivided carriageway are against the convention and double the junction nodes | [D7], [F3] |
| The line need not lie in the middle of the carriageway; `placement` says where, and is rare | an offset of the line is no survey error | [D8] |
| Signals are tagged either on the junction node or on each approach at the stop line; both are valid | read both; count nearby signals as one installation | [D9], [F4] |
| Sidewalks: a tag on the street or a separate line. Western Europe mostly tags. Separate lines need crossings or `footway=link` to stay connected | a mix inside one street is common | [D10] |
| `cycleway=link` is a short routing link, at most half a junction diagonal; `cycleway=separate` says nothing about compulsory use, `bicycle=use_sidepath` does | Germany uses `use_sidepath` where others use `separate`: accept either as the link | [D11], [D12] |
| OSM Inspector lists open ends within 15 m and warns of many false positives; Osmose checks lane arithmetic, doubled cycle tracks and unconnected cycle ways | run them as a first filter; they test consistency, never the ground | [D13], [D14] |

## 3. What the references show [M]

### 3.1 When two nodes are one junction

Share of street pieces between two junction nodes that lie inside one junction:

| Piece length | Surveyed maps: all | Two carriageways crossed | Slip or island triangle | No structure | Curated SUMO nets: all | Two carriageways | Slip | No structure |
|---|---|---|---|---|---|---|---|---|
| up to 10 m | 100 % (88) | 100 % | 100 % | 100 % | 79 % (187) | 96 % | 98 % | 70 % |
| 10 to 15 m | 99 % (97) | 98 % | 100 % | 100 % | 68 % (274) | 93 % | 93 % | 56 % |
| 15 to 20 m | 96 % (70) | 100 % | 95 % | 94 % | 51 % (196) | 91 % | 66 % | 45 % |
| 20 to 25 m | 90 % (52) | 94 % | 100 % | 77 % | 40 % (204) | 72 % | 54 % | 28 % |
| 25 to 35 m | 61 % (62) | 71 % | 74 % | 52 % | 20 % (413) | 38 % | 33 % | 13 % |
| 35 to 50 m | 46 % (68) | 50 % | 53 % | 41 % | 8 % (579) | 0 % | 21 % | 5 % |
| over 50 m | 10 % (69) | 9 % | 12 % | 10 % | 1 % (1 294) | 0 % | 14 % | 1 % |

The surveyed shares are high partly by construction: only pieces whose two ends lie in exactly one surveyed junction are judged. The SUMO shares are low partly by omission: nobody joined small side streets. **Both kinds of reference agree only where the structure agrees**: two carriageways crossed, up to 20 m, and slip triangles up to 15 m. That is the rule the skill accepts without further evidence.

Its result on node pairs: 436 of 437 pairs right on the five surveyed maps, 44 % of the true pairs found. Joining every piece up to 35 m finds 88 % and is wrong in 11 % (112 of 995), and wrong links chain. The remaining pairs go to a proposal list.

Effect in netconvert on two car networks (Braunschweig inner ring / ViVre): traffic lights 837 / 135 raw, 835 / 135 with the groups alone, 75 / 14 with the groups and `--tls.guess-signals --tls.discard-simple`, 82 / 15 with the full recommended option set including `--junctions.join`. Edges under 10 m: 1 383 / 333 raw, 457 / 165 with groups and signal options, 290 / 99 with `--junctions.join`, which also merges the cases our rule leaves as proposals. How many of these lights are real was not checked.

By hand, DLR joined 95 groups in Braunschweig: median 4 nodes (P90 29), width 21 m (P90 59 m), longest step between neighbours 11 m (P90 19 m); 9 groups are wider than 60 m. 69 % of the joined nodes are no street junction at all but signals, crossings and tram nodes. The same file lists 32 nodes that must stay out of a join.

### 3.2 Where the approach ends

Metres from the line to the first OSM node at which a street is crossed (P10 / P25 / P50 / P75 / P90):

| | Surveyed stop line | End of the surveyed lane |
|---|---|---|
| all crossings (arm at 60 degrees or more) | 12 / 15 / 20 / 24 / 29 (174) | 11 / 13 / 16 / 21 / 27 (595) |
| approach on a major street | 10 / 15 / 20 / 25 / 30 (147) | 9 / 12 / 16 / 23 / 30 (383) |
| crossing street major | 12 / 16 / 20 / 27 / 30 (109) | 11 / 14 / 18 / 24 / 30 (294) |
| crossing street minor | 4 / 14 / 17 / 22 / 26 (63) | 10 / 12 / 14 / 18 / 23 (290) |
| first node is only a fork or merge | -9 / 0 / 11 / 27 / 49 (33) | 2 / 7 / 14 / 21 / 28 (148) |

- Street class moves the median by 3 to 4 m. The spread inside each class is larger than the difference between classes, so a class table cannot replace an observation.
- At a fork the distance means nothing: the first node is where a slip lane leaves. No setback is set there.
- netconvert on the same OSM, unjoined: median 7.1 to 7.4 m on three maps, 10 m less than the surveyed lane end.

### 3.3 Lanes before the line

Approaches with a surveyed stop line; "decided" means the tags give a count for the direction:

| Upstream | Decided | Same | OSM fewer | OSM more | `turn:lanes` entries equal surveyed lanes |
|---|---|---|---|---|---|
| 5 m | 90 % | 84 % | 13 % | 3 % | 90 % (131) |
| 20 m | 89 % | 84 % | 10 % | 6 % | 90 % (104) |
| 45 m | 91 % | 74 % | 12 % | 15 % | 70 % (70) |
| 60 m | 93 % | 76 % | 8 % | 16 % | 62 % (48) |
| 100 m | 95 % | 94 % | 3 % | 3 % | 92 % (12) |

- One approach in three has a pocket; length 14 / 25 / 40 / 50 / 69 m. OSM shows it in 70 % of cases, and its piece starts 6 m (median) to 30 m (P90) too far upstream.
- DLR changed the lane count of 160 street directions in Braunschweig by hand. 73 had no decidable count in OSM. In the other 87, 46 went down and 41 up.
- Over all approaches, stop line or not, the tags decide 76 % at the line.

### 3.4 Cycle and bus lanes at the approach

- A surveyed cycle lane **between** car lanes (18 approaches) is tagged on the road in 14.
- A surveyed cycle lane beside the car lanes (266) is drawn as a separate OSM way in 83 %, tagged on the road in 18 %, absent in 2 %.
- Bus-only lanes in the DLR Hamburg network: of 33 edges, 25 continue, 4 end at a junction, 4 end mid-block; on 18 of them a car lane runs to the right of the bus lane. One network; no rule follows.
- The curated networks are no reference for cycling: InTAS removed it, and in the TUM network every cycle lane lies at the kerb.

### 3.5 How often each defect occurs

| Defect | Hamburg | BS ring | BS ViVre | BS Schwarzer Berg | Wolfsburg | Ingolstadt |
|---|---|---|---|---|---|---|
| street junction nodes in a multi-node junction (accepted rule only) | 24 % | 23 % | 9 % | 18 % | 18 % | 4 % |
| turn restrictions that name an inner piece | 35 % | 36 % | 40 % | 3 of 7 | 36 % | 16 % |
| main street ways without `lanes` | 3 % | 6 % | 7 % | 4 % | 10 % | 22 % |
| `turn:lanes` entries differ from `lanes` | 12 %, two thirds of them cycle lanes | 3 % | 6 % | 0 % | 5 % | 4 % |
| `turn:lanes` on a way longer than 70 m | 9 % | 23 % | 22 % | 6 of 23 | 29 % | 26 % |
| sidewalk drawn and tagged as well | 6 % | 6 % | 13 % | 23 % | 2 % | 6 % |
| sidewalk drawn, street says nothing | 0 % | 5 % | 8 % | 13 % | 19 % | 33 % |
| cycle way drawn, street says nothing | 0 % | 3 % | 4 % | 0 % | 8 % | 70 % |
| cycle ways without `oneway` | 10 % | 26 % | 22 % | 43 % | 60 % | 40 % |
| designated cycle ways that end for cyclists | 48 | 45 | 19 | 13 | 42 | 107 |
| two ways cross at one level without a node | 0 | 4 | 0 | 0 | 0 | 3 |

Against official polygons, Hamburg only: of 1 961 measured pieces, 69 ways have a surveyed width that contradicts the count, mostly one or two tagged lanes with room for more; 159 ways run as two lines inside one undivided carriageway (4 of 5 looked at in the orthophoto were); 95 reach over a building or a road parcel.

## 4. Taxonomy

"Evidence" says when tags and structure do not suffice. Thresholds are the priors of section 3.

| Defect ID | OSM symptom | Downstream failure (Muv / SUMO / Lanelet) | Deterministic detection rule | When visual or cadastral evidence is required | Repair strategy |
|---|---|---|---|---|---|
| J1 split junction | several junction nodes joined by short pieces | SUMO: one controller per node, spillback, deadlock. Lanelet: many small intersections | piece between two junction nodes on one level; both ends cross parallel streets and length up to 20 m, or a one-way or link triangle up to 15 m | 20 to 50 m, or no structure; a signal register or image decides | group, tag the inner piece, write `<join>`; keep nodes |
| J2 chained merge | accepted pieces form a string | one junction along a whole street | group width over 60 m | always: an official signal installation can be that wide | shortest first, stop at the width limit, propose the rest |
| J3 slip lane, island | triangle of one-way or link pieces | SUMO: tiny edges; turn drawn twice. Lanelet: overlapping turns | third node joined to both ends, a member one-way or `_link` | over 15 m; whether an island exists | join the triangle; keep the slip as its own movement |
| J4 no approach end | way ends at the node | lanes run into the junction, connectors too tight | no signal node 2 to 45 m upstream at a crossing node | always where no signal node exists | stop line at the signal node; else keep the prior range and mark unresolved |
| J5 restriction lost | a restriction names an inner piece | SUMO: prohibited turn returns silently | from, via or to is an inner piece | no | list before the merge, test each movement after it |
| J6 fork read as crossing | node with no arm at 60 degrees or more | a stop line where nothing stops | largest crossing angle under 60 degrees | no | no setback, no controller |
| J7 roundabout | `junction=roundabout` pieces | joined into a blob | tag | no | never join across it; netconvert and osm2streets have their own handling |
| S1 no lane count | main street without `lanes` | type default: netconvert gives 2 + 2 on a primary | tag absent | yes: survey strips or image | leave unknown; pass the unknown on |
| S2 undecided split | odd total, no direction tags | split guessed | arithmetic | yes | direction tags from evidence |
| S3 contradiction | total is not the sum of directions | importers differ in which tag wins | arithmetic | yes | evidence, then one consistent set |
| S4 turn entries | `turn:lanes` entries differ from `lanes` | SUMO drops all turn marks of the edge; Muv makes the extra entry a car lane | count per direction | only if not explained by cycle lanes | explained: mark that entry bicycle. Else evidence |
| S5 pocket too long | `turn:lanes` way over 70 m | extra lane far upstream | length | yes: where the lane begins | keep the count at the line; set the pocket start from evidence |
| S6 lone short piece | piece up to 30 m against both neighbours | lane count flickers; CommonRoad documents it | both straight neighbours agree, piece differs or is empty | if it carries a count of its own | empty: copy the neighbours' count. This is the only automatic lane repair |
| S7 impossible width | width less strips, per lane under 2.25 m or over 5.5 m | lanes of 1.4 m or 7 m | arithmetic with parking and cycle strips taken off | yes | prefer the surveyed width; keep both values |
| S8 width contradicts count | surveyed cut too narrow or room for a lane | carriageway of the wrong width | median of mid-block cuts, spread up to 1.5 m | the cut raises the question; image or strips answer it | count from evidence; width from the survey |
| S9 off the road parcel | implied carriageway over a building or parcel line | road through a house | ribbon area | yes: arcade, passage, bridge and private access are legitimate | narrow or shift to the surveyed surface |
| S10 line beside the carriageway | line outside its surveyed surface | everything built on it is shifted | distance at mid-block cuts over 1 m | yes: the survey may be older | use the surface axis for geometry, keep the OSM topology |
| S11 paint drawn as median | two opposite lines in one surface | doubled nodes, no U-turn, false median | cut holds two opposite one-ways | yes: narrow islands are missing from some surveys | mark as undivided; merge only if the generator needs one line |
| M1 double representation | drawn and tagged | two sidewalks; double pedestrian routes | parallel way on 80 % of cuts within 20 m, tag says present | no for a track or sidewalk; a painted lane beside a track can be real | drop the tag's copy, keep the drawn way |
| M2 silent street | drawn, street says nothing | generator adds a second sidewalk by default | as M1, tag absent, no `use_sidepath` | no | write `separate` on that side (automatic) |
| M3 promise without way | `separate`, nothing drawn | sidewalk missing altogether | as M1 | yes | evidence; then draw or retag |
| M4 cycle way ends | last node not rideable onward | cyclist stuck or teleported | bicycle degree one, not a door, level or ferry end | yes: what is on the ground | bicycle tag on the next way, or a link to a carriageway that admits bicycles |
| M5 loose crossing | `footway=crossing` with a free end | crossing nobody reaches | degree one | yes | join to the walkway it meets |
| M6 direction unknown | cycle way without `oneway` | two-way riding where one-way is signed | tag absent | yes: sign, marking or official network | direction from evidence; never from the drawing |
| M7 no kerb or crossing detail | crossing without kerb data | no wheelchair routing, invented kerb height | tag absent | yes | leave unknown |
| T1 near miss | end within 3 m of another way | dead end | distance, same level, no wall between | yes, unless it is a cycle way of one surface | proposal with the reason to be filled in |
| T2 crossing without node | lines cross, no shared node, same level | missing junction, or a bridge tag is missing | geometric crossing | yes: which of the two | node, or `layer` and `bridge` |
| T3 doubled piece | two pieces on one course | engine failure, doubled capacity | same end nodes, under 0.5 m apart | no | keep the one with more tags, carry relations over |

## 5. Delta mining blueprint

Tool: `skills/reference-network-delta-miner/scripts/mine_deltas.py`. Each question is asked without coordinates, so the answer can travel.

| Question | Reference | How |
|---|---|---|
| Which nodes did people merge | hand-written `<join>` patches first; `cluster_<osm ids>` junctions of a net second, since many are automatic | nodes, width, longest step of the spanning tree, node kind |
| Which pieces are inner | OpenDRIVE junctions: hull of the connecting lanes plus 8 m | piece length by structure, same junction or not |
| Setback | stop-line signals (Germany: sign 294) and lane ends in OpenDRIVE | snap by heading within 15 m and 30 degrees, follow OSM to the first junction node |
| Lanes upstream | lane sections, driving lanes of 2 m or more | count every 2.5 m against the tags of the matched way |
| Cycle and bus | lane types in order from the axis; `allow` in SUMO nets | position among the car lanes, tag, parallel way |

Rules for using the result: one area, one file; tables per map before pooled ones; a threshold is frozen before the next map is opened; a map that set a threshold is no longer a test. A SUMO network says what a modeller accepted, not what exists.

Reader check: lane centres from the script against libOpenDRIVE on 1 031 lanes of four maps: median deviation 1 mm or less; in Wolfsburg 5 % deviate by more than 0.26 m.

Open: no Munich reference with OSM ids was usable (the local campus net has none). No held-out area. Left-hand traffic is not supported.

## 6. Sources

Papers: **P1** Meng, Du, Sottovia et al. 2022, Topology-Preserving Simplification of OpenStreetMap Network Data for Large-scale Simulation in SUMO, [doi 10.52825/scp.v3i.111](https://www.tib-op.org/ojs/index.php/scp/article/view/111). **P2** Neis, Zielstra, Zipf 2012, The Street Network Evolution of Crowdsourced Maps, [doi 10.3390/fi4010001](https://doi.org/10.3390/fi4010001). **P3** Barrington-Leigh, Millard-Ball 2017, [doi 10.1371/journal.pone.0180698](https://doi.org/10.1371/journal.pone.0180698). **P4** Wang, Zipf, Meng 2025, [doi 10.5194/ica-abs-10-297-2025](https://doi.org/10.5194/ica-abs-10-297-2025). **P5** An Open-Source Tool for Reproducible Freeway Network Extraction from OpenStreetMap, [arXiv 2606.31857](https://arxiv.org/abs/2606.31857). **P6** Vierø, Vybornova, Szell, BikeDNA, [arXiv 2303.01223](https://arxiv.org/abs/2303.01223). **P7** Vierø, Vybornova, Szell, How Good Is Open Bicycle Infrastructure Data?, [arXiv 2312.02632](https://arxiv.org/abs/2312.02632). **P8** Vybornova et al., [arXiv 2201.03402](https://arxiv.org/abs/2201.03402). **P9** Lobo et al., InTAS, [arXiv 2011.11995](https://arxiv.org/abs/2011.11995). **P10** Codecá, Härri, [Monaco SUMO Traffic Scenario](https://www.eurecom.fr/publication/5527). **P11** Schweppenhäuser et al. 2025, [Modeling Bus Traffic for the Berlin SUMO Traffic Scenario](https://www.tib-op.org/ojs/index.php/scp/article/download/2613/2802/49664). **P12** Boeing 2025, [arXiv 2407.00258](https://arxiv.org/abs/2407.00258). **P13** Fleischmann, Vybornova 2024, [arXiv 2309.00438](https://arxiv.org/abs/2309.00438). **P14** Fleischmann et al. 2025, [arXiv 2504.16198](https://arxiv.org/abs/2504.16198). **P15** Jafari et al., [arXiv 2104.03063](https://arxiv.org/abs/2104.03063).

Documentation: **D1** [Junctions](https://wiki.openstreetmap.org/wiki/Junctions). **D2** [Key:lanes](https://wiki.openstreetmap.org/wiki/Key:lanes). **D3** [SUMO, OpenStreetMap import](https://sumo.dlr.de/docs/Networks/Import/OpenStreetMap.html). **D4** [crdesigner, OSM conversion](https://commonroad-scenario-designer.readthedocs.io/en/latest/details/osm/). **D5** [osm2streets talk, SotM 2022](https://dabreegster.github.io/talks/sotm_2022/slides.html). **D6** [Key:width](https://wiki.openstreetmap.org/wiki/Key:width). **D7** [Dual carriageway](https://wiki.openstreetmap.org/wiki/Dual_carriageway). **D8** [Proposal:Placement](https://wiki.openstreetmap.org/wiki/Proposal:Placement). **D9** [Tag:highway=traffic_signals](https://wiki.openstreetmap.org/wiki/Tag:highway%3Dtraffic_signals). **D10** [Sidewalks](https://wiki.openstreetmap.org/wiki/Sidewalks). **D11** [Tag:cycleway=link](https://wiki.openstreetmap.org/wiki/Tag:cycleway%3Dlink). **D12** [Tag:cycleway=separate](https://wiki.openstreetmap.org/wiki/Tag:cycleway%3Dseparate). **D13** [OSM Inspector, Routing](https://wiki.openstreetmap.org/wiki/OSM_Inspector/Views/Routing). **D14** [Osmose issues](https://wiki.openstreetmap.org/wiki/Osmose/issues).

Code: **C1** [eclipse-sumo/sumo](https://github.com/eclipse-sumo/sumo) `v1_27_1`, commit `7717f23`: `src/netbuild/NBNodeCont.cpp`, `NBEdge.cpp`, `src/netimport/NIImporter_OpenStreetMap.cpp`; the join and restriction behaviour was also run. **C2** [a-b-street/osm2streets](https://github.com/a-b-street/osm2streets) commit `fc119c4`.

Forum: **F1** [Radspur zwischen Autospuren](https://community.openstreetmap.org/t/101314). **F2** [Consensus regarding Lane and Turn Lane tagging](https://community.openstreetmap.org/t/133364). **F3** [Fahrspuren trennen](https://community.openstreetmap.org/t/70753). **F4** [crossing=traffic_signals + highway=traffic_signals](https://community.openstreetmap.org/t/94204).

Reference data: DLR OpenDRIVE maps of Braunschweig and Wolfsburg (Zenodo records 4043193, 7071846, 7072631, 17434825), Hamburg TAVF OpenDRIVE 2023, [DLR-TS/sumo-scenarios](https://github.com/DLR-TS/sumo-scenarios), [InTAS](https://github.com/silaslobo/InTAS), [TUM-VT/sumo_ingolstadt](https://github.com/TUM-VT/sumo_ingolstadt). OSM data © OpenStreetMap contributors, ODbL.

Not read in full: P3, and the CommonRoad paper of Maierhofer, Klischat and Althoff (the server refused automated access), so it is not cited for any claim.
