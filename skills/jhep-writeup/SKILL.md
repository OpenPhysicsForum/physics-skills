---
name: jhep-writeup
description: Turn verified high-energy physics notes into a draft for the Journal of High Energy Physics (JHEP). Use when asked for a JHEP manuscript, a jheppub LaTeX starter, or a local preflight build and submission source archive. Draft only from supplied evidence and author-confirmed references. Do not submit or post the paper.
compatibility: Preflight needs Python 3.10+ and Tectonic, plus a local TeX bundle or network permission. Drafting does not need a shell.
---

# JHEP writeup

1. **Ground the draft.** Identify the question, supported claims, conventions, derivations, and figure sources from the notes. Use author-confirmed metadata and references; don't guess or look up literature by default.
2. **Draft.** Use the [starter](assets/template/) for a new paper. Organize the question, setup, method, results, and limits. Record missing evidence, citations, metadata, and disclosures in `author-review.json` under `open_items`.
3. **Build for review.** List the [paper inputs](references/jhep.md#paper-inputs) and run [preflight](references/jhep.md#run-locally). Continue to the PDF when possible; otherwise name the missing input and its source.
4. **Archive after approval.** Follow the [final review](references/jhep.md#final-review). The authors must record their [attestations and approved source digest](references/jhep.md#author-reviewjson). If sources changed or approval is uncertain, rebuild and get fresh confirmation. Never fill in attestations yourself.

Hand off the draft, open items, and PDF or log. A local build verifies neither the science nor journal acceptance. Never upload, post, or submit.
