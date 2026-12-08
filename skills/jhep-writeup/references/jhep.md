# JHEP authoring and preflight

Use the [JHEP author instructions](https://jhep.sissa.it/jhep/help/helpLoader.jsp?pgType=author) for current submission rules and the [LaTeX manual](https://jhep.sissa.it/jhep/help/JHEP/TeXclass/DOCS/JHEP-author-manual.pdf) for supported macros.

## Write and review

- Use `\documentclass[11pt,a4paper]{article}` and `\usepackage{jheppub}`. Keep the journal's typography, margins, and citation style. Use author-confirmed title, authors, affiliations, email addresses, abstract and keywords. Avoid equations or citations in the title and abstract.
- State the notation and domain before making a claim. Cite figures, tables, and numbered equations in the text; put supporting derivations in titled appendices. Use only author-confirmed references, with one work per bibliography item. Do not guess bibliographic metadata or look it up without a request.

## Final review

- Fit the abstract on the first page. Use the journal's keyword list: one keyword for experimental papers, two to four for theoretical or phenomenological papers.
- If the front matter exceeds two pages, put the full author list at the end. Contact the editorial office if the full list must appear on the first page.
- Resolve the applicable data and code availability statement and any other submission metadata with the authors before archiving.

## Paper inputs

Put [jheppub.sty](https://jhep.sissa.it/jhep/help/JHEP/TeXclass/DOCS/jheppub.sty) beside `main.tex` and list it in `sources`; do the same for [JHEP.bst](https://jhep.sissa.it/jhep/help/JHEP/TeXclass/DOCS/JHEP.bst) if used. Use unchanged files from [SISSA’s LaTeX kit](https://jhep.sissa.it/jhep/help/JHEP_TeXclass.jsp). For review, `--fetch-styles` checks pinned hashes and installs missing listed styles without replacing files or editing `author-review.json`.

List any `.gls` files used by the manuscript. To use a supplied `main.bbl`, list it as an input; preflight uses it without rerunning BibTeX.

A request to fix a named missing style authorizes that download unless network access was declined. If unclear, ask once. This does not authorize other downloads, literature lookup, or submission.

## `author-review.json`

| Field | Contract |
| --- | --- |
| `sources` | Unique compilation inputs relative to the paper directory. Include `main.tex` at the root and the paper-local styles you use. Start each path component with an ASCII letter or digit; the rest may also contain periods, underscores, and hyphens. |
| `open_items` | Array of specific gaps for the authors to resolve, such as missing evidence, author details, citations, figures, or disclosures. A review build permits open items; an archive requires an empty list. |
| `arxiv_id` | Author-provided bare arXiv identifier, modern or legacy, optionally with a version. Preflight checks the form, not whether the record exists. Use `null` for a review draft before it exists. |
| `matches_arxiv` | Author attestation that the current draft matches the identified arXiv preprint. |
| `authors_approved` | Author attestation that coauthors approved the content and confirmed the front matter, citations, and required submission metadata. |
| `approved_source_sha256` | Author-recorded `source_sha256` from the approved review build. Leave `null` until the authors approve its PDF and source set. |
| `ai_disclosure` | Author-confirmed `methods`, `acknowledgments`, or `not-used`. If AI was used, the location names where the authors described actual use in the manuscript. |

The digest binds the archive’s paths and bytes, including any generated `main.bbl`. A mismatch blocks archiving; rebuild and get fresh author approval. Preflight does not compare sources with arXiv or check that a rebuilt PDF is identical.

## Run locally

Use Python 3.10+, [Tectonic](https://tectonic-typesetting.github.io/book/latest/installation/) on `PATH`, and a fresh output directory with an existing parent. From the skill directory, run with a prepared local bundle for offline TeX:

```bash
python3 scripts/preflight.py "$PAPER" --out "$REVIEW_BUILD" --bundle "$TEX_BUNDLE"
```

Replace `--bundle PATH` with `--fetch-tex` only with permission for TeX network access. A warm cache isn't an offline guarantee. Use `--fetch-styles` only with separate style-download permission. Compile only trusted sources; disabling shell escape is not a sandbox.

Preflight writes the PDF and logs and checks compiler errors, unresolved citations and labels, and BibTeX output. Check `build.log` for absolute input warnings; put shared manuscript files in the paper directory and list them.

After approval, add `--archive` without `--fetch-styles`. `jhep-source.zip` contains only the listed sources and any generated `main.bbl`, not the PDF, logs, or approval record. Local success does not certify a server build.

## Check the skill

Run `python3 tests/test_preflight.py --styles DIR --bundle PATH` offline, or `python3 tests/test_preflight.py --fetch` with permission to download styles and TeX resources.
