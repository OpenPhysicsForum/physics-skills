# Add or update a skill

Start with [skill-creator](skills/skill-creator/SKILL.md). Follow the [Agent Skills specification](https://agentskills.io/specification) and add one entry to the [catalog](README.md#skill-catalog).

## Keep each skill self-contained

- Put a concise `SKILL.md` in `skills/<name>/` and match its frontmatter `name` to the folder. Link detail only from the step that needs it.
- Prefer one interface per workflow. Keep any scripts, dependencies, references, and assets with the skill.
- Put detailed rules in `references/`. Keep reusable templates and necessary test inputs; generate worked manuscripts, reports, and plots outside the checkout.
- Keep deterministic tests in that skill's `tests/`. Keep model task and routing evals in `evals/`; format validation does not test an agent's behavior.
