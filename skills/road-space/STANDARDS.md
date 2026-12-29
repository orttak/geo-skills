# Road-space standards: where to look

Last verified: 2026-12-18 for CityGML, CityJSON and linking references. Review when CityGML, CityJSON or ASAM OpenDRIVE publishes a new version.

Use the applicable standard for requirements. Cite guidelines, concept papers and worked examples as modelling choices.

| Standard and version | Document | Where | When to look | Where inside |
|---|---|---|---|---|
| CityGML 2.0 Encoding | OGC 12-019 | [PDF](https://docs.ogc.org/is/12-019/12-019.pdf) · [XSD](https://schemas.opengis.net/citygml/transportation/2.0/transportation.xsd) | distinguish a 2.0 road and its areas from the 3.0 spatial model | §10.7, `TransportationComplexType` |
| CityGML 3.0 Conceptual Model | OGC 20-010 | [Part 1](https://docs.ogc.org/is/20-010/20-010.html) | Road, Section, Intersection, TrafficSpace, AuxiliaryTrafficSpace, TrafficArea, Marking, ClearanceSpace and granularity | §§7.11 and 8.11 |
| CityGML 3.0 GML Encoding | OGC 21-006r2 | [Part 2](https://docs.ogc.org/is/21-006r2/21-006r2.html) · [transportation.xsd](https://schemas.opengis.net/citygml/transportation/3.0/transportation.xsd) | XML multiplicities and link types | `TrafficSpaceType` requires one granularity and allows zero to many predecessors and successors. Check the published XSD if the HTML differs |
| CityJSON 2.0 | 2.0.2 | [Specifications](https://www.cityjson.org/specs/2.0.2/) | identify core transport objects and check any `+TrafficSpace` definition against its declared extension | §§2.12 and 8 |
| ASAM OpenDRIVE | 1.6, 1.7, 1.8 | [ASAM editions](https://www.asam.net/standards/detail/opendrive/) | road reference line, lane sections, lane links, junctions, header offset | Roads, Lanes, Junctions in the input revision |
| ASAM OpenDRIVE with CityGML | Concept paper 1.0.0 | [ASAM publication](https://www.asam.net/standards/asam-opendrive-with-citygml/) · [full text](https://publications.pages.asam.net/standards/ASAM_OpenDRIVE_with_CityGML/index.html) | linking existing HD map objects to CityGML by identifier | §7.4 link direction, §8.2 proof-of-concept pipeline |
| Road2CityGML3 | TUM guideline 1.0 | [Guideline and data](https://tum-gis.github.io/road2citygml3/) | modelling surveyed polygons and selecting granularity | §1.5 examples, §2.2.4 codelists, §2.4 topology, §§3.2–4 intersections, spaces and areas |
| Spatio-Semantic Road Space Modeling | Schwab, Beil and Kolbe (2020) | [DOI 10.3390/su12093799](https://doi.org/10.3390/su12093799) | trace a worked OpenDRIVE conversion for vehicle and pedestrian simulation | §3.3 Model Preparation Pipeline |
| SUMO network format | docs | https://sumo.dlr.de/docs/Networks/PlainXML.html | explicit connections, edge and lane attributes | "Connection Descriptions" |
| CommonRoad format | documentation | https://commonroad.in.tum.de | lanelet adjacency, successor conventions, user types | format specification |
| National traffic sign catalogue (Germany: StVO Anlage 1 to 4) | law | https://www.gesetze-im-internet.de/stvo_2013/ | the meaning of a sign: read the official name, never guess from a code | the Anlage of the sign number |
| National street design guidance (Germany: RASt 06, ERA, EFA; FGSV) | paid | fgsv-verlag.de | plausible dimension ranges as priors. Cite by number; take values only from what was actually read | n/a |

A term the standard defines is used as the standard defines it. Project words for project things (corridor, piece, pocket, port) live in the project glossary.
