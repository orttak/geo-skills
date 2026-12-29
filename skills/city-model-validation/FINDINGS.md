# What findings turned out to be on real data

What a code means is in the [Atlas](ATLAS.md). This table adds causes that were confirmed on real building data and what to look at. Codes are written as CityDoctor writes them; `CGML_` codes come from the modelling application's own checks and are explained here because the Atlas does not hold them.

| Code | Cause seen | Look at |
|---|---|---|
| `GE_R_TOO_FEW_POINTS` | a polygon of about 1e-6 m2 in the source; a repair that squashed a millimetre triangle to a line | whether the writer refuses the whole file because of it |
| `GE_R_SELF_INTERSECTION` | needle polygons, millimetres wide, between two surfaces; thin closure polygons from an automatic shell closure | the width of the polygon: 2 x area / longest edge |
| `GE_P_NON_PLANAR_POLYGON_DISTANCE_PLANE` (also `..._NORMALS_DEVIATION`) | source coordinates rounded per corner; an earlier flatten that moved a shared corner and bent the neighbours | the deviation in millimetres; whether the polygon is a protected source roof |
| `GE_P_INTERIOR_DISCONNECTED` | a needle hole a few millimetres wide along a roof seam in official data | whether the hole is an opening at all (narrower than 1 cm is not) |
| `GE_P_INTERSECTING_RINGS` | overlapping openings, typical of rule-placed windows | the placement step |
| `GE_S_NOT_CLOSED` | opening corners written 1e-8 to 1e-5 m off the corners of their wall hole; a corner lying inside a neighbour's edge, a T-junction | whether a corner merge of 0.1 mm closes it. A merge of several millimetres made things worse |
| `GE_S_SELF_INTERSECTION` | a false positive of one validator version on valid opening pairs | run the differential check before believing it |
| `GE_S_POLYGON_WRONG_ORIENTATION` | the modelling application showed other face normals after import than the ring order in the file | the ring order in the written file |
| `SE_BS_NOT_WALL` | a sloped face typed as wall, often a centimetre-sized triangle | retyping an official surface changes source semantics |
| `SE_BS_UNFRAGMENTED` | the source groups several faces under one surface id | splitting gives new surface ids and re-parents openings: unsafe as a routine repair |
| `SE_POLYGON_WITHOUT_SURFACE` | on CityGML 3.0 files: the validator does not read window and door fillings; the count equals the number of filling polygons | class `representation` when the count matches |
| `Unknown_error` | corners that differ in the sixth decimal; degenerate polygons | "not checked" for that object |
| `CGML_FILLING_WITHOUT_HOLE` | a window or door polygon does not sit in a hole of its wall. The wall was split after the opening existed and the opening kept its link to the old wall | zero tolerance: no file with this finding is delivered. The geometry validators do not see it |
| `CGML_SHELL_OPEN` | the building was written without a solid because its shell is open. Causes as for `GE_S_NOT_CLOSED` | as for `GE_S_NOT_CLOSED` |
