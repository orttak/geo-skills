# City Model Skills

Agent skills for building urban digital twins from spatial data: coordinate frames, semantic 3D city models, validation and repair, photographs as evidence, building facades from LoD2 to LoD3, road space, and which source decides when sources disagree.

The skills carry **focus**, not knowledge: what to look at, which tool to pick, when to go to a standard or a repository. Standards are pointed at, never copied. Every rule in them came from a failure that was observed, or from a source that was read.

## One ecosystem, three projects

These skills are one of three open projects for semantic 3D city models. Each works on its own; together they cover the work from the question to the corrected model.

| Project | Role | What it gives you |
|---|---|---|
| **City Model Skills** (this repository) | how to work | the steps, tools and checks an AI agent follows |
| [City Model Quality Atlas](https://github.com/orttak/City-Model-Quality-Atlas) ([website](https://orttak.github.io/City-Model-Quality-Atlas/)) | what is wrong | what each error code means, test models that show the defect, what is known about its repair |
| [City Modeler](https://github.com/orttak/City-Modeler) | where you edit | a Blender add-on to draw, edit, check and export CityGML and CityJSON, with 3DCityDB |

An example: a validator reports val3dity 302. [city-model-validation](skills/city-model-validation/SKILL.md) looks the code up [in the Atlas](skills/city-model-validation/ATLAS.md), [city-model-repair](skills/city-model-repair/SKILL.md) makes one targeted repair on a working copy, and [blender-citygml](skills/blender-citygml/SKILL.md) covers the case where that happens in City Modeler.

## Skills

Model-invoked (the agent reaches for them; you can also type the name):

| Skill | For |
|---|---|
| [crs-and-heights](skills/crs-and-heights/SKILL.md) | frame card and data model before any computation; crossings; accounting after every step |
| [city-models](skills/city-models/SKILL.md) | CityGML, CityJSON, 3DCityDB: dataset card first, four model rules, codes, identity |
| [city-model-validation](skills/city-model-validation/SKILL.md) | validators, their blind spots, what an error code means, inherited against introduced findings, three verdicts |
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

## Find a document or download

| Question | Start here |
|---|---|
| Which CityGML edition, module XSD or CityJSON schema applies? | [OGC documents, schema packages and examples](skills/city-models/STANDARDS.md) |
| Which converter preserves the objects I need? | [Conversion checks](skills/city-models/CONVERSION.md) and [tool downloads](skills/city-models/TOOLS.md) |
| Where are CityDoctor2 and its validation plan? | [Validation tools](skills/city-model-validation/TOOLS.md) |
| What does an error code mean, which test model shows it, what is known about its repair? | [City Model Quality Atlas](https://github.com/orttak/City-Model-Quality-Atlas), and [how the skills use it](skills/city-model-validation/ATLAS.md) |
| How are roads linked across OpenDRIVE and CityGML? | [Transportation standards, ASAM concept paper and TUM examples](skills/road-space/STANDARDS.md) |
| Where is the Blender add-on and how do I check an export? | [City Modeler workflow](skills/blender-citygml/SKILL.md) |

Each skill can use an optional, untracked `LOCAL.md` for offline copies, test inputs and local tool paths. A fresh clone uses the publisher links.

## Install

Run the command for your agent from the project where you want to use the skills. These examples use Node.js 22.20 or later and install the full collection so the OSM tools can find their shared scripts. Replace `-p` with `-g` to install for your user account across projects.

`npx` runs the `skills` CLI. The argument `orttak/City-Model-Skills` is GitHub's `owner/repository` shorthand for `https://github.com/orttak/City-Model-Skills`. Either form works. The CLI discovers the skills inside the repository.

### Codex

```bash
npx skills add orttak/City-Model-Skills -a codex -p --skill "*"
```

### OpenCode

```bash
npx skills add orttak/City-Model-Skills -a opencode -p --skill "*"
```

### Claude Code

```bash
npx skills add orttak/City-Model-Skills -a claude-code -p --skill "*"
```

For a Claude Code plugin installation, run `/plugin install geotwin --marketplace orttak/City-Model-Skills`. The plugin name is `geotwin`, so its skill guide is available as `/geotwin:geo-ask`.

Project instructions that point at the skills: [templates/AGENTS.md](templates/AGENTS.md).

## Update

For skills installed with `npx`, run the command matching your original installation scope. The source filter limits the update to this repository. The `--discover` option also picks up skills added since you installed it. [Skills CLI reference](https://github.com/vercel-labs/skills/blob/main/docs/commands.md#skills-update)

```bash
# Project installation: run from the project root
npx skills update -p --source orttak/City-Model-Skills --discover

# User-wide installation
npx skills update -g --source orttak/City-Model-Skills --discover
```

This repository was formerly called `geo-skills`. Skills installed under that name keep it as their source, so the filter above does not find them: run the install command once more, or use `--source orttak/geo-skills`.

If you installed the Claude Code marketplace plugin, update it through Claude Code instead:

```bash
claude plugin marketplace update geotwin
claude plugin update geotwin@geotwin
```

## Layout

| Path | Holds |
|---|---|
| `skills/<name>/SKILL.md` | the skill |
| `skills/<name>/*.md` | reference a branch of the skill reaches: `STANDARDS.md` (pointers), `TOOLS.md` (tools with observed limits and a probe), others |
| `skills/<name>/scripts/` | deterministic checks with a `selftest`; the four OSM skills share `osmnet.py` and are installed together |
| `skills/<name>/LOCAL.md` | this machine's paths; not in version control |
| `GLOSSARY.md` | the words the skills think with |
| `INVARIANTS.md` | what software must enforce, and which software does |
| `SCOPE.md` | the bar for changing a skill |
| `SOURCES.md` | what was taken from where, under which licence |
| `evals/` | cases and results |

## Credits and inspiration

Matt Pocock's `writing-for-agents` shaped how we write each skill: keep the common steps in `SKILL.md`, link to detail when a task needs it, and tell the agent how to check its work. His `ask-matt` skill inspired `geo-ask`, our guide to choosing a skill for a geospatial task. [Matt Pocock's skills repository](https://github.com/mattpocock/skills/tree/4cf254eb8ad1036500595515332f8b3030c25cce)

The spatial workflows also draw on TUM GIS's 3DCityDB work for inspecting semantic city models, TerraLabAI for evaluating on held-out data, and muend for recording vertical datums and checks that could not run. [Sources, revisions and licences](SOURCES.md)

## Licence

Copyright (c) 2026 Mehmet Akif Ortak. Licensed under the [MIT License](LICENSE). See [SOURCES.md](SOURCES.md) for third-party material.
