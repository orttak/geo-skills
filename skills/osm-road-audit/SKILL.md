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
