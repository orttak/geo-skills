# Road-space tools

Last verified: 2026-12-15. Review when a tool below changes its major version. "Observed" means run here on real data. Check a tool's current licence file before use.

Sort every tool into what it is before reaching for it: a **generator** makes geometry from decided inputs, a **store** holds mapped relations, a **converter** changes encoding, a **verifier** reports. Only one tool below generates junction lane connections. A generator does not reconstruct an existing road, and a store does not generate. Before writing a tool of your own, call the Skill tool with "city-models" and follow "Before writing new code" in its tool table.

| Tool | Kind | Licence | Use it for | Limits observed |
|---|---|---|---|---|
| SUMO netconvert | generator of junction lane connections; converter | EPL-2.0 | an export target; an isolated inference service whose pairs stay candidates | a connection element with no target declares a dead end, so stating connections stops all guessing; drops self-loop edges; splits roads into pieces that share one origin id, so map truth at road level; turnarounds and new-lane feeds are simulation choices, not rules |
| r:tron (OpenDRIVE to CityGML) | converter | Apache-2.0 | an encoding reference for CityGML Transportation | parametric model only; granularity lane only; no function code on kerbs, borders, medians; intersections overlap by several percent; copies lane links |
| Roadgen (hdmap generator) | generator of lane geometry and connectors | Apache-2.0 | physical realisation of a decided configuration | pairs lanes by side and ordinal unless lanes are connected explicitly; lane ids are positional, never store them; refuses polylines with sharp corners unless read as a document; its validation checks ends only; connectors are cubic curves that can hook without a finding; no CityGML or CityJSON output; Linux wheels only, a source build works on Windows |
| CommonRoad scenario-designer | verifier (and repairer) | GPL-3.0, separate process | read-only verification of lanelet adjacency and shape; an export format | the repairer re-links forbidden turns, cannot fix reversed lanes, moves geometry by metres and can loop; the OSM converter realised 84 of 238 reference connections; the OpenDRIVE converter ignores the header offset and defaults to pseudo-Mercator; C++ parts are Linux only |
| CommonRoad drivability checker | verifier | BSD-3-Clause | feasibility of driving a lane | exact centre-line tracking fails sound lanes: test with a smoothing tolerance; a lane "off road" usually means the boundary runs inside it in the export |
| Muv (OSM lane tag interpreter) | parser | MPL-2.0 (one crate GPL-3.0-or-later) | per-lane tags and permissions | no junction or topology model; emits travel and parking strips only; divides a width tag over travel and parking; lane width is an object with unit and value, not a number |
| osm2streets | generator from OSM | check its repository | comparison | same lane parser defect; no bay object; no lane-to-lane links; no input for measured widths; many self-intersecting intersection polygons |
| libOpenDRIVE | reader | Apache-2.0 | lane geometry | its routing graph misses most same-road section links and adds wrong edges: take topology elsewhere |
| pyxodr | reader | MIT | quick reads | crashes on centimetre-long lane sections |
| Lanelet2, Maliput, nuPlan map API | stores | see each | reading mapped lane relations | they store mapped connections, none generates them; Linux wheels |
| City2Graph | converter | check its repository | GeoDataFrame to graph-learning tensors | never the canonical graph; derives no movements |
| Learned link predictors (masked graph autoencoders) | scorer | varies; a clone with no licence file is research only | a priority for where to look | a hand geometry rule beat it on unseen cities; synthetic-error scores do not transfer; never adds a functional link |

## Reading OpenDRIVE

Take geometry from a geometry reader and topology from a reader that resolves road and lane links fully, including start-to-start links. Lane sections in surveyed maps are 1 to 2 m long, far finer than OSM pieces. A lane table already in travel direction must not be flipped again. OpenDRIVE files from a builder tool can carry no signals and a flat height of zero.

## Exports

| Target | Carry | Watch |
|---|---|---|
| CityGML 3.0 Transportation | Road, Section, Intersection, TrafficSpace with granularity, TrafficArea, predecessor and successor | the envelope's CRS; round trips through an editor can lose sections, intersections and successors |
| CityJSON | Road with section and intersection children | no traffic space in core: an extension or generic objects; schema-check every file |
| SUMO | explicit connections | foot and cycle lanes; self-loops; an exit code of 0 is not a verdict |
| OpenDRIVE | lanes and links | whether foot and cycle lanes are in it at all; heights |
| CommonRoad | lanelets with user types | every lanelet given all road users by a converter |
