---
name: osm-multimodal-continuity
description: "OSM sidewalks, footways, cycleways, crossings and kerbs. Load before building a walking or cycling network, or generating sidewalks and cycle lanes, from OpenStreetMap. Use when sidewalks appear twice or not at all, a cycleway ends in nothing or at a junction, `sidewalk=separate` or `use_sidepath` is involved, crossings join no walkway, or foot and cycle routing is broken."
---

Ask of every line end: **where does the way go on?** OSM draws a sidewalk or cycle way either as a tag on the street or as its own line, and a broken network is usually a broken link between the two forms. Nearness is a reason to look, never a connection.

## 1. Run the audit

```bash
python scripts/osm_paths.py area.osm --crs EPSG:25832 -o out/
```

Extract with complete ways, including `building`, `barrier`, `railway` and `waterway`: without them the script cannot see a wall between two ends. Right-hand traffic is assumed. It writes `paths.json`, `links.json` and `repaired.osm` (an unchanged local working copy for link review).

## 2. Settle the representation first

| Code | State | Do |
|---|---|---|
| M2 | a way is drawn beside the street, the street says nothing | check both sides even on one-way streets. Inspect the reported node interval and confirm the parallel path serves this street. Mark only its confirmed extent in the production model |
| M1 | drawn and tagged | keep the drawn way, ignore the tag's copy. A painted cycle **lane** beside a drawn track can both exist: look |
| M3 | the street says `separate`, nothing is drawn within 20 m | the sidewalk is missing: evidence, then draw it or correct the tag |

`bicycle=use_sidepath` points to the drawn way just as `separate` does, and states a duty as well. In Germany it is the usual form.

Carry one representation into the network. Both at once double every pedestrian route; dropping the drawn ways by an import switch creates the dead ends you then repair.

## 3. Classify the ends

- **M4, a cycle way ends.** First cause to test: the next way goes on but has no bicycle tag. That is an access question, answered by a sign or an official cycle network, and no line is drawn. Second: the cyclist moves to the carriageway; that needs a carriageway that admits bicycles and a dropped kerb or marking on the ground. Third: it really ends. Work the `designated` ones first.
- **T1, an end within 3 m of another way.** For cycle ways nine of ten such ends were drawing gaps in a published check. For footways many are doors, stairs and ramps.
- **M5, a crossing with a free end.** Join it to the walkway it meets; a crossing never ends at a kerb.
- **T2, two lines cross without a node.** Either the node or the `layer` and `bridge` tag is missing. Decide which before adding a node: a false node joins two levels.
- **M6, a cycle way without `oneway`.** Its direction is unknown, not two-way. Take it from signs or the official network; the direction of drawing says nothing.

- **M7, crossing or kerb detail missing.** The script reports aggregate tag coverage. For an accessibility decision inspect the individual kerb on each side. Record height, flush access and tactile paving only where tags or dated evidence support each attribute. An unknown kerb height stays unknown.
- **T3, possible duplicate.** Two pieces with the same end nodes and less than 0.5 m Hausdorff distance are candidates. Compare level, direction, mode, geometry and relation memberships. If they represent one physical way, preserve applicable tags and route or restriction memberships when consolidating the local copy. Recheck the affected movements.

Separate components are no proof of an error: real cycle networks are fragmented. A parallel path is no gap either.

## 4. Draw only confirmed links

`links.json` proposes links that cross no building, wall, railway, water or third street, at most 15 m long, and only onto a carriageway whose tags admit bicycles. Each starts as `"decision": "open"`. For each one set `accept` or `reject` and write in `reason` **what on the ground confirms it**. Then:

```bash
python scripts/osm_paths.py apply out/repaired.osm --crs EPSG:25832 -o out/ --links out/links.json
```

It refuses an accepted link without a reason, adds `cycleway=link` ways with their provenance to `linked.osm`, and reports the components before and after.

These are never confirmed by the audit: a link across a carriageway outside a crossing; a link from a sidewalk to the roadway for pedestrians at will; riding where only pushing is allowed; a kerb height. A street that may legally be crossed anywhere is a rule of the router, not a set of drawn lines.

## 5. Check the result

Count per mode before and after: length, components, ends, crossings. No mode loses length without a listed reason. Call the Skill tool with "road-space" for the audit of the drawn lines.

Done when each street side has one representation; each M4, M5, T1 and T2 is linked, explained or open with its reason; and unknown kerbs, directions and access are still marked unknown.

Where the cycle or foot network itself is the product, use the official network as skeleton and OSM as a supplement: call the Skill tool with "data-source-priority".
