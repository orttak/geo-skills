# Image to surface registration

Numbers are from one city's data (oblique aerial images of about 0.1 to 0.2 m effective resolution, street images, a 20 cm orthophoto). Treat them as starting bounds and measure your own.

## Statuses

| Status | Condition | What it allows |
|---|---|---|
| registered | residual and uncertainty at or below 0.5 m | boxes mapped to metres, with the measured shift removed |
| registered, coarse | at or below 1.5 m | where to look; counts |
| camera only | calibrated camera, edges do not constrain the fit | projection for visibility; no residual is claimed |
| unregistered | no camera or no fit | image-only notes, never a metric claim |

## What each kind of image can carry

| Image | Camera model | Good for | Limits observed |
|---|---|---|---|
| Georeferenced orthophoto | the geotransform | horizontal geometry of roofs and ground: boundaries, markings, widths | nothing under vehicles, trees or deep shadow; no height; no facades; absolute accuracy often undocumented |
| Calibrated oblique aerial | pixel-to-world matrix per image | facades, kerbs, level changes; metric on the ground once heights come from a terrain model (median offset against the orthophoto 2 to 3 cm) | delivered tiles can be upsampled: effective 10 to 15 cm where the nominal value says 3 to 4 cm; side views lay buildings over the road, so look along the axis; older than the newest orthophoto |
| Street-level image | solved pose (structure from motion), then refined on control points | configuration: what is on which side, parking, arrows, entrances | published positions off by metres to tens of metres; image left and right become object sides only through the camera heading; pixels are never metres |
| Source texture of a model | its UV mapping | a camera-free channel registered to the official polygon | usable when its measured effective resolution is fine enough |

## Bounds that held

| Step | Bound | What happened outside it |
|---|---|---|
| edge alignment of model edges on the image gradient | search within 0.75 m | at 2 m it locked onto storey periodicity and JPEG 8 x 8 block edges: false shifts of 1.4 to 1.9 m |
| cross-check of two rectified views of one facade | correlation within 1.5 m, below half a window bay | unbounded phase correlation locked one whole bay, 3.9 m |
| reading boxes on a rectified sheet | at least 40 px per metre | at 20 px per metre bays were misplaced by 1.7 m |
| locating an edge near a read box | strongest step within 0.4 m of the read edge | sliding a box to maximum contrast moved one window by up to 0.8 m between sources |
| measured edge | two sources within 0.3 m | two disjoint clusters about 0.7 m apart are glass bottom and sill: report the midpoint with half the distance as uncertainty |
| too coarse or too oblique | effective resolution above 0.35 m, or view angle above 70 degrees | observations from such views did not agree with better ones |

## Grouping the surface first

One wall polygon is not a facade: a building delivered 261 wall polygons that form 236 physical facades. Group polygons that are vertical, share orientation (within about 8 degrees) and plane (within about 0.4 m) and touch (within about 0.3 m). Keep the member polygon ids; never merge the authoritative geometry. The facade frame is u along the wall, v up, origin at the lower left.

## Heights for ground projection

Project aerial pixels onto a terrain model in the same height system as the camera matrices. Height fields in image metadata can sit in another datum, tens of metres away from the terrain: test with one footprint overlay before trusting them.
