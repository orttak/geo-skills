# AGENTS.md: <project>

<Purpose, in two lines.>

- Before computing with coordinates or spatial files, call the Skill tool with "crs-and-heights".
- City models (CityGML, CityJSON): "city-models". Road space and networks: "road-space". Photographs as evidence: "aerial-street-imagery".
- Before correcting an OSM road extract, call the Skill tool with "osm-road-audit".
- After changing a model, call the Skill tool with "city-model-validation" and report its findings as they are.
- When sources disagree, or evidence is about to change a model: "data-source-priority".
- Before writing a converter, parser or geometry routine, show that no existing tool does it: tool table of "city-models" or "road-space". Before scoring a network against a reference: "road-space".
- Standards outrank schemas, schemas outrank tool behaviour, tool behaviour outranks project findings.
- Read-only: <raw data folders, frozen result folders>. Gate command: <one command>.
- Terms: `GLOSSARY.md`. Decisions: `docs/adr/`. Current state: `docs/HANDOFF.md`.
