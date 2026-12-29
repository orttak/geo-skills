---
name: city-models
description: CityGML, CityJSON and 3DCityDB datasets. Load before opening the file. Use when a .gml or CityJSON file or a city database is read, counted, measured, queried, written or converted (how many windows, which buildings, what area or height), or when a question involves LoD, boundary surfaces, openings, codelists, generic attributes or gml:ids.
---

A city model is **classified objects with relations**; geometry hangs off them by role and LoD. The standard defines hundreds of classes; a dataset uses a handful. What matters is what this dataset contains, and that is read from the data.

For a definition, version comparison or download request, go straight to [STANDARDS.md](STANDARDS.md). Give the document number or release, the relevant clause or schema file and the publisher link. Use `LOCAL.md` for offline copies if available. The dataset steps below apply when working on actual data.

## 1. Make the dataset card

Run the profiler listed in [TOOLS.md](TOOLS.md) for the format and keep its report beside your working copy. The **card** states: standard version and encoding, reference systems, extent with heights, LoDs present, object count per class, geometry count per type, generic attribute names, and how objects nest.

Counts and totals come from the card or from a query. Before reporting a class, property or LoD as absent, check that the profiler covered it, including any declared extension. Query the source if coverage is unclear.

The version decides the rules: openings exist only in LoD3 and LoD4 in CityGML 2.0 and in every LoD in 3.0; 3.0 fills an opening with a surface or with a space of its own. Official data is often older than it is labelled.

Done when the card exists and agrees with the frame card from "crs-and-heights" (call the Skill tool with "crs-and-heights" if you have none).

## 2. Hold four rules of the model

- **Space and boundary.** A space has volume (Building, Room, TrafficSpace). A boundary is a surface that bounds it (WallSurface, RoofSurface, GroundSurface) and is an object of its own with its own geometry.
- **Geometry by role and LoD.** One object can carry several geometries: one per LoD, or a solid and a multi-surface at the same LoD. Choose one LoD and one role for each measure and state both.
- **Inheritance.** A class carries the properties of all its ancestors.
- **Containment chain.** Follow stated relations from parent to child: a window belongs to its wall, a traffic area to its traffic space. Objects high in the chain often carry no geometry; the geometry sits at the end. Test spatial containment only where no relation is stated.

A class name says how the producer encoded a thing, which can differ from what the thing is: a roof window delivered as an anonymous installation, several faces of different directions under one surface id, one facade split into many wall polygons. Read the geometry before trusting the label.

## 3. Resolve codes and name the source of a value

A code value needs its codelist, looked up by class and attribute together: the same attribute name on another class has another list. Use the list the dataset names, or the national one in [STANDARDS.md](STANDARDS.md). A code with no entry is reported as the raw code.

"Area", "height", "volume", "use", "age" and "address" each have several sources: a stored attribute, a generic attribute, or a value computed from geometry at one LoD. Name the source with every such value. Where two or three sources exist, report each with its source; where more exist, ask which is meant.

A polygon with interior rings already excludes its openings, and the fillings are separate objects. Say whether an area is the outline, the outline minus holes, or includes fillings, and subtract openings once.

## 4. Keep identity

Ids are case-sensitive and must be unique in the file; check uniqueness on read, because merged sources repeat ids. Tools that re-export may issue new ids on every run: match objects across versions by a stable key you carry, and count what did not match.

## 5. Change the model through a tool that keeps it consistent

Writing an object touches its relations, its geometry roles and its envelope together. Use the library or importer in TOOLS.md; before writing a converter, parser or geometry routine of your own, read "Before writing new code" there. After any change, read the written file back, compare its card with the card before (counts per class, relations, ids), then call the Skill tool with "city-model-validation".

Done when the card of the written file is in the report beside the card of the input, with every difference explained.

To convert between encodings, read [CONVERSION.md](CONVERSION.md). To query a 3DCityDB, read [DATABASE.md](DATABASE.md). If `LOCAL.md` exists here, read it for local tools.
