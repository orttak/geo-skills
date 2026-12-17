# Finding codes

What a code means, where it usually comes from, and what to look at. Codes follow the CityDoctor naming (`GE_` geometry, `SE_` semantics; `R` ring, `P` polygon, `S` solid); `CGML_` codes come from the modelling application's own checks. Causes marked "observed" were confirmed on real data; the others are the usual explanation.

| Code | Means | Usual cause | Look at |
|---|---|---|---|
| `GE_R_TOO_FEW_POINTS` | a ring has fewer than three distinct corners or no area | a polygon of about 1e-6 m2 in the source (observed); a repair that squashed a millimetre triangle to a line (observed) | whether the writer refuses the whole file because of it |
| `GE_R_CONSECUTIVE_POINTS_SAME` | two consecutive corners coincide | a weld or snap merged corners | the merge tolerance that ran before |
| `GE_R_SELF_INTERSECTION` | a ring touches or crosses itself | needle polygons, millimetres wide, between two surfaces (observed); thin closure polygons from an automatic shell closure (observed) | the width of the polygon: 2 x area / longest edge |
| `GE_P_NON_PLANAR_POLYGON_DISTANCE_PLANE` (also `..._NORMALS_DEVIATION`) | a corner lies off the polygon's plane by more than the tolerance | source coordinates rounded per corner (observed); an earlier flatten that moved a shared corner and bent the neighbours (observed) | the deviation in millimetres; whether the polygon is a protected source roof |
| `GE_P_INTERIOR_DISCONNECTED` | holes touch each other or the outline | openings placed edge to edge; a needle hole a few millimetres wide along a roof seam in official data (observed) | whether the hole is an opening at all (narrower than 1 cm is not) |
| `GE_P_INTERSECTING_RINGS` | two rings of one polygon cross | overlapping openings, typical of rule-placed windows (observed) | the placement step |
| `GE_S_NOT_CLOSED` | an edge of the shell is used by one polygon only | opening corners written 1e-8 to 1e-5 m off the corners of their wall hole (observed); a corner lying inside a neighbour's edge, a T-junction (observed); a missing surface | whether a corner merge of 0.1 mm closes it. A merge of several millimetres made things worse |
| `GE_S_SELF_INTERSECTION` | two polygons of the shell cross beyond a shared edge | overlapping parts in the source; also a known false positive of one validator version on valid opening pairs | run the differential check before believing it |
| `GE_S_NON_MANIFOLD_EDGE` | an edge is shared by three or more polygons | an inner face inside the volume; two parts touching along a line | whether the parts should be separate building parts |
| `GE_S_NON_MANIFOLD_VERTEX` | two parts of the shell meet in one corner only | two blocks touching at a corner | same |
| `GE_S_MULTIPLE_CONNECTED_COMPONENTS` | one solid in several pieces | a detached superstructure in the same solid | building part or installation |
| `GE_S_POLYGON_WRONG_ORIENTATION` | a polygon faces into the building | a flipped face in the source or after an edit | the written ring order. Face normals shown by a modelling application after import can differ from the ring order in the file (observed): judge by the file |
| `GE_S_ALL_POLYGONS_WRONG_ORIENTATION` | every polygon faces inward | the source wrote rings clockwise | same |
| `SE_BS_NOT_WALL` | a wall surface tilts more than 45 degrees | a sloped face typed as wall, often a centimetre-sized triangle (observed) | retyping an official surface changes source semantics |
| `SE_BS_NOT_GROUND` | a ground surface does not face down | a floor typed as ground, or a flipped ground | same |
| `SE_BS_UNFRAGMENTED` | one surface holds polygons of several directions | the source groups several faces under one surface id (observed) | splitting gives new surface ids and re-parents openings: unsafe as a routine repair |
| `SE_POLYGON_WITHOUT_SURFACE` | a polygon belongs to no boundary surface | on CityGML 3.0 files: the validator does not read window and door fillings (observed); the count equals the number of filling polygons | class `representation` when the count matches |
| `Unknown_error` | the validator stopped on this object | corners that differ in the sixth decimal; degenerate polygons (observed) | "not checked" for that object |
| `CGML_FILLING_WITHOUT_HOLE` | a window or door polygon does not sit in a hole of its wall | the wall was split after the opening existed and the opening kept its link to the old wall (observed) | zero tolerance: no file with this finding is delivered. The geometry validators do not see it |
| `CGML_SHELL_OPEN` | the building was written without a solid because its shell is open | as `GE_S_NOT_CLOSED` | same |

A code that is not in this table is unknown here: report it with the validator's own text.
