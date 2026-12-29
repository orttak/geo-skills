# Scope

These skills are curated. A change is judged against the bar below, whatever its size.

## The bar

A line enters a skill only when all three hold:

1. **Evidenced.** It describes something that went wrong in a real session, or something read in a primary source or run on real data. "It would be better if" does not clear this.
2. **General.** It holds in another city and on another dataset. A city's data sources, a building id, a threshold tuned on one pilot stay in that project.
3. **Redistributable.** It is our own finding, or permissively licensed material with attribution in `SOURCES.md`. From copyleft, non-commercial or unlicensed sources only a pointer is taken.

A lesson that fails any of the three stays where it arose.

## What a skill is not for

- Standards text, schema copies, summaries of papers, curated lists: point at them.
- What a program can check: that becomes a check in the repository that owns the code. `INVARIANTS.md` names the check.
- What the model already does without being told: delete the line.
- One-command lookups the environment answers (`--help`, a config file).
- Local paths, addresses and credentials: `LOCAL.md`, outside version control.

## Changing a skill

- A skill's `description` decides when it loads. Changing it changes activation: run the cases in `evals/` before and after.
- A trigger the router cannot see does nothing: it must be in the description, and a precondition leads the description.
- Add a line where its neighbours are and delete what it makes redundant. A skill that only grows is sediment.
- New skills need a leading word people actually use in their requests, and a failure the existing skills did not prevent.

## Already decided

| Decided | Why |
|---|---|
| No embedded standards or PDFs | they grow without bound; the agent needs to know when and where to look |
| Error codes, defect definitions, test models and per-defect repair knowledge live in the City Model Quality Atlas | one place that is checked by a program; the skills say when to look and keep only what was seen on real data |
| No vector database, no knowledge CLI, no record schema | a few Markdown tables are searched with file search; build an index only after an agent fails twice to find an existing entry |
| Names use the words of the field, object first (`city-model-repair`, `road-space`) | a person must recognise the subject from the name |
| Experiment method and tool reuse are not skills of their own | each rule sits in the skill of the work where it was learned |
| Validation and repair are separate skills | with repair steps in view, validation is rushed |
| Critical invariants live in software | a skill helps; it does not make an agent reliable |
