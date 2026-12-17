# Road-space standards: where to look

Pointers only. Last verified: 2026-12-15. Review when CityGML, CityJSON or ASAM OpenDRIVE publishes a new version.

Authority order: standard, then official schema, then tool behaviour, then project finding.

| Standard and version | Document | Where | When to look | Where inside |
|---|---|---|---|---|
| CityGML 3.0 Conceptual Model | OGC 20-010 | https://docs.ogc.org/is/20-010/20-010.html | what Road, Section, Intersection, TrafficSpace, AuxiliaryTrafficSpace, TrafficArea, Marking, ClearanceSpace and granularity mean | Transportation module |
| CityGML 3.0 encoding, `transportation.xsd` | OGC 21-006r2 | https://docs.ogc.org/is/21-006r2/21-006r2.html | multiplicities (granularity is exactly one; predecessor and successor are zero to many). The HTML data dictionary prints some wrongly: the XSD leads | the module XSD |
| CityJSON 2.0 | cityjson.org | https://www.cityjson.org/specs/2.0.1/ | which transport objects core has, and the extension mechanism | "City Objects", "Extensions" |
| ASAM OpenDRIVE | 1.6, 1.7, 1.8 | https://www.asam.net/standards/detail/opendrive/ | road reference line, lane sections, lane links, junctions, header offset | "Roads", "Lanes", "Junctions" |
| ASAM OpenDRIVE with CityGML concept | 1.0.0 | asam.net | linking the two: it recommends an optional one-way link from an OpenDRIVE object to one CityGML object and assumes a finished HD map | whole document is short |
| Road2CityGML3 guideline | publication, CC BY 4.0 | by its authors | modelling surveyed road polygons as CityGML 3.0 with code lists; granularity "way" with the function on the area | code list annex |
| SUMO network format | docs | https://sumo.dlr.de/docs/Networks/PlainXML.html | explicit connections, edge and lane attributes | "Connection Descriptions" |
| CommonRoad format | documentation | https://commonroad.in.tum.de | lanelet adjacency, successor conventions, user types | format specification |
| National traffic sign catalogue (Germany: StVO Anlage 1 to 4) | law | https://www.gesetze-im-internet.de/stvo_2013/ | the meaning of a sign: read the official name, never guess from a code | the Anlage of the sign number |
| National street design guidance (Germany: RASt 06, ERA, EFA; FGSV) | paid | fgsv-verlag.de | plausible dimension ranges as priors. Cite by number; take values only from what was actually read | n/a |

A term the standard defines is used as the standard defines it. Project words for project things (corridor, piece, pocket, port) live in the project glossary.
