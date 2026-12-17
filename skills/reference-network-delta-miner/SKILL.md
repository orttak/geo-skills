---
name: reference-network-delta-miner
description: "Compare raw OSM with a surveyed OpenDRIVE map or a curated SUMO network to measure repair rules. Load before choosing or changing a threshold for OSM junction joining, stop-line setback, turn pocket length or lane counts. Use when a `.xodr`, `.net.xml` or netconvert patch covers the same area as an OSM extract, or when thresholds tuned in one city are applied in another."
---

A **delta** is what had to change between raw OSM and a network somebody surveyed or corrected. One delta is an anecdote; its distribution is a rule with an error rate. The output is distances, counts and shares, never coordinates.

## 1. Say what the reference is

| Reference | Says | Does not say |
|---|---|---|
| surveyed OpenDRIVE | stop lines, lane ends, lane counts, junction extent at the survey date | that its idea of one junction is yours: surveys split roundabouts and slip lanes differently |
| hand-written netconvert patch (`<join>`, `numLanes`) | what a person decided to change, with the OSM file of that date | what they left alone on purpose |
| curated `.net.xml` | what the modeller accepted | what exists. Most clusters come from the automatic join; cycle lanes and sidewalks were often removed |

Write down: survey date, OSM date, licence, hand-made or automatic, and which modes it carries. Prefer the OSM file of the same date. A reference used to set a threshold is **development data** from then on.

## 2. Mine one area at a time

```bash
python scripts/mine_deltas.py xodr  cityA osm_a.osm map_a.xodr      -o out/cityA.json
python scripts/mine_deltas.py joins cityB osm_b.osm patch.nod.xml   -o out/cityB.json --crs EPSG:25832
python scripts/mine_deltas.py report out/*.json                     -o out/DELTAS.md
```

Run `selftest` first on a new machine. Stop lines are signals of type 294 (Germany); give another country's code with `--stop`. Right-hand traffic only. Check the match rate before reading a result: many unmatched approaches mean a CRS fault, so call the Skill tool with "crs-and-heights".

## 3. Read the report

| Table | Gives | Trap |
|---|---|---|
| 1 inner pieces | share inside one junction by length and structure | only pieces whose two ends lie in exactly one reference junction count, so surveyed shares are high by construction; nets leave side streets unjoined, so theirs are low |
| 2 merged groups | size, width, longest step | members that are no junction node are signals, crossings and tram nodes |
| 3 setback | stop line and lane end to the first OSM junction node | at a fork the distance means nothing: read the row for crossings |
| 4 lanes | tags against lanes at 5 to 100 m | "undecided" is a result; do not drop those rows |
| 5 cycle lanes | order among the car lanes, and how OSM carries them | a map without cycle lanes shows its own gap, not the street's |

A rule is worth having when two independent kinds of reference agree on it. Where they disagree, the case goes to a person, not to the mean.

## 4. Turn a delta into a threshold

1. Write the claim first: the rule, the unit, the wanted precision. Call the Skill tool with "road-space" and follow its scoring file.
2. Choose the value on some areas, and freeze it.
3. Open one area that played no part, score once, and report that number beside the development one.
4. Set the threshold where precision holds, and send the rest to proposals. A wrong merge chains through its neighbours; a missed one is a line on a list.
5. Put the value with areas, dates and counts into the constants of the repair script and its `SKILL.md`.

Stratify only as far as the counts carry: under about 20 cases per cell, report the cell as unknown.

Done when the report names every area with its dates, each threshold carries its precision and coverage, and the held-out result is stated or marked as missing.

The values now in the OSM skills come from five German surveys and five SUMO networks, all development data. No held-out area has confirmed them.

If `LOCAL.md` exists here, read it for the references on this machine.
