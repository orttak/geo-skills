# Spatial code smells

For code review. Each is a judgement call: what it is, then how to fix it. A smell that keeps recurring becomes an automated check in the repository that owns the code.

| Smell | What it is | Fix |
|---|---|---|
| Naked coordinate | a number pair or triple travelling without its frame | carry the frame with the data |
| Silent reprojection | a transformation with no stated method or accuracy | write the crossing line |
| Assigned CRS | a label changed where a transformation was needed | transform |
| Degree arithmetic | length, area or buffer on geographic coordinates | projected or geodesic computation |
| Swapped axes | latitude and longitude passed in the order the function does not expect; the result stays plausible | read the function's documented order; test with one known pair |
| Lost height | a 2D operation on 3D data; Z dropped without a word | choose the dimension explicitly and state it |
| Planar function on 3D input | geometry with Z given to a function that reads only X and Y (area, distance, intersects, equals, is-valid) | a 3D function or a 3D validator; or drop the dimension explicitly |
| Measure in the wrong model | a 3D claim judged by a 2D measure, a vector result by a raster measure | measure in the model of the claim |
| Mixed height systems | ellipsoidal heights compared with physical heights | name both vertical references; transform with the geoid grid |
| World coordinate in single precision | large coordinates in a float32 type or written with six significant digits | local origin in double precision first |
| Absolute-coordinate geometry test | orientation, area or planarity computed on full projected coordinates | compute in local coordinates |
| Assumed origin | the scene or tile origin taken from a guess such as the envelope corner | read the origin where the tool stores it |
| Reversed line | digitised direction used as travel or flow direction | check the provider's convention on one known one-way; reverse once, in one place |
| Double flip | a direction correction applied in two layers | correct at the reader only; test with a known case |
| Embedded tolerance | an unexplained threshold number | name it; state its source (standard, project decision, measurement) |
| Wide tolerance to make it pass | a snap or merge distance raised until the validator is quiet | keep the smallest tolerance that explains the defect; compare findings before and after |
| Upsampled detail | resolution claimed from a resampled delivery | state native and effective resolution |
| Mixed epochs | datasets of different years compared as one state | carry the date; the newer adequate observation leads |
| Assumed validity | the model changed and no validator ran | validate and keep the report |
| Silent drop | an input object missing from the output with no reason given | list every dropped object with its reason |
| Distance threshold as filter | objects kept only within N metres of something, the rest vanishing | report what the filter removed; give the removed objects a status |
| Self-confirming test | the expected value recomputed with the same library | independent source: control point, published example, second tool |
| Frame only in the reply | CRS or vertical reference stated in the report, absent from the file | write it into the file or a sidecar |
| Double-counted LoD | an area or volume total with no LoD and geometry role chosen | one LoD, one role; state both with the result |
| Unqualified identifier | ids that differ only by letter case, or ids reused across objects | treat ids as case-sensitive; check uniqueness on read; never use them as file names on a case-insensitive file system |
| Mojibake text | attribute strings decoded with the wrong code page | declare the encoding on read and write; normalise before matching names |
