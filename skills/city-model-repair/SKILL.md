---
name: city-model-repair
description: Repair a validated finding in a 3D city model on a working copy, one targeted change at a time. Use when a validator finding must be fixed, a shell is open, a polygon is non-planar or degenerate, or an opening lost its hole. Adds no architectural elements.
---

A **repair** changes geometry to remove one named finding and nothing else. A quiet validator never justifies changing real geometry: the measure of a repair is what it left untouched.

1. **Start from a finding.** Call the Skill tool with "city-model-validation" if you hold no finding with code, object id, validator and version, and a baseline on the source.
2. **Look the procedure up.** Read the repair guide of the defect in the [City Model Quality Atlas](https://github.com/orttak/City-Model-Quality-Atlas), `guides/<id>.json` (how to get a copy and resolve a code: `ATLAS.md` of "city-model-validation"). If a point of its `do_not_auto_repair_when` applies or cannot be ruled out, do not repair unattended: ask for the data named in `evidence_needed`. Then read [PROCEDURES.md](PROCEDURES.md) and, where the modelling application keeps a repair catalogue, that catalogue: procedure, status, preconditions, expected changes, failed approaches. A finding with no procedure gets no invented repair: record it as not attempted, with its evidence.
3. **Work on a copy.** The source file is read-only; record its hash. Write a **snapshot** of the working copy before the repair.
4. **Apply the smallest procedure for that finding, alone.** One finding class per run. Prefer a procedure that moves no corner (split in place, insert a corner on an edge) over one that moves corners. Run it through the application that owns the model.
5. **Measure after.** Read the written file back and compare with the snapshot:
   - protected source surfaces (official roofs first) are identical per polygon, in 3D;
   - identity holds: no source surface removed or retyped, nothing new except what the procedure names;
   - every window and door still sits in a hole of the same wall;
   - extent, polygon count, ids and surface types changed only as the procedure names;
   - no validator reports more than before, in any class;
   - the source hash is unchanged.
6. **Decide by the measurement.** Any violation: restore the snapshot exactly and record the attempt as rejected, with the numbers. A pass: keep the result as a **draft**.
7. **Record.** Finding, procedure, tool and version, counts before and after per validator, the geometry difference, the outcome. A draft becomes accepted when a person accepts it; one success does not make a procedure verified.

Done when every finding in scope is repaired and measured, restored and recorded as rejected, or recorded as not attempted, and the report lists all three groups.

A finding that can only be removed by changing a protected surface ends as **blocked**, with the surface and the reason. Blocked is a documented limit, not a failure of the run.

Each changed polygon is one of: unchanged, justified repair (same outline, same plane within tolerance, no new architecture), unsupported architectural change, unexpected change. Only the first two pass.

To add windows, doors or balconies, call the Skill tool with "building-lod3-facades". If `LOCAL.md` exists here, read it for local tools.
