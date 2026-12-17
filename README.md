# geotwin skills

Agent skills for building digital twins from spatial data: coordinate frames, semantic 3D city models, validation and repair, photographs as evidence, building facades from LoD2 to LoD3, road space, and which source decides when sources disagree.

The skills carry **focus**, not knowledge: what to look at, which tool to pick, when to go to a standard or a repository. Standards are pointed at, never copied. Every rule in them came from a failure that was observed, or from a source that was read.

They follow the authoring rules of [mattpocock/skills](https://github.com/mattpocock/skills) (`writing-for-agents`) and work beside its process skills. They do not depend on them.

## Skills

Model-invoked (the agent reaches for them; you can also type the name):

| Skill | For |
|---|---|
| [crs-and-heights](skills/crs-and-heights/SKILL.md) | frame card and data model before any computation; crossings; accounting after every step |
| [city-models](skills/city-models/SKILL.md) | CityGML, CityJSON, 3DCityDB: dataset card first, four model rules, codes, identity |
| [city-model-validation](skills/city-model-validation/SKILL.md) | validators, their blind spots, inherited against introduced findings, three verdicts |
| [city-model-repair](skills/city-model-repair/SKILL.md) | one targeted repair on a working copy, measured afterwards |
| [aerial-street-imagery](skills/aerial-street-imagery/SKILL.md) | photographs to measurements: camera model, usability, bounded registration, detectors, what a vision model may be asked |
| [building-lod3-facades](skills/building-lod3-facades/SKILL.md) | windows, doors and balconies on an existing building, from evidence |
| [road-space](skills/road-space/SKILL.md) | physical, semantic and functional layers; lanes, junctions, connections, exports |
| [osm-road-audit](skills/osm-road-audit/SKILL.md) | source checks before production: choose a method, library and evidence dataset for each suspected defect |
| [osm-junction-consolidation](skills/osm-junction-consolidation/SKILL.md) | OSM nodes that are one junction, stop lines, restrictions that a merge would lose |
| [osm-cross-section-audit](skills/osm-cross-section-audit/SKILL.md) | OSM lane, turn and width tags against each other and against surveyed surfaces and parcels |
| [osm-multimodal-continuity](skills/osm-multimodal-continuity/SKILL.md) | sidewalks and cycle ways drawn twice, not at all, or ending in nothing |
| [reference-network-delta-miner](skills/reference-network-delta-miner/SKILL.md) | repair thresholds measured from raw OSM against OpenDRIVE and SUMO references |
| [data-source-priority](skills/data-source-priority/SKILL.md) | which source may decide what; changes as recorded, reversible transactions |
| [blender-citygml](skills/blender-citygml/SKILL.md) | georeferenced models in Blender: precision, origin, state, headless and MCP |

User-invoked (only you can start it):

| Skill | For |
|---|---|
| [geo-ask](skills/geo-ask/SKILL.md) | which skill fits the situation |

## Install

```bash
npx skills add <path-or-repo> -a claude-code   # or -a codex, -a opencode; add -g for user level
```

As a Claude Code plugin the skills are namespaced: `/geotwin:city-models`.

Project instructions that point at the skills: [templates/AGENTS.md](templates/AGENTS.md).

## Layout

| Path | Holds |
|---|---|
| `skills/<name>/SKILL.md` | the skill |
| `skills/<name>/*.md` | reference a branch of the skill reaches: `STANDARDS.md` (pointers), `TOOLS.md` (tools with observed limits and a probe), others |
| `skills/<name>/scripts/` | deterministic checks with a `selftest`; the four OSM skills share `osmnet.py` and are installed together |
| `RESEARCH_OSM_DEFECTS_AND_REPAIRS.md` | literature, taxonomy and measurements behind the OSM skills |
| `skills/<name>/LOCAL.md` | this machine's paths; not in version control |
| `GLOSSARY.md` | the words the skills think with |
| `INVARIANTS.md` | what software must enforce, and which software does |
| `SCOPE.md` | the bar for changing a skill |
| `SOURCES.md` | what was taken from where, under which licence |
| `evals/` | cases and results |

## Licence

Copyright (c) 2026 Mehmet Akif Ortak. Licensed under the [MIT License](LICENSE). See [SOURCES.md](SOURCES.md) for third-party material.
