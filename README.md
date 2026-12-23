# Physics Research Skills

A shared collection built on the [Agent Skills standard](https://agentskills.io/home).

## Skill structure

Put each new skill in `skills/<name>/`. The required `SKILL.md` starts with YAML frontmatter: `name` matches the folder, and `description` says what the skill does and when to use it. Follow it with a short workflow that links to optional files only when needed.

```text
skills/<name>/
├── SKILL.md      # required: metadata and instructions
├── scripts/      # optional: runnable code
├── references/   # optional: notes and source material
└── assets/       # optional: templates, data, or media
```

## Skill catalog

- [`openphysics-commit`](skills/openphysics-commit/SKILL.md) — preview staged research, choose a contribution and review chips before committing.
- [`openphysics-research-log`](skills/openphysics-research-log/SKILL.md) — trace claims and credit, preview a research log diff and apply approved local changes through MCP.

- [`scientific-work-explainer`](skills/scientific-work-explainer/SKILL.md) — turn a scientific paper into a layered explanation and an expandable HTML reader.

- [`find-a-counterexample`](skills/find-a-counterexample/SKILL.md) — look for cases that violate a claim.
- [`jhep-writeup`](skills/jhep-writeup/SKILL.md) — draft a JHEP paper from your notes.
- [`separate-raw-observables`](skills/separate-raw-observables/SKILL.md) — audit a measurement, tension, or exclusion by separating raw observables from calibration and model-interpreted quantities.
- [`skill-creator`](skills/skill-creator/SKILL.md) — write a reusable skill for a specific workflow.
- [`source-grounded-research-swarm`](skills/source-grounded-research-swarm/SKILL.md) — coordinate one-shot or persistent research and engineering teams, test the central claim of a paper and integrate reviewed work.
- [`theory-bench-coordinator`](skills/theory-bench-coordinator/SKILL.md) — run a live goal through assignment, review, publication and feedback.
- [`theory-bench-worker`](skills/theory-bench-worker/SKILL.md) — take a Bench assignment, share evidence and return for another ticket.
- [`writing-editor`](skills/writing-editor/SKILL.md) — draft from notes or revise prose for clarity, argument and voice.

## Contribute

Add a skill for a repeatable physics research task. See the [contribution guide](CONTRIBUTING.md).
