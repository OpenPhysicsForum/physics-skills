---
name: skill-creator
description: Create or revise a reusable Agent Skill. Use when asked to turn a proven workflow, reference, script, or set of agent instructions into a portable SKILL.md package. Scope the task with multiple-choice questions, then build and verify the smallest useful skill. Do not activate merely to perform the task the skill would teach.
metadata:
  version: "1.0.0"
  category: skill-authoring
---

# Skill Creator

Turn a real workflow or authoritative source into one portable skill. Follow the [Agent Skills specification](https://agentskills.io/specification).

## 1. Scope with multiple choice before writing

- Read the supplied workflow, source, or skill and carry forward settled choices. Scope the task and non-goals before inputs, outputs, and limits.
- Ask **2–4 multiple-choice questions per round**, including follow-ups. Start with two; add more only for real decisions. With a fixed scope, offer concrete success and near-miss inputs with expected outcomes, not a redesign.
- Start with `SKILL.md` alone. Explain what each optional resource solves. Count independent additions as one multi-select (including none); present competing solutions as alternatives. Recommend the smallest useful set.
- Then ask a **separate single-choice question**: “Which topic, if any, should we scope further?” Offer specific topics, **None — draft with these choices**, and **Pause — do not draft**. Follow up only on the chosen topic. Use choices for clarifications after drafting too.
- Use a host choice UI or labeled choices in chat. Never preselect drafting. If the UI can auto-submit, default the topic chooser to **Pause**; use chat if that default can't be enforced. Draft only with explicit consent and no unresolved blockers. Pause, cancellation, or silence is not consent.

## 2. Build the smallest useful package

Follow the [authoring guide](references/authoring-guide.md). Link only agreed resources where needed; skip a separate design document by default. Drafting does not grant permissions, enable integrations, or publish anything.

## 3. Validate and hand off

Use the [format and behavior checks](references/authoring-guide.md#verify-behavior-not-just-formatting). Add tests or evals only when in scope. Hand off the `SKILL.md` path, trigger, first prompt to try, and what was verified or still needs a real client.
