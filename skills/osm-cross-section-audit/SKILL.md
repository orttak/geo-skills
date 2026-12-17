---
name: osm-cross-section-audit
description: "OSM lane counts, turn lanes and road widths. Load before generating lanes or a carriageway from OpenStreetMap tags. Use when `lanes`, `lanes:forward`, `turn:lanes`, `width`, bus, cycle or parking tags contradict each other, when a street gets too many, too few or too narrow lanes, or when a road runs into buildings or across parcel boundaries."
---

A tag is a **declaration**: it can be right at the stop line and wrong 50 m before it. The audit finds where declarations contradict each other or the ground. It raises questions; evidence answers them.

## 1. Read the tags as OSM means them

| Tag | Means | Trap |
|---|---|---|
| `lanes` | motor lanes of both directions, bus lanes included, cycle and parking lanes not | consumers may read it as a minimum; some mappers give it per direction |
| `turn:lanes` | one entry per lane, left to right in the direction of travel | entries often include the cycle lane; `none` and empty mean no arrow, not no traffic |
| `width` | kerb to kerb, parking and cycle lanes included, street-side bays not | the definition was long unsettled; subtract strips before dividing |
| way end | split where a lane starts or has finished ending | the count is right, the extent is not the pocket |
| two lines | only with a physical divider between the directions | paint is often drawn as a divider |

**More turn entries than `lanes` is not more car lanes.** An empty entry specifies no turn indication. Check direction, tag extent and lane-specific bicycle tags, then inspect a dated image of the approach. Keep the discrepancy open while several explanations fit.

## 2. Run the audit

```bash
python scripts/osm_sections.py area.osm --crs EPSG:25832 -o out/ \
  --carriageway "surfaces.gpkg::areas::use IN ('carriageway','cycle lane')" \
  --buildings buildings.gpkg --parcels "parcels.gpkg::landuse::kind IN ('road','square')"
```

The polygon sources are optional; without them only S1 to S7 run, and S8 to S11 are **not checked**, never passed. Every source is `path::layer::where`. The script stops when a source yields no polygon in the area. Needs geopandas for the polygon part.

Choose the classes so that a cut from kerb to kerb is gap-free: take cycle lanes on the carriageway in, leave parking bays and sidewalks out, and write the choice down. Call the Skill tool with "crs-and-heights" when a source has no CRS.

## 3. Work the findings in this order

| Code | Finding | Do |
|---|---|---|
| S6 | a short piece differs from two agreeing neighbours | an empty one receives an inferred value only in the local generator input `repaired.osm`. Keep the source count unknown until verified. One with its own count is a pocket or an error: look |
| S4 | turn entries differ from the count | explained by a cycle lane: that entry becomes a bicycle lane. Otherwise look; an importer drops all arrows of the street |
| S3, S2 | directions contradict the total, or an odd total has no split | evidence for each direction; then write all three tags consistently |
| S5 | turn lanes on a way longer than 70 m | keep the count at the line, take the pocket start from evidence. Surveyed pockets: 14 / 40 / 69 m (P10 / P50 / P90) |
| S8 | surveyed width contradicts the count | the cut shows that something is wrong, not what: room for a lane can be a lane, a cycle strip or parking |
| S11 | two opposite lines in one carriageway | one carriageway. Check for narrow islands the survey omits |
| S9, S10 | over a building or parcel, or beside the surface | arcade, passage, bridge, private access and newer works are legitimate. Otherwise take the axis and width from the surface, the topology from OSM |
| S7 | width impossible for the count | prefer the surveyed width, keep both values |
| S1 | no count on a main street | leave it unknown and hand the unknown on. A class default is a guess |

Before shifting an offset way, inspect `placement` and the date of the carriageway survey. A mapper may have placed the line away from the centre intentionally.

Cuts are read 20 m or more away from junction nodes; inside a junction widths and counts mean nothing.

## 4. Decide a lane count

Call the Skill tool with "data-source-priority" before changing one. A count needs one adequate observation of **that direction on that stretch**: survey strips mid-block, or imagery along the road over most of the piece. Record per direction: the value at the stop line, the value mid-block, and where it changes. OSM was right in five of six surveyed cases; where DLR corrected it by hand, 46 corrections went down and 41 up. So there is no safe direction to err in.

Bus lanes stay inside the count and carry their own access. A cycle lane between two car lanes is a lane of the carriageway with an order; keep that order.

Done when every finding is repaired, rejected with a reason or listed as open; each changed way names its source; and the report says which of S1 to S11 were not checked.

Thresholds are priors from German cities: lane 2.5 to 3.75 m, cycle strip 1.5 m, parking 2.0 m. They stand as constants at the top of the script; replace them with the national guide or with values from "reference-network-delta-miner".
