---
name: city-model-validation
description: Validate a 3D city model or road network and explain validator findings. Read-only. Use after any change to a CityGML or CityJSON file, when asked whether a model is valid, for error codes such as val3dity 302, GE_*, SE_* and CGML_*, for test models that show a defect, when a check or an error list for city models is written, or when two validators or two validator versions disagree.
---

A **finding** is one validator's claim about a model. It becomes evidence once it carries the validator's name and version. No single validator sees everything; each has blind spots, and each can be wrong. Validity comes from validators run on the file: a language model's reading of the file, yours included, is not a finding.

For the meaning of a code, a test model, or an error list of your own, read [ATLAS.md](ATLAS.md): it leads to a catalogue of defects that you look up instead of answering from memory. For a download or a validation plan, use [TOOLS.md](TOOLS.md). State which version the explanation covers. A verdict on a file needs the checks below.

1. **Frame first.** Call the Skill tool with "crs-and-heights" for the file under test if it has no frame card.
2. **Pick the validators from the format and from their limits.** Read [TOOLS.md](TOOLS.md). Cover schema, geometry, semantics and openings; where no tool here covers a part, name it as unchecked.
3. **Validate the written file.** Read the exported file back from disk and run the validators on it, never on the in-memory scene. Keep each raw report beside the model with tool name and version.
4. **Take the baseline.** Run the same validators, same versions, on the unchanged source. Split every finding into **inherited** (in the source) and **introduced** (new).
5. **Classify each finding.** Resolve its code to a **defect** with tool, version and code ([ATLAS.md](ATLAS.md)), look for causes seen before in [FINDINGS.md](FINDINGS.md), and give it one class: `source` (in the raw data), `import-export` (appears only after a round trip), `reconstruction` (made by this work), `representation` (a limit of the validator, listed apart).
6. **Give one of three verdicts per check:** pass, fail, or not checked. A missing tool, a skipped object, a crash or an interrupted run is "not checked", and a gate with a check that did not run has failed.
7. **Report:** code with its defect, count, object ids, validator and version, inherited or introduced, class, parts left unchecked.

Done when every finding has all seven fields and every part of the model carries one of the three verdicts.

## When validators disagree

Resolve both codes to a defect first. Validators agree more often on "invalid" than on the code: on 129 small test files two of them gave the same verdict for 121 and the same set of defects for 74. Two names for one place are one defect.

What remains is a **differential** bug hunt. Take control files from the Atlas, or build one small enough to reason about by hand: one case that must fail and one that must pass. Make control geometry planar, because some validators skip a non-planar polygon and report nothing. Run every validator and version on the controls and on the disputed file. A finding that one version reports and the next drops, while the control still fails in both, is a validator defect: record it as a limit in TOOLS.md with both versions. Until the control exists, the finding is reported as unproven, in those words.

## Reading counts

- Counts can rise after a correct repair: a shell that was open is tested for self-intersection only once it closes.
- A count equal to the number of windows and doors is usually the validator not reading that class.
- Zero findings from a validator that cannot read the class it was asked about is "not checked".
- A check built from the rules that made the model passes by construction. Look at a random sample of accepted items, and confirm that each check a report names exists in the code.
- Passing every validator is internal consistency. It says nothing about whether the model matches the world.
- A healed file that passes can be another building: a cube with a gap of 1 cm came back with 2.57 times its volume, valid in two validators. Compare extent, volume, polygon count, ids and surface types with the input before the verdict.

A code that neither the Atlas nor FINDINGS.md knows is reported with its raw text. To change geometry, call the Skill tool with "city-model-repair". If `LOCAL.md` exists here, read it for local tools.
