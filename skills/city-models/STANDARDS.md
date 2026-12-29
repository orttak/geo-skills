# City model standards: where to look

Last verified: 2026-12-18 for document and schema links. Review when OGC, CityJSON or 3DCityDB publishes a new edition.

## Choose the reference

Read the CityGML namespace URI or the CityJSON `version` and `extensions` first. Use the conceptual model for meaning and the matching encoding for the file. For XML element order, types and multiplicity, check the published module XSD. Record any discrepancy with the rendered data dictionary or a vendor schema.

| Edition | Publisher document | When to use it | Where inside |
|---|---|---|---|
| CityGML 1.0 | [OGC 08-007r1, Encoding Standard (PDF)](https://docs.ogc.org/is/08-007r1/08-007r1.pdf) | legacy 1.0 namespaces | §10 thematic modules, Annex C |
| CityGML 2.0 | [OGC 12-019, Encoding Standard (PDF)](https://docs.ogc.org/is/12-019/12-019.pdf) | 2.0 building surfaces, openings and transport | §§10.3.3–4, 10.3.9, 10.7 and Annex C |
| CityGML 3.0 Part 1 | [OGC 20-010, Conceptual Model Standard](https://docs.ogc.org/is/20-010/20-010.html) | class semantics, relationships, LoD | Transportation §§7.11 and 8.11, Construction §§7.15 and 8.15, Building §8.17 |
| CityGML 3.0 Part 2 | [OGC 21-006r2, GML Encoding Standard](https://docs.ogc.org/is/21-006r2/21-006r2.html) | XML namespaces, properties, references | module requirements and corresponding XSD below |
| CityGML 3.0 guidance | [OGC 20-066, Users Guide](https://docs.ogc.org/guides/20-066.html) | migration examples and rationale | §7.4.4 on LoD and openings, informative |
| CityJSON 2.0.0 | [OGC 20-072r5, CityJSON Community Standard](https://docs.ogc.org/cs/20-072r5/20-072r5.html) | cite the adopted edition | CityJSON Object and City Objects |
| CityJSON 2.0.2 | [CityJSON Specifications](https://www.cityjson.org/specs/2.0.2/) · [other editions](https://www.cityjson.org/specs/overview/) | implementation and interchange | §1 version, §2.12 Transportation, §7.2 sequences, §8 extensions, §9 schemas |
| 3DCityDB v5 | [Relational schema](https://docs.3dcitydb.org/1.4/3dcitydb/relational-schema/) | SQL mapping | Feature, Geometry and Metadata modules, then [DATABASE.md](DATABASE.md) |

For buildings, [VERSIONS.md of the City Model Quality Atlas](https://github.com/orttak/City-Model-Quality-Atlas/blob/main/VERSIONS.md) lists what changed from CityGML 2.0 to 3.0 with the section of each change, and which rules of 3.0 a schema check does not find.

## Download schemas and examples

[OGC publication index](https://www.ogc.org/standards/citygml/) · [OGC schema directory](https://schemas.opengis.net/citygml/). Use the ZIP for related modules. Preserve relative paths and resolve external imports such as GML and XLink before claiming offline coverage.

| Schema package | Common entry points |
|---|---|
| [CityGML 1.0 ZIP](https://schemas.opengis.net/citygml/citygml-1_0_0.zip) | Legacy imports only |
| [CityGML 2.0 ZIP](https://schemas.opengis.net/citygml/citygml-2_0_0.zip) | [cityGMLBase.xsd](https://schemas.opengis.net/citygml/2.0/cityGMLBase.xsd) · [building.xsd](https://schemas.opengis.net/citygml/building/2.0/building.xsd) · [transportation.xsd](https://schemas.opengis.net/citygml/transportation/2.0/transportation.xsd) |
| [CityGML 3.0 ZIP](https://schemas.opengis.net/citygml/citygml-3_0_0.zip) | [core.xsd](https://schemas.opengis.net/citygml/3.0/core.xsd) · [construction.xsd](https://schemas.opengis.net/citygml/construction/3.0/construction.xsd) · [building.xsd](https://schemas.opengis.net/citygml/building/3.0/building.xsd) · [transportation.xsd](https://schemas.opengis.net/citygml/transportation/3.0/transportation.xsd) |
| [CityJSON schema downloads](https://www.cityjson.org/schemas/) · [2.0.2 release](https://github.com/cityjson/specs/releases/tag/2.0.2) | In `schemas/` use `cityjson.schema.json` for documents and `cityjsonfeature.schema.json` for feature records. Keep referenced schemas together. |

For a CityJSON file declaring `"version": "2.0"`, record the schema patch separately (e.g. 2.0.2). Resolve each declared extension by URL and version. The [extensions registry](https://github.com/cityjson/extensions) helps identify a published extension. Report any unchecked extension separately.

For test inputs use [OGC 3.0 encoding examples](https://github.com/opengeospatial/CityGML3.0-GML-Encoding/tree/main/resources/examples). Check older examples against the target release before using them as conformance tests.

## Code lists

| List | Where | When |
|---|---|---|
| AdV building function (German official data: ALKIS `31001_*`, ATKIS `51*`, `53*`) | https://repository.gdi-de.org/schemas/adv/citygml/Codelisten/BuildingFunctionTypeAdV.xml | a function or usage code from German state data |
| AdV roof type | [RoofTypeTypeAdV.xml](https://repository.gdi-de.org/schemas/adv/citygml/Codelisten/RoofTypeTypeAdV.xml) | `roofType` from German state data (1000 flat, 3100 gabled, 3200 hipped) |
| SIG3D code lists | [Building 2.0 directory](https://www.sig3d.org/codelists/citygml/2.0/building/2.0/) | SIG3D `roofType` (1000 flat, 1030 gabled, 1040 hipped) and installation function (1000 balcony) |
| Road2CityGML3 code lists | [TUM guideline 1.0, §2.2.4](https://tum-gis.github.io/road2citygml3/) | function and usage of traffic spaces and areas when using this guideline |

Use the property's `codeSpace` or the provider's documented profile. A CRS alone cannot identify a list. Preserve unresolved codes and state any function codes excluded from building counts.
