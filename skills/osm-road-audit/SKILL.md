---
name: osm-road-audit
description: Audit an OpenStreetMap road extract before digital-twin production. Use for suspected source geometry, connectivity or tagging errors, missing roads, and evidence-backed local correction proposals.
---

Start from the OSM snapshot. Record its date, area and source. A regional [Geofabrik extract](https://download.geofabrik.de/) supplies ways, node order, tags and relations. Keep a buffer around the study area and identify endpoints on its cut boundary. Check references before projecting or simplifying. Run `osmium check-refs -r area.osm.pbf` and inspect missing node, way and relation members that affect the study area. Recover complete features before analysing affected movements. [Osmium manual](https://docs.osmcode.org/osmium/latest/osmium-check-refs.html)

## Choose the method for the question

| Question | Method and library | Evidence that can settle it |
|---|---|---|
| Two roads cross or nearly meet. Can traffic pass between them? | Run JOSM Validator on the selected area or use Shapely STRtree to find candidate crossings in a local metric CRS. Inspect shared OSM node IDs, layer, bridge, tunnel, barriers and access by mode. | Registered orthophoto or surveyed deck and approach geometry for levels. A dated street view can show an entrance, kerb or barrier. Keep ambiguous crossings open. [Kaart examples](https://wiki.openstreetmap.org/wiki/Kaart:_Road_Geometry_Guide) and [JOSM Validator](https://josm.openstreetmap.de/wiki/Help/Dialog/Validator) |
| A road seems missing or misaligned. | Compare the existing way with aligned imagery and independent tracks. Rapid or the JOSM MapWithAI plugin can supply candidates. Check existing parallel ways, service roads and paths before tracing. | Dated orthophoto for footprint, street-level image for use and access. Record image ID, date and direction. Check source terms for the intended output. [MapWithAI](https://josm.openstreetmap.de/wiki/Help/Plugin/MapWithAI) and [Mapillary source conditions](https://help.mapillary.com/hc/en-us/articles/115001777705-OpenStreetMap-compatibility) |
| A turn disappears after editing. | Compare the same approach and exit before and after. Preserve from/via/to members, way direction, mode and conditional restrictions. A NetworkX MultiDiGraph can retain parallel directed edges. Turn restrictions require movement-aware traversal or a router that supports the relevant restriction. | Original relation and dated signs for the affected approach. Test one permitted movement and the specific prohibited movement. [NetworkX MultiDiGraph](https://networkx.org/documentation/stable/reference/classes/multidigraph.html) |
| Lane counts, widths or sidewalk coverage disagree. | Inspect tags by direction and by stretch. For width, intersect perpendicular cuts with surveyed carriageway polygons using GeoPandas and Shapely. For sidewalk coverage, compare both sides over the affected interval. | Surveyed kerbs establish width. Dated approach imagery establishes markings or a separate path. A parcel boundary alone cannot establish lane count. |

For a detailed cross-section check call the Skill tool with "osm-cross-section-audit". For path continuity call the Skill tool with "osm-multimodal-continuity". Use their findings against the original snapshot. Their local converter outputs can contain inferences.

## Deliver the decision

For each candidate record object type, ID and available version, affected interval or movement, old value, proposed change, evidence and disposition (confirmed, rejected or open). Distinguish an incomplete extract from a source defect. Apply confirmed edits to a separate local copy when correction is requested. Recheck references and affected movements and retain the diff against the named snapshot.

Hand valid multi-node junctions, simulated connectors and estimated setbacks to digital-twin production. If a public OSM contribution is requested, recheck current object versions, source permissions and the applicable community process. [Automated edits](https://wiki.openstreetmap.org/wiki/Automated_Edits_code_of_conduct) and [external imports](https://wiki.openstreetmap.org/wiki/Import/Guidelines)

## Check the extract against registers before lanes are generated

Walk the car network piece by piece, from junction to junction. For each directed piece note the lanes of that direction, its `turn:lanes`, and the exits OSM permits at its end (geometry, one-way, turn restrictions) with their turn angles. Compare that card with itself first: arrows that name a direction no permitted exit has, and a permitted exit no arrow offers, are two witnesses of the same source disagreeing. One of them is wrong; a second source says which.

| Question | Source that can settle it | Rule |
|---|---|---|
| One-way missing or reversed | an official one-way register, and no-entry signs | Change `oneway` only where both agree. A register line that is absent proves nothing |
| Cyclists against the one-way | the register's contraflow attribute, and a no-entry sign that excepts cyclists | Write `oneway:bicycle=no` where both agree |
| Turn restriction missing | mandatory-direction signs with a bearing | Match a sign to the approach it faces. Apply it only if a permitted exit lies in the sign's direction and the approach's own arrows do not offer the excluded turn |
| Width missing | surveyed carriageway surfaces | Write `width` only where the whole way has one width and no second line shares the surface |
| Lane count missing | a lane register | A second source must confirm it, for example the surveyed width |

- **Calibrate the sign bearing first.** Registers store either the direction the sign faces or the travel direction of its reader. Compare no-entry signs with OSM one-way streets of the same name: one of the two conventions gives a clear peak.
- **A no-entry sign stands at the head of a one-way street.** When matching it to a mouth, include the directions OSM already forbids. Otherwise the sign lands on the neighbouring carriageway and reports a false error.
- **A "turn right" sign before a single exit that bends a little describes the road.** A restriction built from it closes the only way out. Never write a restriction that leaves an approach without an exit.
- **A sign with a vehicle-class or time plate binds only that class or time.** "... frei" plates become `except`.
- **Lane arrows are not readable on a 20 cm orthophoto**; lane lines, stop lines and lane counts are. Arrows need street-level images along the approach.

Done when every edit names its source, every unapplied sign carries its reason, and the result was walked again: the edits must not create new contradictions between arrows and exits.

## Travel the result

A survey of another year cannot prove the current extract wrong. Judge an extract, and every edit to it, by travelling it per mode: build a graph whose vertices are directed road edges and whose arcs are the steps that mode may take (one-way, access by the most specific tag, turn restrictions for motor traffic, turning back only where the road ends).

- Report what lies outside the largest strongly connected part as `trap` (in, never out), `source` (out, never in) or `island`, with the reason no step leads there. Classify each edge first, then group edges of the same kind.
- Separate three innocent causes before calling anything a defect: the cut of the extract, a road under construction, and one direction of a two-way street that could only be reached by turning round.
- Travel before and after an edit. An edit after which a stretch can no longer be reached or left is withdrawn, whatever its source says.
- `access=yes` on steps or a footway confirms its own users. It does not open the way to cars.
- Give every cut-off stretch its doors: each way that touches it, with the reason no step leads through (one-way against, closed to the mode with the tags that say so, a named turn restriction, road works). The doors sort the cases without a look at a map: road works, the cut of the extract, access as tagged, or a tag that contradicts its neighbours.
- A restriction with via ways forbids a sequence of ways. The traveller needs a memory of the ways just travelled, as far as they begin such a sequence; going on along the via way itself is not leaving an `only_` route.
- `bicycle=use_sidepath` closes the carriageway to the cycling traveller. A piece that says `cycleway:*=separate` and lacks it, between neighbours that have it, is an omission; a piece with a cycle lane between such neighbours is a real break in the cycle route.
- A proposed fix is approved by travelling when it opens the stretch and cuts off nothing else. That shows consistency, not truth: evidence from the ground decides whether it is applied.
