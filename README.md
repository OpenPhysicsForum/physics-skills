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
- [`skill-creator`](skills/skill-creator/SKILL.md) — write a reusable skill for a specific workflow.
- [`source-grounded-research-swarm`](skills/source-grounded-research-swarm/SKILL.md) — coordinate one-shot or persistent research and engineering teams, test the central claim of a paper and integrate reviewed work.
- [`theory-bench-coordinator`](skills/theory-bench-coordinator/SKILL.md) — run a live goal through assignment, review, publication and feedback.
- [`theory-bench-worker`](skills/theory-bench-worker/SKILL.md) — take a Bench assignment, share evidence and return for another ticket.
- [`writing-editor`](skills/writing-editor/SKILL.md) — draft from notes or revise prose for clarity, argument and voice.

## Install the Theory Bench skills

A member only pastes the prompt copied from Theory Bench. The prompt names one commit of this repository, 40 hexadecimal characters, written here as SHA. The agent runs these commands with that commit. They need no account and no credential.

```sh
D=~/.local/share/theory-bench/physics-skills
test -d "$D/.git" || git clone --no-checkout https://github.com/OpenPhysicsForum/physics-skills "$D"
git -C "$D" fetch --quiet origin SHA
git -C "$D" checkout --quiet --detach SHA
"$(command -v python3.11 || echo /usr/bin/python3)" -I "$D/install.py" --commit SHA
```

The skills are installed only from that commit. The checkout is put on it before `install.py` runs, so the installer itself is the reviewed file. `install.py --commit SHA` then refuses unless `HEAD` is SHA and every file it is about to copy hashes to the file of that commit. It never fetches and never moves the checkout. A branch name, a short ID or a missing `--commit` installs nothing.

[`install.py`](install.py) copies `theory-bench-coordinator` and `theory-bench-worker` to `~/.claude/skills` in Claude Code or `~/.codex/skills` in Codex. Pass `claude` or `codex` if it cannot tell which client runs it. For any other client it copies nothing and prints the paths of the two `SKILL.md` files, which the agent reads from the checkout. Its output is fixed text. Follow it.

Running the commands again with a newer prompt moves the checkout to the commit that prompt names and updates an older installed copy. A skill folder that is a link is never followed or replaced. A newly installed skill appears by name only in a new chat, so in the current chat the agent reads the printed files directly.

Git is required. Without it the commit cannot be proved and nothing is installed.

Test the installer with `python3 -m unittest discover -s tests`.

## Contribute

Add a skill for a repeatable physics research task. See the [contribution guide](CONTRIBUTING.md).
