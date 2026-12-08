# Author an Agent Skill

See the official [quickstart](https://agentskills.io/skill-creation/quickstart) for a minimal example.

## Write the smallest useful workflow

1. Extract inputs, outputs, steps, non-obvious rules, and failure cases. Keep only what improves a real run. See [best practices](https://agentskills.io/skill-creation/best-practices).
2. In the YAML frontmatter, match `name` to the directory (up to 64 characters; lowercase letters, digits, and single hyphens between segments). Use `description` (1–1,024 characters) to say what the skill does, when to use it, and any important near-miss. See [optimizing descriptions](https://agentskills.io/skill-creation/optimizing-descriptions).
3. Follow [progressive disclosure](https://agentskills.io/specification#progressive-disclosure): put the core workflow and fallback in `SKILL.md`. Link a resource from the step that needs it, relative to the skill root.

## Add only the resources the task earns

| Need | Add |
| --- | --- |
| Detailed rules or edge cases that apply conditionally | Focused files in `references/`, linked from the branch that needs them. |
| Repeatable deterministic work | A tested `scripts/` command with `--help`, explicit inputs/outputs, and actionable errors. See [using scripts](https://agentskills.io/skill-creation/using-scripts). |
| Stable output shape or reusable media | Schemas, templates, or reusable diagrams in `assets/`. |
| Independent verification | A portable reviewer brief naming inputs, scope, return contract, and solo fallback. |
| Tool or workflow integration | Prefer an ordinary CLI command or an explicit check in the workflow. If a protocol adapter helps, make it opt-in. Experimental `allowed-tools` is not cross-client authorization. |

Keep generated outputs outside the skill package. If a test needs an input fixture, use the smallest input that exercises the behavior.

## Verify behavior, not just formatting

- Run `skills-ref validate <skill-directory>` and check relative links. If the validator is unavailable, say so and check the [frontmatter rules](https://agentskills.io/specification#frontmatter) manually.
- Exercise each promised execution branch, including a meaningful bad input or missing capability. If artifacts are generated, check one end-to-end example. Do not claim a hook, connector, or subagent is enabled because a config file exists.
- If eval files are in scope, use a few realistic prompts in `evals/evals.json` with observable criteria. Compare fresh sessions with and without the skill; keep activation near-misses separate. See [evaluating skill output quality](https://agentskills.io/skill-creation/evaluating-skills) and [trigger testing](https://agentskills.io/skill-creation/optimizing-descriptions#designing-trigger-eval-queries).
