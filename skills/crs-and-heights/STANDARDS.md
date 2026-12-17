# Reference systems and standards: where to look

Pointers only. Go to the source when the condition in "When to look" holds; keep a copy outside the repository if you need one offline.

Last verified: 2026-12-15. Review when PROJ, GDAL or PostGIS changes its major version, or when a national height system is replaced.

Authority order when sources disagree: standard, then official schema, then tool behaviour, then project finding.

| Source | Identifier | Where | When to look | Where inside |
|---|---|---|---|---|
| EPSG Geodetic Parameter Dataset | epsg.org | https://epsg.org | a code's axis order, unit, area of use or whether it is 2D, 3D or compound | the code's page: "Axes", "Extent" |
| PROJ | proj.org | https://proj.org | which transformation and which grid a pair of systems needs | `projinfo -s <source> -t <target> --summary`; "Network capabilities" for grid download |
| OGC Abstract Specification Topic 2: Referencing by coordinates | OGC 18-005r4 (ISO 19111:2019) | https://docs.ogc.org/as/18-005r4/18-005r4.html | compound CRS, coordinate epoch, datum ensemble | clauses on compound CRS and coordinate metadata |
| OGC Simple Feature Access, Part 1 | OGC 06-103r4 | https://www.ogc.org/standards/sfa | what "valid" and "simple" mean for 2D geometry; ring orientation | clause 6.1 geometry object model |
| ISO 19107 Spatial schema | ISO 19107:2019 | paid | solids, shells and orientation in 3D; cite by number only | n/a |
| GeoTIFF | OGC 19-008r4 | https://docs.ogc.org/is/19-008r4/19-008r4.html | pixel-is-area against pixel-is-point; vertical CRS keys | raster type and GeoKey sections |
| German height systems | DHHN2016 (EPSG:7837), DHHN92 (EPSG:5783), quasigeoid GCG2016 | https://www.bkg.bund.de | heights from German official data against GNSS or ellipsoidal heights | BKG reference systems pages |
| German horizontal system | ETRS89 / UTM zone 32N (EPSG:25832), zone 33N (EPSG:25833); compound with DHHN2016 heights: EPSG:25832+7837 | EPSG | official data from German states | n/a |

## Functions that ignore Z

A function from the left column answers for the footprint when given 3D input. Use the right column, or state that the dimension was dropped.

| Library | Footprint only | Reads Z |
|---|---|---|
| PostGIS | `ST_Area`, `ST_Length`, `ST_Distance`, `ST_DWithin`, `ST_Intersects`, `ST_Contains`, `ST_Within`, `ST_Buffer`, `ST_Centroid`, `ST_IsValid`, `ST_Intersection`, `ST_Union`, `ST_Difference` | `ST_3DDistance`, `ST_3DDWithin`, `ST_3DIntersects`, `ST_3DLength`, `ST_3DExtent`, `ST_ZMin`, `ST_ZMax`; with SFCGAL: `CG_3DArea`, `CG_Volume(CG_MakeSolid(...))`, `CG_3DIntersection` |
| GEOS, Shapely | every predicate and measure, including `equals` and `area` | none: write the 3D comparison yourself or use a 3D validator |

Probe an unfamiliar function on one literal geometry with a known answer before trusting it on data.

## Datum grids

A height or datum transformation needs its grid file. Without the grid many tools fall back to a coarser path or leave heights unchanged, without an error. Run `projinfo -s <source> -t <target>` and read which grid the chosen operation names and whether it is available; state the result in the crossing line.
