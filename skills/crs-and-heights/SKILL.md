---
name: crs-and-heights
description: Coordinates, CRS, heights and units of spatial data. Load before computing with it. Use when coordinates, heights, rasters, vectors, point clouds, meshes, networks or city models are read, compared, converted or measured, or when a result is shifted, offset in height, mirrored, reversed, scaled or implausible.
---

Every dataset has a **frame** (how its numbers map to the world) and a **data model** (what kind of thing the numbers describe). Most spatial errors are two datasets silently disagreeing on one of them, and they return a plausible number instead of an error. Name both before computing.

## 1. Fill a frame card for every input and every output

Read each field from the data or its metadata. A field you could not read is written `unknown`, and `unknown` is a finding to report. Resolve every code (EPSG, URN) through the registry or a library call and quote the name it returns: a code expanded from memory is a guess.

| Field | Read |
|---|---|
| Horizontal CRS | EPSG code or WKT; projected or geographic. A file that declares none has none: find it in the provider's documentation, then write it into your copy |
| Vertical reference | ellipsoidal, a named height system, relative to ground, or none. Ellipsoidal and physical heights differ by tens of metres |
| Units | metre, degree, foot, pixel, centimetre in an attribute |
| Axis order | as stored and as the function expects: east-north or north-east, longitude-latitude or latitude-longitude |
| Dimension | of the coordinates (2D, 2.5D, 3D) and of the CRS. A 2D CRS holding Z values needs its own named height reference |
| Origin and scale | local offset, transform, geotransform, scene origin. Read it from where the tool stores it |
| Precision | storage type against coordinate magnitude; decimals written by the exporter; snapping tolerance of the reader |
| Epoch | acquisition or survey date, per object when the dataset mixes dates |
| Resolution | native, delivered and effective. A service that resamples adds pixels, not detail |
| Direction | for lines and networks: digitised direction against travel, stationing or flow direction |

Done when every dataset in the task has a card and each field holds a value or `unknown`.

## 2. Name the data model

| Data model | Is | "Valid" means | Compare with |
|---|---|---|---|
| Raster | values on a grid | georeferenced; resolution, bands and nodata stated | per-cell error at the stated resolution |
| Vector 2D | points, lines, polygons in a plane | simple, closed, consistently oriented rings | distance, area overlap, topology |
| Surface 2.5D | one height per position | complete over its extent; bare earth or with objects stated | height difference per position |
| Vector 3D | boundary surfaces enclosing volume | planar polygons, closed shell, outward faces | surface distance, volume, validity report |
| Semantic 3D city model | classified objects with attributes and relations; geometry hangs off them | schema-valid, geometry-valid and semantically consistent | per object: class and relations first, then geometry |
| Point cloud | unordered samples | density, classification and height datum stated | point-to-surface distance |
| Network graph | nodes, links, permissions | connected where it claims passage | reachability, per-link attributes |
| Image with camera | pixels plus pose and intrinsics | pose and calibration stated with their accuracy | reprojection error in pixels |

A **measure** belongs to one data model. Take the measure in the model the claim is about: a claim about a 3D building is judged in 3D, even when a 2D footprint overlap is easier to compute. Confirm that the function you call reads Z: most planar geometry functions accept 3D input and answer for its footprint, including area, distance, intersection, equality and validity.

## 3. At every crossing, state what is lost

A **crossing** is any step whose input and output differ in frame or data model. Write one line per crossing: what changes, what is lost, how the loss is bounded.

- Frame to frame: the transformation used, its accuracy, whether height was transformed too, and whether the datum grid it needs was available.
- Raster to vector, or back: the cell size becomes the error floor; state cell-as-area or cell-as-centre.
- 3D to 2D: height and overhangs are dropped.
- Semantic model to mesh: classes, ids and relations are dropped.
- Encoding to encoding (CityGML, CityJSON, IFC, OpenDRIVE): call the Skill tool with "city-models".
- World coordinates into single-precision types or short decimal text: subtract a local origin in double precision first, and compute orientation and area in local coordinates.
- Image to world: call the Skill tool with "aerial-street-imagery".

Done when every crossing in the pipeline has its line.

## 4. After every step, account

A step that ran without error has proved nothing yet. After each step, run one check that could fail:

- count in against count out, naming every dropped or duplicated object;
- the extent of the output against the extent you expect;
- one number recomputed a second way, or one object looked at over imagery or in a viewer.

Output that is empty, all zero or all null means the step is wrong until shown otherwise.

Done when each step has its check and the result of the check is in the report.

## 5. Record the frame in the output

Write the frame card into the output: the CRS with its vertical reference in the file itself, or a sidecar beside it. A frame stated only in the reply is lost when the file is handed on.

## When a result looks wrong

Test frame disagreements first, in this order, each with one falsifiable prediction: units, axis order, CRS assigned instead of transformed, vertical reference, origin or offset, line direction, precision, tolerance, epoch.

When planning new work, read [PLANNING.md](PLANNING.md). When reviewing code, read [SMELLS.md](SMELLS.md). For which reference system or standard to consult, and which functions ignore Z, read [STANDARDS.md](STANDARDS.md). If `LOCAL.md` exists here, read it for local tools.
