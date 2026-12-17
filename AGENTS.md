# Working in this repository

- Before creating or editing a skill, read `SCOPE.md`. If the `writing-for-agents` skill is installed, call the Skill tool with it.
- One skill per folder under `skills/`. `SKILL.md` holds the steps every branch needs; a sibling file holds what only some branches reach, behind a pointer that says when to read it.
- Model-invoked skills keep a description with their triggers. User-invoked skills set `disable-model-invocation: true` and, in `agents/openai.yaml`, `policy.allow_implicit_invocation: false`. Keep the two in step.
- One skill reaches another with "Call the Skill tool with "name"", one skill per call. A user-invoked skill is reached with "tell the user to run `/name`".
- Quote a frontmatter value that contains a colon followed by a space.
- Standards are pointed at with version, document number, link, when to look and where inside. `STANDARDS.md` and `TOOLS.md` open with a last-verified date and a review trigger.
- A tool row carries version, licence, limits observed, a probe and a status. "Observed" means run here.
- Local paths, addresses and credentials go into `LOCAL.md` only.
- No em-dashes in prose. State the target behaviour; a prohibition stays only where it is a hard guardrail.
- When a skill is added, renamed or removed, update `README.md`, `skills/geo-ask/SKILL.md` and `.claude-plugin/plugin.json` in the same change.
- `INVARIANTS.md` changes need the user's explicit approval.
