---
name: blender-citygml
description: Handle georeferenced city models inside Blender without losing position, identity or the add-on's environment. Use when importing, editing, validating or exporting CityGML, CityJSON or OpenDRIVE through a Blender add-on, running Blender headless or through MCP on such data, or when objects appear shifted, faces look flipped, or an export does not show the edit.
---

Blender is a single-precision modelling tool holding a double-precision, semantic dataset. The add-on that imports the model owns the mapping between the two: its **origin**, its ids, its export. Work through it.

## Reach the add-on

For installation and format support, start with [City Modeler, Installation and File formats](https://github.com/digitalcityscience/City-Modeler). Match the checkout to the installed extension. For sample files and offline schemas check `LOCAL.md` if present. A documentation lookup needs no Blender session.

[City Modeler](https://github.com/digitalcityscience/City-Modeler) is the add-on these rules were learned on. Its agent interface is `shared/agent_api.py`; every command returns a result with `ok`, `error_code` and `message`. Read `AGENTS.md` in its repository before the first call: it is the single source for commands, repair policy and error reporting. With another add-on, find its scripted interface first and apply the rules below.

Choose the route by what the session offers:

- **Blender MCP tools are present**: call the agent interface inside the running Blender through them.
- **No MCP tools**: start Blender in the background with a script that calls the same interface.

Done when one read-only call through the chosen route has returned a result.

## Position

- World coordinates never enter a single-precision type. Subtract the scene origin in double precision first, then build vectors. A vector built from projected coordinates and then shifted moved objects by up to 0.25 m.
- Read the scene **origin** from where the importer stores it (scene or world properties, a collection property). The envelope corner of the file is a different point: on one building they were 54 m apart.
- Reference rasters go into the same scene at the importer's origin, so comparison happens in one coordinate system.
- Orientation, planarity and area tests run on local coordinates.
- Text formats written with few significant digits round large coordinates by metres. Check the exporter's precision.

## Identity and state

- Start each job from the model file through the importer. A saved .blend drifts from the file it came from.
- Geometry of the city model changes only through the add-on's own operations: one geometry engine. Scripts read, check and set attributes.
- After every export, read the written file back and judge that. After a cancelled or failed export the scene can hold a stale copy that later exports write: an edit visible in the viewport never reached the file.
- Face normals shown after import can differ from the ring orientation in the file. Take orientation from the add-on's inspection or from the written file before flipping anything.
- Importers issue new ids per run. Carry your own stable key for anything you need to match later.
- Export interchange meshes from a clean scene holding only the delivered objects: a working scene leaks its import materials and extra scenes into the export.

## Running Blender unattended

- Start a normal background session with the user's installed extensions. A factory-settings start, and any test that resets to factory settings, can remove the Python packages an extension bundles, for every Blender on the machine including the one a person has open.
- Give each unattended job its own profile (config, scripts, extensions and their package folder together) when jobs run in parallel or must not write into the user's journals. Never share a package folder with a fresh configuration.
- Stagger parallel starts.
- Tests never launch the real Blender: point the test configuration at a stand-in and assert it is one.
- Blender starts in seconds and the operations in milliseconds; a slow pipeline is usually re-parsing a large catalogue in every process.

## Through MCP

- An MCP connection is a way to call the add-on. It authorises nothing: production data keeps its rules.
- Long operations exceed the call time limit. Split import, change, validate and export into separate calls and read results from the scene.
- A guarded execution policy blocks imports of system modules; reach the add-on through an operator it exposes for agents.
- Look after each meaningful change. Two servers attached to one Blender must not both change the scene.

To validate what was written, call the Skill tool with "city-model-validation". For modelling, materials, baking and export presets, use the `blender-*` skills. If `LOCAL.md` exists here, read it for the local add-on, environment variables and runner.
