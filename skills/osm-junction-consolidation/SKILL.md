---
name: osm-junction-consolidation
description: "OSM junctions, dual carriageways, slip lanes, stop lines and setbacks. Load before converting an OpenStreetMap extract with netconvert, osm2streets, Muv, CommonRoad or a lane generator. Use when one real intersection becomes several nodes or several traffic lights, short edges or deadlocks appear at a junction, lanes run into the junction interior, or turn restrictions vanish after joining."
---

OSM draws the crossing of two dual carriageways as four nodes, by convention. The map is right; the consumer errs when it takes a node for a junction. The repair is a **group**: a label on nodes that stay where they are. Nothing is merged, moved or uploaded.

## 1. Fix the frame

Input: an OSM XML extract (`osmium cat` turns PBF into it) and the metric CRS of the area. Cut the extract at least 100 m wider than the work area, with complete ways and restriction relations. Right-hand traffic is assumed.

## 2. Run the audit

```bash
python scripts/osm_junctions.py area.osm --crs EPSG:25832 -o out/
```

Keep the original extract as the source snapshot. The generated OSM file is a local converter input with synthetic tags and potentially split ways. It writes `junctions.json`, `repaired.osm`, `join.nod.xml` and `summary.txt`. Done when the script ends without an assertion: it reads its own copy back and compares nodes, relations and street length with the input.

## 3. Read the groups

A street piece between two junction nodes is accepted as inner only by structure **and** length:

| Structure | Accepted up to | Proposed up to |
|---|---|---|
| two parallel streets crossed at both ends (dual carriageway) | 20 m | 50 m |
| one-way or `_link` triangle (slip lane, island) | 15 m | 50 m |
| tagged `junction=intersection` | 60 m | |
| no structure (staggered side streets) | never | 25 m |
| roundabout, bridge, tunnel, other layer | never | never |

A group never grows wider than 60 m; shortest pieces join first. On five surveyed maps this rule was right for 436 of 437 node pairs and found 44 % of the true ones, so **the proposals are the work**, not a leftover.

Decide each proposal from evidence, in this order: an official signal installation that covers both nodes; a survey or HD map with one junction there; an image that shows no stop line between the nodes. Distance alone decides nothing between 20 and 50 m: half of those pieces are inner, half are not. A group the width limit stopped can still be one junction: some official installations are wider.

## 4. Set the approach ends

For every approach to a crossing, `setbacks` holds one of two states:

- **inferred**: a signal node more than 2 m and up to 45 m upstream supplies an estimated setback. In the calibration sample 88% of 139 nodes lay within 3 m of the surveyed line. Confirm the marking in a registered orthophoto or survey before recording an observed position.
- **unresolved**: a prior range only. Surveyed stop lines lie 12 / 20 / 29 m (P10 / P50 / P90) before the first crossing node, lane ends 11 / 16 / 27 m. Use the range to notice an implausible value and to search an image, never as the value itself: the spread within a street class is larger than the difference between classes.

A node with no arm at 60 degrees or more is a fork. It gets no setback and no controller.

Converters cut back too little: netconvert gave 7 m where the surveyed lane ended at 17 m. Pass the value on explicitly (netconvert: edge attribute `endOffset`; a lane generator: its junction mouth).

## 5. Guard the restrictions

`restrictions_at_risk` lists every turn restriction that names an inner piece: about a third of all restrictions in city centres. netconvert drops a prohibition silently when its target lies inside a joined cluster, and never applies one with a via way. After the conversion, test each listed movement in the output. A way that a restriction names is left unsplit and untagged, and listed.

## 6. Hand over

| Consumer | Give it | Watch |
|---|---|---|
| netconvert | `--osm-files repaired.osm -n join.nod.xml --tls.guess-signals --tls.discard-simple`, without `--junctions.join` | the number of `cluster_` junctions equals the number of groups; add `--no-turnarounds` or check the new U-turns. The two signal options are needed: groups alone leave every signal node a light of its own (837 lights stayed 835 on one car network; with the options 75) |
| osm2streets | `repaired.osm`: it collapses pieces tagged `junction=intersection` | restrictions are carried over only in part |
| lane generator, Lanelet2, CommonRoad | `groups` as junction membership, `setbacks` as approach ends | lanes on inner pieces are connectors, not approaches |

Done when every proposal is accepted, rejected or listed as open with its reason; every signalised approach has an observed stop line or is listed; and every restriction at risk was tested in the output.

Thresholds are priors from German cities. For another region call the Skill tool with "reference-network-delta-miner". Lane counts come next: call the Skill tool with "osm-cross-section-audit". Evidence and taxonomy: `RESEARCH_OSM_DEFECTS_AND_REPAIRS.md` in the repository root, codes J1 to J7.
