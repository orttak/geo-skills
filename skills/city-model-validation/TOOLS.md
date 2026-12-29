# Validators

Last verified: 2026-12-29 for observations. Project links checked 2026-12-18. Re-run the controls when a validator changes version.

## Obtain a validator or interpret a report

| Question | Upstream reference | What to check |
|---|---|---|
| Which CityDoctor2 package runs unattended? | HFT Stuttgart [installation](https://transfer.hft-stuttgart.de/pages/citydoctor/citydoctorhomepage/en/requiredSoftware/) · [releases](https://transfer.hft-stuttgart.de/gitlab/citydoctor/citydoctorreleases) · [command line](https://transfer.hft-stuttgart.de/pages/citydoctor/citydoctorhomepage/en/commandLine/) | Choose CityDoctorValidation for batch jobs. Match platform, runtime and version to the baseline |
| Was the reported rule enabled? | CityDoctor2 [validation plan](https://transfer.hft-stuttgart.de/pages/citydoctor/citydoctorhomepage/en/validationPlan/) · [requirements](https://transfer.hft-stuttgart.de/pages/citydoctor/citydoctorhomepage/en/requirements/) | Compare the actual plan, tolerances and rule identifiers with the report. Record the plan with the version |
| Does the file match its encoding? | [citygml-tools releases](https://github.com/citygml4j/citygml-tools/releases) · [CityJSON validation tutorial and negative control](https://www.cityjson.org/tutorials/validation/) · [cjval releases](https://github.com/cityjson/cjval/releases) | Record the schema source, exact revision and resolved imports or extensions. Use the "city-models" skill for the publisher downloads |
| What does a geometry error mean? | [val3dity releases](https://github.com/tudelft3d/val3dity/releases) · [2.7.0 error codes](https://val3dity.readthedocs.io/2.7.0/errors/) | Resolve the number with its version in the [Atlas](ATLAS.md): numbers changed their meaning. Record any conversion before validation |

## What each one covers

| Part | Tool |
|---|---|
| Schema of CityGML | `citygml-tools validate`; the XSD check of the exporting application |
| Schema of CityJSON | `cjval`; `cjio validate`; a JSON Schema check against the official schemas and the extension in use |
| Rules of CityGML 3.0 that a schema check does not find: a window bounded by a roof surface, a solid with an inner shell, geometry shared between buildings or LoDs | none here: files that break them pass the schema. List: `VERSIONS.md` in the [Atlas](ATLAS.md). Report as unchecked |
| 3D geometry: rings, planarity, closed shell, orientation, self-intersection | val3dity; CityDoctor2 |
| Semantics of boundary surfaces (a wall that is not vertical, a ground that faces up) | CityDoctor2 |
| Openings: every window or door polygon sits in a hole of its wall | the check of the modelling application that wrote them; the two geometry validators below do not read CityGML 3.0 fillings |
| Protected source geometry unchanged (official roofs, source surfaces) | a per-polygon fingerprint comparison of source and output, in 3D |
| Ids unique, every XLink resolves | schema validation plus an explicit reference check |
| Road network: lane adjacency, successors, shapes | CommonRoad map verification as a read-only verifier; the project's own topology rules |
| Routes and continuity per mode | reachability on the canonical graph, before any export |

## Tools and their limits

| Tool and version | Licence, binding | Reads | Limits observed | Status |
|---|---|---|---|---|
| CityDoctor2 3.18.3 (2026-12-14) | LGPL-3.0, separate process | CityGML 1.0 to 3.0 | reports `SE_POLYGON_WITHOUT_SURFACE` for every window and door polygon of a 3.0 file (it does not read fillings); skips a non-planar polygon in the solid checks; the planarity test by normals is off by default, so a small fold passes; does not judge solids with inner shells; compares corners exactly, so its shell can be open where val3dity snaps; parallel runs share one database file and fail: give each run its own in-memory database (`-db_config`) | run |
| CityDoctor2 3.17.2 (2026-12-09) | LGPL-3.0, separate process | CityGML 1.0 to 3.0 | as above; also reports a solid self-intersection on some valid opening pairs that 3.18.3, val3dity and an exact 2D test all clear, while it and 3.18.3 both still catch a synthetic planar crossing | run |
| val3dity 2.7.0 | GPL-3.0, separate process | CityJSON, CityJSONSeq, IndoorGML, JSON-FG, OBJ, OFF, tu3djson; CityGML only up to 2.2.0 | the conversion to CityJSON hides unclosed rings, because CityJSON has no closing point: check ring closure on the CityGML file; snaps vertices at 1 mm by default (`--snap_tol`), so an edge of 1 mm or less becomes a degenerate-ring error: triangulate fine detail on a coarser grid; planarity distance tolerance is 1 cm by default (`--planarity_d2p_tol`), and polygons beyond it fail before shell checks run: set the tolerance knowingly and state it; semantics are not checked when surfaces arrive as generic objects | run |
| citygml-tools 2.5.0 | Apache-2.0, CLI | CityGML 1.0 to 3.0 | schema only | run |
| cjval | MIT, CLI | CityJSON | schema and extension | not installed here |
| CommonRoad map verification (scenario-designer) | GPL-3.0, separate process, Linux | CommonRoad XML | whole-map verification is slow unless partitioned; its repair moves geometry, re-links forbidden turns and can loop: use the verifier, never the repairer; findings on geometry that was derived from the graph it tests carry no information | run |
| netconvert (SUMO) | EPL-2.0, separate process | SUMO plain XML, OSM, OpenDRIVE | exit code 0 and a simulation without teleports show that SUMO runs, not that the network is right; it guesses connections unless every connection is stated | run |

GPL and LGPL tools are called as separate processes and are never linked into project code.

## Probe

Before a validation run, show that each tool answers on this machine: its version command, then one control file that must fail. The [Atlas](ATLAS.md) has one for most geometry defects. A tool that cannot be probed makes its checks "not checked".
