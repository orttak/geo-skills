# City model tools

Last verified: 2026-12-15 for tool observations. Project links checked 2026-12-18. Review when a tool below changes its major version.

## Get the tool or inspect its mapping

- For GML statistics, schema checks and conversion, use [citygml-tools releases](https://github.com/citygml4j/citygml-tools/releases) and the [command guide](https://github.com/citygml4j/citygml-tools). For Java bindings see [citygml4j](https://github.com/citygml4j/citygml4j).
- For CityJSON, check [cjio installation and supported versions](https://cjio.readthedocs.io/en/latest/) against the file edition. Find the schema separately in [STANDARDS.md](STANDARDS.md).
- For OpenDRIVE, use the [r:trån repository](https://github.com/tum-gis/rtron) and its Releases link for the JAR. Record the build and conversion options with the output.

## Which tool for which job

| Job | First | If that is not enough | Target behaviour |
|---|---|---|---|
| What is in this CityGML file | `citygml-tools stats -c -H --no-json-report -r <card.json> <file>` | read the file with a streaming XML parser | the card is produced, not remembered |
| What is in this CityJSON file | `cjio <file> info --long` | count `CityObjects` by `type` with a JSON tool | same |
| What is in this 3DCityDB | `tum-gis/3dcitydb-mcp-server`: `assemble_prompt`, then `run_query` | [DATABASE.md](DATABASE.md) | context is fetched before SQL is written |
| Read or write CityGML in code | citygml4j (Java), `ecitygml` (Python and Rust) | the importer of the application in use | no hand-written XML |
| Change geometry of a building | the modelling application that owns the model (for Blender: call the Skill tool with "blender-citygml") | n/a | one geometry engine per project |
| OpenDRIVE to CityGML | `tum-gis/rtron` | its source code for the mapping | an existing converter is used |
| An unknown tool or open dataset is needed | the list `OloOcki/awesome-citygml` | "Before writing new code", below | listed is not the same as usable |

## Before writing new code

New code needs a demonstrated **gap**: what was run, what it produced, why that does not serve.

1. Search the project's own code, then the libraries already in its environment, then mature libraries, then external tools. A missing dependency is installed into the project's environment, with its lock file.
2. Read the source of the part you need and run it on a small real sample. Look at its defaults (an ignored header offset, an assumed CRS, rounded coordinates), at what its validation checks and at what its repair changes.
3. Check the licence. Permissive code may be taken with attribution; copyleft tools run as separate processes; a repository without a licence file grants nothing; model weights can carry a licence of their own.
4. Record version, licence, limits, probe and date as a row below.

Done when the row exists, or the gap is written down.

## Tools

| Tool and version | Licence, binding | Reads | Use | Limits observed | Probe | Status |
|---|---|---|---|---|---|---|
| citygml-tools 2.5.0 (2026-12-15) | Apache-2.0, CLI | CityGML 1.0 to 3.0 | `stats` (card), `validate` (schema), `upgrade`, `to-cityjson`, `from-cityjson`, `reproject`, `filter-lods`, `subset`, `change-height` | `stats` writes its report beside the input unless `--no-json-report` is given; it lists codes without resolving them; `to-cityjson` drops CityGML 3.0 traffic spaces | `citygml-tools --version` | run |
| cjio | MIT, CLI | CityJSON | info, validate, upgrade, subset | n/a | `cjio --version` | not installed here |
| 3dcitydb-mcp-server 1.3.0 | Apache-2.0, MCP | 3DCityDB v5 | dataset-specific context, read-only SQL | needs PostGIS and SFCGAL; validates nothing, repairs nothing | its `doctor` command | read, not run |
| citygml4j | Apache-2.0, Java library | CityGML 1.0 to 3.0 | read and write | n/a | n/a | used through citygml-tools |
| ecitygml | MIT or Apache-2.0, Python wheel | CityGML 3.0 | read and write | not run here | n/a | read only |
| r:tron 1.3.x | Apache-2.0, CLI | OpenDRIVE | OpenDRIVE to CityGML 2.0 and 3.0 | release 1.3.0 fails on some OpenDRIVE 1.6 files and on lane sections without left or right lanes, a source build of the same line converted them; output is gigabytes per map; `validate-opendrive` also writes full CityGML models; intersections it writes can overlap | `java -jar <jar> --help` | run |

Record a new observation as a row change with its date. Local install paths belong in `LOCAL.md`.
