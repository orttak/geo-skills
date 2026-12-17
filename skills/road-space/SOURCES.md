# What each road-space source may establish

Sources are evidence with a date, never truth. Keep the original declaration when another source is preferred, and record why.

| Source | May establish | May not establish |
|---|---|---|
| Cadastral land use (transport-use parcels) | the outer envelope of road space, adjacency to other land use, extent of a corridor or junction | a kerb, a carriageway edge, a legal carriageway boundary, absence of infrastructure outside it |
| Official surveyed road surfaces (a gap-free partition into carriageway, sidewalk, cycle track, parking, green) | what is on the ground at the survey date, per polygon; carriageway width when cut across the axis | the present state where the survey is old; legal use; street names (name attributes were wrong on whole streets: match by geometry) |
| Official cross-section strips with stations and widths | lane-level structure mid-block: lanes, turn lanes, parking strips, where a lane begins and ends | anything inside a junction area, where strips overlap; a count from the edge-level attribute alone; "0 lanes" (that is no data) |
| Official sign register | a movement restriction, with scope: the sign stands before the node and its azimuth points along the approach | permission from the absence of a sign; meaning from a guessed code (use the register's official name) |
| Official cycle network | cycle facility presence, continuity through junctions, direction (check the delivered line direction first) | missing data from a gap: the record can name the gap a section where cyclists walk |
| Georeferenced orthophoto | horizontal geometry through a segmenter and a metric tool: visible surface boundaries, markings, islands | anything under vehicles, trees or shadow; height; legal use |
| Calibrated oblique aerial | configuration where the orthophoto is ambiguous; metric positions on the ground when projected on terrain heights along the road axis | the present state when older than the orthophoto |
| Street-level image | configuration: parking, lane organisation, arrows, sidewalk and cycle presence and side | metres; legal permission (a parked car is occupation); anything beyond the extent and direction it shows |
| Building footprints | street-canyon width, maximum plausible extent | carriageway width; an obstacle at street level until the level attribute is read: underground garages share the layer |
| OSM and similar networks | the initial network and semantic hypothesis | ground truth. `turn:lanes` entries beyond `lanes` are often cycle lanes; a footway drawn to the road axis has a carriageway part that is topology only |
| Country design guidance | a plausible range for a dimension no measurement resolved, labelled as a prior | the dimension of an existing street. Old streets fall outside design values |
| An HD map or surveyed lane model | a reference for lane geometry and successors | lane type where it carries none; sidewalks it does not map. Once used to build, it is no longer an independent reference |
| A simulator network derived from an older map | a comparator | a reference |

## Quantities that are never equated

| Quantity | Is |
|---|---|
| F, visible free surface | what a segmenter returns between parked cars |
| O, occupied-inclusive | F plus adjacent vehicles; its outer edge is inferred |
| K, kerb to kerb | a separate quantity; an interval when a prior completes it |
| T, available corridor | what moving traffic can use |
| P, parking strip | designated or observed parking area |
| E, envelope | the cadastral or building limit |
| U, unresolved | stays unresolved |

Reference datasets define width differently (kerb lines with recessed bays outside; all lanes between kerbs including parking; carriageway without parking polygons). Harmonise the definition before scoring: the same street measured 9.8 m against one reference and 14.8 m against another. A "width" of 25 m or more from any of them is a square, not a width.

## Cutting cross-sections

- Cross-sections change about every metre along a street. Sample at the vertices of the surveyed polygons projected on the axis, not every 10 m.
- Sidewalk lines come from cuts across the surveyed surface. A cycle track or a parking strip between them is not a second carriageway.
