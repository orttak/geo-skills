# City model standards: where to look

Pointers only. The documents are not copied or summarised here.

Last verified: 2026-12-15. Review when CityGML, CityJSON or 3DCityDB publishes a new version.

Authority order: standard, then official schema, then tool behaviour, then project finding. Where a standard's HTML rendering and its XSD disagree (multiplicities in the data dictionary are one known case), the XSD leads.

| Standard and version | Document | Where | When to look | Where inside |
|---|---|---|---|---|
| CityGML 3.0 Conceptual Model | OGC 20-010 | https://docs.ogc.org/is/20-010/20-010.html | a class, space concept or LoD definition; a tool's output contradicts the definition | by module: Core, Construction (7.15, 8.15: openings, fillings), Building (8.17), Transportation, Generics |
| CityGML 3.0 GML Encoding | OGC 21-006r2 | https://docs.ogc.org/is/21-006r2/21-006r2.html | how a class is written in XML; namespaces | the module's XSD is normative |
| CityGML 3.0 Users Guide | OGC 20-066 | https://docs.ogc.org/guides/20-066.html | what changed from 2.0; worked examples | 7.4.4 for LoD and openings |
| CityGML 2.0 Encoding | OGC 12-019 | https://portal.ogc.org/files/?artifact_id=47842 | data delivered as 1.0 or 2.0 (most official German data) | 10.3 Building; 10.3.3 boundary surfaces and openings; 10.3.9 conformance requirements; Annex C code lists |
| CityJSON 2.0 | cityjson.org | https://www.cityjson.org/specs/2.0.1/ | object types, parent and child rules, extensions, what core lacks | "City Objects", "Extensions"; Transportation objects have no traffic space in core |
| 3DCityDB v5 | docs.3dcitydb.org | https://docs.3dcitydb.org | relational mapping of features, properties and geometry | "Relational schema" |

## Code lists

| List | Where | When |
|---|---|---|
| AdV building function (German official data: ALKIS `31001_*`, ATKIS `51*`, `53*`) | https://repository.gdi-de.org/schemas/adv/citygml/Codelisten/BuildingFunctionTypeAdV.xml | a function or usage code from German state data |
| AdV roof type | same repository | `roofType` from German state data (1000 flat, 3100 gabled, 3200 hipped) |
| SIG3D code lists | https://www.sig3d.org | `roofType` and installation function where no national list applies (a different numbering from AdV: 1000 flat, 1030 gabled, 1040 hipped); installation function 1000 is a balcony |
| Road2CityGML3 code lists | publication by its authors, CC BY 4.0 | function and usage of traffic spaces and areas |

Pick the list from the dataset's origin (its CRS and provider tell the country). A count of "buildings" over German state data includes walls, canopies and bridges unless their function codes are excluded: say which codes were excluded.
