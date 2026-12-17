# Converting between encodings

Every conversion is a crossing: write what is lost. Check a conversion by cards, never by "it ran": card of the input, card of the output, differences explained.

| From, to | Use | What is lost or changed (observed) |
|---|---|---|
| CityGML 1.0 or 2.0 to 3.0 | `citygml-tools upgrade` | classes are mapped to the 3.0 model. Compare the two cards class by class |
| One CRS to another | `citygml-tools reproject` | write the crossing line: which transformation, whether heights were transformed |
| CityGML 3.0 to CityJSON | `citygml-tools to-cityjson` | [CityJSON 2.0.1 Transportation](https://www.cityjson.org/specs/2.0.1/) represents section and intersection distinctions with attributes and traffic areas as semantic surfaces. Check one converted Road for identifiers, surface types and indices, and traffic-space relationships. Record what the installed converter preserves and map required losses explicitly |
| CityJSON to CityGML | `citygml-tools from-cityjson` | extension objects need their own mapping |
| OpenDRIVE to CityGML | `tum-gis/rtron` | the model is parametric (reference line plus width functions): a surveyed polygon cannot enter it; granularity is lane only; lane links are copied, not checked |
| CityGML to a mesh (OBJ, glTF) | the modelling application | classes, ids, relations and codes. Keep the semantic file as the master and the mesh as a product of one named version of it |
| Import into an application and export again | the application | round trips can drop what the application does not model (sections, intersections, successors, centre lines). Run one round trip on a sample and compare cards before relying on it |
| Any format into a 3D validator's input | a small converter | a validator that reads only CityJSON receives surfaces as generic objects; state that semantics were not checked there |

Rules that hold for every conversion:

- The output declares its CRS with its vertical reference (`srsName` on the envelope in GML; `metadata.referenceSystem` in CityJSON). An importer given no CRS guesses or refuses.
- Ids stay unique. Where the source repeats an id, the converter suffixes it and reports how many.
- Polygons the target writer refuses (fewer than three distinct corners, area near zero) are counted and listed, never silently skipped.
- Schema validity of the output is checked after every conversion: provenance text placed into an enumerated field made files invalid for several versions before anyone looked.
