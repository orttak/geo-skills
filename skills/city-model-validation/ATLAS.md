# City Model Quality Atlas

[orttak/City-Model-Quality-Atlas](https://github.com/orttak/City-Model-Quality-Atlas) is one catalogue of what can be wrong in a CityGML or CityJSON building model. It says which **defect** a tool's code stands for, how to tell it from similar ones, which test model shows it, and what is known about its repair. The Atlas decides what a code means; [FINDINGS.md](FINDINGS.md) adds only what was seen on real data.

Last verified: 2026-12-29, commit `0684822`.

## Get it

1. `LOCAL.md` names a copy: use it.
2. No copy: propose to the person to clone it into a tools folder outside the project (about 11 MB, lookup needs only Python):
   `git clone --depth 1 https://github.com/orttak/City-Model-Quality-Atlas`
3. Until there is one, read single files over HTTPS under `https://raw.githubusercontent.com/orttak/City-Model-Quality-Atlas/main/`.

Read its `AGENTS.md` before the first answer: it holds the rules for versions, relations and evidence. Name the Atlas commit in the report.

## Find the answer

| Question | Read |
|---|---|
| What does this code mean? | `python <atlas>/tools/atlas.py resolve <source> <code>`, for example `resolve val3dity 302` or `resolve citydoctor GE_S_NOT_CLOSED`. Over HTTPS: `resolve/index.json`, a large file: take `sources[<source>][<code>]` with a JSON tool |
| Is it this defect or a similar one? | `defects/<id>.json`: `definition`, `variants`, `distinguish_from`. A `:` in the id is `_` in the file name |
| Does it exist in this format, and under which class name? | the same record, `formats` |
| What may be repaired, and when not? | `guides/<id>.json` |
| Which file must fail? | `fixtures` in the defect record, those with `link` `label` |
| Which file must pass? | `fixtures/citydoctor/SimpleSolid_SrefBS/`, the sound gabled house from which the `SimpleSolid` defect files were made. More: `role` `control` in `index.json`. A file made for another defect is no control |
| Which rule of CityGML does it break? | `requirements/`; for what changed from 2.0 to 3.0, `VERSIONS.md` |
| The Atlas does not know the code | `CONTRIBUTING.md`. Offer the person to add it; send nothing without their yes |

## Three things that go wrong without it

- **A number without its version.** val3dity 401 was "shells share a face" in 1.0 and is "shells intersect" in 2.7.0. Take the entry whose `versions` covers the tool that wrote the report.
- **One code, several defects.** CityDoctor `GE_R_SELF_INTERSECTION` covers a repeated point, a point on an edge, crossing edges and a collapsed ring; val3dity 303 covers a non-manifold vertex and edge. A `broader` relation names candidates. Look at the coordinates to say which one it is, or report the candidates.
- **A tool's rule taken for the standard's.** "Building without a roof surface" breaks a rule of a tool or a delivery profile, not of CityGML 2.0. Say whose rule was broken.

## Your own check or error list

- Name each error by its Atlas id. Ids that begin with `ucd:` are proposals and may change: mark them as such. A new name is needed only when no defect fits.
- Test each check on the files that carry the defect with `link` `label`, and on controls. A control is free of the defect under test and can still show another one: read its record.
- `reference_only` files are fetched from their `source.url`. `scene.json` is for display and is never validated.
- The files keep their licence (GPL or LGPL, `licence.spdx`). Read them from the clone; copying them into a project carries that licence along.
