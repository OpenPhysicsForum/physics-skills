# Scientific Work Explainer

Turn one scientific paper into a hierarchical explanation with an interactive HTML logic diagram. Readers start with the main result, then expand the arguments they want to understand in detail. The workflow includes independent reader review, source checks, supporting materials, and an editable attribution and rights notice.

## Use with an agent

Keep this folder intact and load [SKILL.md](SKILL.md) in an agent that supports local skills. The agent needs access to the paper, file tools, and a browser for inspecting the result. Online resource discovery uses web search; blind reader review requires genuinely isolated reader contexts. The instructions explain how to report unavailable capabilities without claiming those checks passed.

Example requests:

```text
Use scientific-work-explainer to explain this paper for a graduate student in its field.

Use scientific-work-explainer on this paper and also make a 30-slide HTML seminar.

Use scientific-work-supporting-materials to find author talks, code, and data for this reader.
```

Included workflows:

- [Main explanation](SKILL.md): recursive summaries, explicit dependencies, source fidelity, and HTML navigation.
- [Seminar slides](subskills/scientific-work-slides/SKILL.md): an HTML talk at the requested slide count.
- [Supporting materials](subskills/scientific-work-supporting-materials/SKILL.md): verified resources directly related to the work, separate from scientific citations.

The `agents/` files provide optional agent-specific display metadata. The actual workflow is in the Markdown instructions. The scripts render authored content and prepare review packets; they do not read a paper or perform an independent scientific review by themselves.

## Build a reader

Run commands from this folder. Use the JSON format in the [reader contract](references/reader-contract.md):

```sh
python3 -B scripts/build_reader.py work.json --check
python3 -B scripts/build_reader.py work.json --output index.html
```

The builder uses Python's standard library. Mathematical TeX rendering additionally needs a local [KaTeX distribution](https://katex.org/docs/node.html), supplied explicitly:

```sh
python3 -B scripts/build_reader.py work.json --output index.html --katex-dir /path/to/katex/dist
```

KaTeX is not bundled or downloaded automatically. Preserve its license when packaging it with a generated reader. Referenced paper files, illustrations, and other source materials have their own rights and are not included in this skill.

For a synthetic example that needs no paper or math dependency:

```sh
python3 -B scripts/build_reader.py scripts/fixtures/runtime-demo.json --output /tmp/scientific-work-reader-demo.html
```

The fixture demonstrates navigation and is not a review of scientific research. It is a development example, not a finalized website with a creator-approved footer.

## Run the checks

Python 3.12 and Node.js 24 have been tested. Put `node` on `PATH` to run the JavaScript checks as part of the Python suite; those integration checks are skipped when Node is unavailable. No extra Python or Node packages are needed for these tests.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s scripts -p 'test_*.py' -v
node scripts/test_horizontal_layout.cjs
```

These checks cover validation, escaping, review-packet isolation, embedded figures, source sections, footer handling, navigation, and diagram geometry. They do not establish the correctness of a paper or replace visual inspection in a browser.

## Publication license

This skill's instructions, scripts, templates, tests, and accompanying documentation are licensed under the [MIT License](LICENSE).

This license does not change the rights to source papers, figures, datasets, or separately supplied dependencies. Generated websites must retain applicable notices for any included copies of the skill's code or templates; their scientific prose and other source materials require their own license assessment. See [license-and-reuse.md](references/license-and-reuse.md).

## Contributions

External pull requests and code contributions are not accepted for the initial release. This contribution policy does not limit the permissions granted by the MIT license.

## Acknowledgments

The architecture borrows immutable sources, maintained explanations, and explicit conventions from the [LLM Wiki pattern](https://github.com/nashsu/llm_wiki). Recursive named claims and expandable subproofs are developed in [Lamport's structured-proof essay](https://lamport.org/pubs/proof.pdf). These are design influences; the skill runs from its local instructions and does not require these tools or services.
