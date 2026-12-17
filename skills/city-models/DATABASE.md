# Querying a 3DCityDB v5

Patterns taken from the context the TUM 3DCityDB MCP server generates (Apache-2.0), in our own words. Fetch the dataset-specific context first; this file is the fallback and the checklist.

## Schema in four sentences

Every object is a row in `feature` with an `objectclass_id`. Every attribute, relation and geometry reference is a row in `property`. Geometry lives in `geometry_data` and is reached through the property that names its role and LoD. Class ids and namespace ids differ per installation: read them from `objectclass` and `namespace`.

## Rules

| Rule | Reason |
|---|---|
| Join geometry through `property` (`property.val_geometry_id`, `property.name` is the role such as `lod2Solid`, `property.val_lod` is the LoD), never through `geometry_data.feature_id` alone | a feature holds several geometries; the direct join mixes LoDs and counts a building two or three times |
| `val_relation_type = 1` goes from a space to its boundary or contained feature (Building to WallSurface to WindowSurface; TrafficSpace to TrafficArea); `0` goes from a space to a child space | the two are different relations; a chain query names the type at every hop |
| A nested property (height is one) keeps its value in a child row: join `property` to `property` on `parent_id`, read the child named `value` | the parent row's value columns are empty |
| The grain of the result is the entity asked about: one row per feature, with multi-valued attributes (addresses) aggregated | a 1:N join multiplies features; the same id on two rows is a query error, not a result |
| "Has at least one" is an `EXISTS` subquery | a join for existence multiplies rows |
| Group addresses by street and city | the same street name exists in several cities; some exports put the house number into the street field |
| Volume is `CG_Volume(CG_MakeSolid(geom))` on a closed geometry of type solid; area of tilted surfaces is `CG_3DArea` | planar functions return the footprint |
| A result of zero rows, all nulls or a single zero is a failed query until shown otherwise | the usual cause is a wrong column, a missing role filter or a missing `CG_MakeSolid` |
| Every number and id in the answer comes from a query result of this turn | anything else is invented |

Geometry type codes in `geometry_properties->>'type'`: 5 polygon, 6 composite surface, 7 triangulated surface, 8 multi-surface (areas); 9 solid, 10 composite solid, 11 multi-solid (volumes).

## Capability probe

SFCGAL functions exist in the catalogue and can still fail at run time when PostGIS was built against an older SFCGAL. Run the function once on a literal geometry; advertise only what answered, and name the substitute for what did not.

## Access

Read-only is a property of the database role, never of the prompt. Write access, where it exists, validates the new value, refuses a geometry in another CRS, runs in a transaction and appends to an audit log.
