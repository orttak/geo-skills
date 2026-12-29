# Glossary

The words the skills think with. A term a standard defines is used as the standard defines it and is not redefined here; go to the standard named in the skill's `STANDARDS.md`. Project-specific words stay in the project's own glossary.

**Frame**: how a dataset's numbers map to the world: horizontal CRS, vertical reference, units, axis order, dimension, origin, precision, epoch, resolution, direction. _Avoid_: projection (one part of it), georeference.

**Frame card**: the filled list of frame fields for one dataset, with `unknown` where a field could not be read.

**Data model**: what kind of thing the numbers describe: raster, 2D vector, 2.5D surface, 3D vector, semantic city model, point cloud, network graph, image with camera. _Avoid_: format (an encoding of a data model).

**Measure**: a way of saying two things are equal or one is valid, belonging to one data model.

**Crossing**: a step whose input and output differ in frame or data model. Each has a stated loss.

**Account**: the check after a step that could fail: counts in and out, extent, one value recomputed another way.

**Dataset card**: what one city model dataset actually contains: version, reference systems, extent, LoDs, counts per class and geometry type, attribute names, nesting.

**Finding**: one validator's claim about a model, with the validator's name and version. _Avoid_: error (a finding can be a limit of the validator).

**Defect**: what is wrong in the model, whatever tool reports it. One code can stand for several defects, and one defect has a code in several tools. Ids come from the City Model Quality Atlas.

**Requirement**: a rule of one version of a standard. A tool or a delivery profile can ask for more.

**Inherited, introduced**: a finding present in the unchanged source, or new since.

**Verdict**: pass, fail or not checked. Not checked is never a pass.

**Working copy, snapshot**: the copy a change is made on, and its saved state from before the change. The source is read-only.

**Draft**: a machine-validated result that no person has accepted yet.

**Blocked**: a documented limit: the work cannot proceed without changing something protected or without evidence that does not exist.

**Facade group**: the wall polygons that form one physical facade. _Avoid_: wall (one polygon), surface.

**Opening**: a window or door: a hole in its wall plus a filling on the hole's corners.

**Observed, inferred, uncertain**: existence classes of an element. Only the first is built without review.

**Observed, declared, inferred, assumed**: classes of a fact. Unknown stays unknown.

**Hypothesis**: a model, a map or an earlier decision treated as something evidence may revise.

**Adequate**: an observation that covers the target, in the right direction, readable, at a resolution that can answer.

**Channel**: an independent way of seeing the same surface: another flight strip, another sensor, the source's own texture. Two images from one channel are one view.

**Usable**: geometrically visible and photographically readable.

**Effective resolution**: the detail an image really resolves at the object, measured. _Avoid_: nominal resolution, pixel size of a resampled delivery.

**Physical, semantic, functional**: the three layers of road space: surfaces; what they are for; directed movement per mode.

**Lane identity**: a persistent id of a physical lane. _Avoid_: lane index (local order in one piece).

**Proposal, transaction, ledger**: a change written as one configuration; its application to a temporary copy with checks and an outcome; the append-only record of all of them with their inverses.

**Freeze**: a manifest of hashes over inputs, code and outputs, made before a reference is read.

**Held-out**: a reference no decision has seen. Once its scores inform a change it is development data.

**Fixed universe**: a set of scored cases that does not depend on the candidate.

**Control**: the same run without the thing under test; also a case that must fail.

**Generator, store, converter, verifier**: what a tool is: it makes geometry or relations from decided inputs; it holds mapped ones; it changes encoding; it reports.

**Probe**: one command that shows a tool works on this machine.

**Gap**: what existing tools were shown not to do, written down before new code.

**Lesson**: something that would have changed what an agent did.
