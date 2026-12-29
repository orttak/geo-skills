---
name: geo-ask
description: Ask which skill fits the situation. A router over the geotwin skills and the process skills that go with them.
disable-model-invocation: true
---

You do not remember every skill, so ask. Before stating what a skill does, read that skill's SKILL.md: the lines here are for orientation.

## The spatial skills

The agent reaches for these on its own; you can also name them.

| Situation | Skill |
|---|---|
| Any coordinates, rasters, vectors, point clouds or meshes are read, compared or converted; a result is shifted, mirrored or scaled | `crs-and-heights` |
| Find a CityGML or CityJSON standard, schema or example by edition, work on city data or query a 3DCityDB | `city-models` |
| A model was changed, or its validity is in question, or validators disagree; an error code must be explained, or test models and names are needed for a check of your own (both from the [City Model Quality Atlas](https://github.com/orttak/City-Model-Quality-Atlas)) | `city-model-validation` |
| A validator finding must be fixed | `city-model-repair` |
| A photo, orthophoto, oblique image or texture is used as evidence; a detector or vision model is chosen | `aerial-street-imagery` |
| Windows, doors or balconies are added to an LoD2 building to raise it to LoD3 | `building-lod3-facades` |
| Lanes, junctions, sidewalks, cycle tracks, lane connections, network exports; a network is scored against a reference | `road-space` |
| Before road generation, check the OSM source for missing ways, incomplete references or suspect connections and identify evidence for a local correction | `osm-road-audit` |
| A converter turns a valid multi-node OSM crossing into several simulated junctions, or needs approach setbacks and turn restrictions checked after grouping | `osm-junction-consolidation` |
| OSM `lanes`, `turn:lanes` or `width` look wrong, or must be checked against kerbs, buildings or parcels | `osm-cross-section-audit` |
| OSM sidewalks or cycle ways are doubled, missing or end in nothing | `osm-multimodal-continuity` |
| A threshold for an OSM repair must come from a surveyed map or a curated SUMO network | `reference-network-delta-miner` |
| Sources disagree; evidence is about to change a model | `data-source-priority` |
| Georeferenced models inside Blender, headless or through MCP | `blender-citygml` |

## A typical path

1. New work: `crs-and-heights` (planning questions, frame cards).
2. Buildings: `city-models` (dataset card), `city-model-validation` (baseline), `aerial-street-imagery`, `building-lod3-facades`, `city-model-validation` (gate).
3. For a general OSM source review, start with `osm-road-audit`. For a specific lane-count, sidewalk or simulator-junction problem, go directly to the matching row above.
4. Roads: `road-space`, `data-source-priority` (each change as a transaction), `city-model-validation`.
5. Whenever the model is edited in Blender: `blender-citygml`.

## With the process skills (if installed)

| Situation | Skill |
|---|---|
| Scope of a new piece of work is fuzzy | `/grill-with-docs`; the planning questions come from `crs-and-heights` |
| Something is shifted, broken or inconsistent and the cause is unknown | `/diagnosing-bugs`: one command that goes red on this bug, then the frame hypotheses in order |
| The relevant spatial skill's standards and tool references leave a research question open | `/research` |
| A design question cannot be settled on paper | `/prototype` |
| Words are used two ways | `/domain-modeling` |
| Work spans several sessions | `/to-spec`, then `/to-tickets`, then `/implement` per slice; a slice is one building, one corridor or one junction |
| The session went badly | `/retro` |
| Moving to another agent or folder | `/handoff` |
