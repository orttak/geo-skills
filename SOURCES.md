# Sources

What was read, at which commit, under which licence, and what was taken. Nothing below is copied verbatim; ideas and methods are restated in our own words, and numbers are marked as the authors' own where they are.

## Authoring standard

| Source | Commit | Licence | Taken |
|---|---|---|---|
| [mattpocock/skills](https://github.com/mattpocock/skills) | `4cf254e` | MIT | the authoring rules of `writing-for-agents` (context pointers, two loads, completion criteria, leading words, positive phrasing, pruning); the invocation split and `agents/openai.yaml` convention; the router pattern; glossary and scope conventions |

## Spatial skills and tools

| Source | Commit | Licence | Taken |
|---|---|---|---|
| [tum-gis/3dcitydb-mcp-server](https://github.com/tum-gis/3dcitydb-mcp-server) | `3e99128` | Apache-2.0 | static against dynamic context; the four model rules; property-mediated geometry joins and relation types; the list of footprint-only functions; capability probing; the all-null result rule; naming the source of an ambiguous quantity; codelist lookup by qualified key |
| Kanna, K. and Kolbe, T. H. (2026), [Enabling AI Agents for Semantic 3D City Models through Automated Domain Context Generation](https://isprs-annals.copernicus.org/articles/XII-4-W1-2026/211/2026/isprs-annals-XII-4-W1-2026-211-2026.html), ISPRS Annals XII-4/W1-2026, 211-218 | n/a | CC BY 4.0 | the dataset-card method: only what the data contains enters context; first-attempt against corrected results reported apart |
| [TerraLabAI/geoai-skills](https://github.com/TerraLabAI/geoai-skills) | `fa3d4f7` | MIT | assign against transform; counting after every step; resolution needed per object; scoring on a sample not used for tuning; the admission test for a skill |
| [muend/geoai-skills](https://github.com/muend/geoai-skills) | `b3a642d` | MIT | three verdicts with abstention never a pass; recording the vertical datum in the output; last-verified dates on standards tables; routing lessons (trigger in the description, precondition first, scoped ownership) |
| [dekart-xyz/geosql](https://github.com/dekart-xyz/geosql) | `7442a4b` | MIT | discover the schema before querying; probing a function on literal input; the latitude-first trap |

## City Model Quality Atlas

[orttak/City-Model-Quality-Atlas](https://github.com/orttak/City-Model-Quality-Atlas), commit `0684822`, same author. Records are MIT; the test models are GPL or LGPL. The skills point to it and copy no record and no test model. Taken: the lessons on codes, validators and healers in `city-model-validation` and `city-model-repair`, measured in December 2026 on small public test files. The rise from 35 to 644 buildings comes from a published study of CityGmlHealer on Dresden; the Atlas names it in the guide for wrong surface types.

## Standards

The [city model references](skills/city-models/STANDARDS.md) link to OGC editions, CityJSON releases and schema packages. The [road references](skills/road-space/STANDARDS.md) identify ASAM's linking concept, the TUM Road2CityGML3 guideline and the Schwab, Beil and Kolbe pipeline paper separately. Each publisher retains its own distribution terms. Rules in `building-lod3-facades/RULES.md` are paraphrased from the cited sections.

## OSM road repair

The [archived research notes](https://github.com/orttak/City-Model-Skills/blob/5d2816934cf0c8d3044daf223d85c88f151e0a2a/RESEARCH_OSM_DEFECTS_AND_REPAIRS.md) give the original bibliography, per-city measurements and calibration data. The current skills describe the operational rules. Taken: definitions and failure reports, restated. No code was copied. The DLR OpenDRIVE maps, the SUMO scenarios and OSM (ODbL) were measured; only distances, counts and shares are published, no geometry.

The road source audit links to Geofabrik extracts, Osmium, JOSM Validator, Kaart, MapWithAI, Mapillary and NetworkX at the point of use. It distributes no external imagery or road geometry.

## Our own findings

Rows marked "observed" in tool, registration, lane and repair tables come from our own runs on Hamburg and Braunschweig data in December 2026. The city-specific records stay in their projects; `LOCAL.md` files point to them.

## Pointer only

Copyleft and separately licensed tools (CityDoctor2 LGPL-3.0, val3dity GPL-3.0, SUMO EPL-2.0) are run as separate processes. A catalogue of rules derived from many upstream projects with mixed licences is not part of this repository.
