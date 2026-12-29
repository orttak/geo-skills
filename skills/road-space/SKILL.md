---
name: road-space
description: Model road space and transport networks in three linked layers, physical, semantic and functional. Use when working with lanes, carriageways, kerbs, sidewalks, cycle tracks, junctions, lane connections, turn restrictions or routing; with OSM, OpenDRIVE, SUMO, CommonRoad or CityGML Transportation; or when a network has dead ends, wrong lane counts, reversed lanes or broken foot and cycle continuity.
---

For a Transportation definition, example dataset or OpenDRIVE linking reference, use [STANDARDS.md](STANDARDS.md). Identify the standard, guideline or worked example behind the answer. For local copies and pipeline reports see `LOCAL.md` if present.

Road space has three **layers**, and an object belongs to one of them:

- **Physical**: surfaces, boundaries, widths, kerbs, islands, heights. Observed or surveyed.
- **Semantic**: what a surface is for: carriageway, cycle, foot, parking, shared. Designated use, actual occupation and legal permission are three separate facts.
- **Functional**: directed, mode-specific movement: lane continuity, lane connections, junction movements.

Layers are linked by ids and explicit relations. Collapsing them is the root of most network errors. Never equate: a lane with a direction, a bay with a parking lane, a parked car with permission, a surface with an exclusive use, a geometric crossing with a connection, a graph node with a junction, a change of cross-section with a routing split, a lane's index with its identity, a simulation that runs with a correct network, missing information with a "no".

## 1. Say which layer the task is in

Name the layer of every object you create or change, and the ids that link it to the other two. A network that came from OSM is a **hypothesis**: its tags are declarations. For suspected source defects call the Skill tool with "osm-road-audit". For lane production, call the Skill tool with "osm-junction-consolidation", then "osm-cross-section-audit", then "osm-multimodal-continuity". A canonical model stays independent of every exchange format and simulator; SUMO, OpenDRIVE and CommonRoad are exports. CityGML 3.0 Transportation is the conceptual reference: read [STANDARDS.md](STANDARDS.md).

## 2. Fill the frame for linear data

Call the Skill tool with "crs-and-heights". For lines add what road data hides:

- **Direction**: digitised direction against travel direction. Official line data ran against its own stationing on every one-way tested; a cycle network was delivered reversed. Check one known one-way per dataset, correct once, at the reader.
- **Side**: left and right of travel, never of the image or the digitised line.
- **Station**: where along the axis, and which axis. A map line can sit metres beside the official axis: cut across the official one.
- **Epoch**: surface surveys, sign registers and imagery have different dates; references older than the present state are comparators.

## 3. Choose the source per attribute

No single source hierarchy exists. Read [SOURCES.md](SOURCES.md) for what each source may and may not establish, then decide per attribute and date. Call the Skill tool with "data-source-priority" before a source overrides the network.

## 4. Change the functional layer through evidence, one configuration at a time

Read [LANES.md](LANES.md) before touching lane counts, lane designations, pockets, signs or junction groups. Three rules lead:

- Evidence binds only the direction of travel it was read for.
- Counts are read mid-block; inside a junction area strips overlap and counts mean nothing.
- A lane designation belongs to the node where the turn is made.

A change is proposed, checked against the accepted network, and recorded with its outcome. Nothing is deleted: a lane or link that turns out not to be real keeps its identity and gets a status.

## 5. Give every connection a verdict

Three questions per connection, answered apart: does it physically exist (yes, no, unknown), is it legally permitted (yes, no, unknown), how is it geometrically realised (contact, surface path, crossing, connector, none). Physically possible and prohibited is a different class from absent. A link to a space that is not confirmed is never confirmed.

Nearness, axis offsets and model answers confirm nothing. Missing sidewalks and gaps in a foot or cycle graph are investigated, never bridged by proximity.

## 6. Account for every mode

After each build, count per mode what entered and what remains: spaces, links, dead ends, components. A filter that keeps only what lies near the backbone removes park paths and side-street sidewalks without a word; a builder that drops a link with one end outside the area leaves a dead end. Every dropped object is listed with its reason, and boundary connections become explicit ports.

Bicycles on the carriageway use the car-lane spaces: one space, several modes. A second copy of the lanes creates hundreds of false dead ends.

Done when the report states, per mode, the counts before and after, every drop with a reason, and the share of movements realised by confirmed relations only.

## 7. Validate before export, export without guessing

**Audit the drawn lines** of every mode from their coordinates alone, whatever the link states say. Count: loose ends; lines through a building; modes that meet outside a crossing; lines on the wrong surface; crossings that join no walkway; groups cut off from their network; double lines; lines that cross without a node. Routing cannot replace this: a network whose foot routes all worked held 260 loose ends in one corridor.

Then run semantic checks and virtual routing on the canonical model, and call the Skill tool with "city-model-validation" for each written file. A simulator is a downstream check: zero teleports separates nothing where every variant runs clean. Write explicit lane connections so the simulator guesses none.

Done when every count of the audit is zero or each remaining case is listed with its place and reason, inherited ones included. Read [TOOLS.md](TOOLS.md) for converters, generators and verifiers and their observed limits.

Before comparing the network with a reference or another version, or reporting an accuracy figure, read [SCORING.md](SCORING.md).

If `LOCAL.md` exists here, read it for local data, tools and the registry.
