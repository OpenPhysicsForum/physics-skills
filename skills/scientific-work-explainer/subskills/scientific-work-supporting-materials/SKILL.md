---
name: scientific-work-supporting-materials
description: Find and verify online talks, code, data, and other materials directly tied to one scientific work, then add a separate Supporting Materials section to its scientific-work-explainer reader. Use when creating a reader or enriching an existing one, rather than conducting a broad literature review.
---

# Find materials that help explain this work

This is a subskill of [scientific-work-explainer](../../SKILL.md). Help a reader find useful explanations and artifacts for the **specific work being explained**: an author's seminar, an official implementation, the underlying data, a supplement, or a closely focused walkthrough. For a private draft use supplied resources only unless a search is explicitly authorized. Keep unpublished details out of queries and handoffs. For a public work, search beyond the links already in the paper. Present verified results in **Supporting Materials**, a separate section below **Source References**. Keep background literature in Source References.

## Fix the work's identity

Reuse the parent task's title, authors, DOI/arXiv identifier or repository path, edition/date, existing links, and explanation outline. Inspect the paper's availability statements, footnotes, supplementary links, and relevant source/project pages first. Keep useful existing materials; discovering them again does not make them new results. If only an existing reader is supplied, recover its source identity before searching.

Match the work, not just its topic or an author's name. Track preprint and published titles when they differ, and keep the reader's chosen edition fixed. If no edition has been selected, record the source used for discovery as provisional rather than claiming it is the reader's edition. A later talk or code release may be useful, but should not silently change the result being explained.

## Search online and verify the connection

Use only public identifiers or explicitly authorized terms. Skip external lookup if none are available. With search available and in scope, start with the public title or identifier, then combine distinctive title phrases and author names with terms such as `talk`, `seminar`, `video`, `slides`, `code`, `GitHub`, `data`, or `supplement`. Follow author/lab pages, conference or institutional seminar archives, publisher/repository landing pages, and author-linked artifact repositories. Search the resource types relevant to this work; a theorem paper need not have a dataset. Stop after these plausible routes stop yielding distinct useful material, rather than filling a link quota.

Open candidate pages and inspect their title, authors/speaker, abstract or description, citation, README, and links as applicable. A search snippet, same-topic keyword, or familiar author name alone is insufficient. Establish the connection through a citation/identifier, an author or project page linking the artifact to this paper, or a matching speaker and description explicitly about the work. A broader talk qualifies only when a specific portion discusses this work; identify that portion when verifiable.

For each retained item, establish:

- **What it is and why it helps:** talk, slides, code, data, supplement, formal proof, focused explanation, or correction; name the result, figure, method, or proof part it illuminates.
- **Who supplied it:** author/project material or an independent explanation/implementation. Describe an item as official only when its provenance supports that claim. A third-party reimplementation can be useful, but is not the authors' code.
- **Which version it concerns:** note a different edition, changed assumptions, or partial coverage when material. Prefer a release/commit or dataset DOI when the paper identifies one; otherwise label the version unverified instead of claiming exact reproducibility.
- **What is accessible:** link directly to the resource or a durable landing page. Note a login requirement, unavailable recording, or an inaccessible artifact when verified. An accessible official page may establish that a recording exists without allowing its contents to be assessed; say so. Never infer content, runtime, timestamps, or results from an uninspected video or repository.

Deduplicate mirrors and repeated links. Retain complementary resources rather than several copies of the same recording. Verify relevant URLs without claiming that checking a landing page tests its code, data, or scientific claims. Do not substitute a same-topic resource for an unavailable exact match. If an erratum or revised artifact affects the explanation, flag it for the parent's source-fidelity review before changing scientific claims.

## Curate a separate Supporting Materials section

Keep these roles distinct:

| Role | Placement |
| --- | --- |
| Paper and precise theorem/equation/page citations supporting the explanation | Source References |
| Literature that supplies background or a prerequisite | Source References, identified as background |
| Talks, code, data, supplements, and explanations specifically about this work | Supporting Materials |

A useful topical lecture remains background unless its connection to this particular work is established. Independent explanations belong in Supporting Materials only when they explicitly address this work, and must be labeled independent. A supplementary artifact cited as evidence may also need a precise scientific citation in Source References; avoid duplicating its promotional description there.

Use a descriptive linked title followed by one or two short sentences stating the creator, resource type, usefulness, and any material edition/access limitation. Add a verified timestamp or section locator when it saves the reader time. Do not add speculative endorsements or a general related-reading list.

Read the parent's [reader contract](../../references/reader-contract.md) when writing JSON/HTML. The bundled reader stores resources in `sources` with `category: "supporting"`, a linked `label`, and a plain-text `description`, but renders them as a **separate sibling section**, not inside Source References. Scientific citations use `primary` (or the legacy default) and prerequisites use `background`. Retain the scientific citations for every node: supporting links are not a substitute for evidence.

Put the work-wide collection on the root node, with only especially relevant items repeated on the node they help explain. Preserve existing source locators and stable node IDs. Omit the Supporting Materials section when there are no verified items; tell the user what was searched and any access limitation rather than asserting that no materials exist. An existing project renderer may use a different schema, but must preserve this visible separation and editable content.

## Record and check

Keep a compact search record with the authoring files: date, work/edition, queries and routes checked, accepted URLs and evidence of their connection, and significant exclusions or access failures. Distinguish resources already linked in the paper from newly found ones. This record supports later refreshes; it is not a page of failed searches for readers. Use the current search date and never imply continuous monitoring.

Check the rendered root collection and a relevant detailed node, descriptive links, category separation, descriptions, and small-screen readability. Recheck scientific fidelity and affected reader-review packets only if the additions change the explanation's claims; adding a verified resource link alone does not require a new proof review.

Link to external materials by default. Copying figures, transcripts, code, or data into the site is a separate content decision governed by the parent's [license and reuse check](../../references/license-and-reuse.md); a resource link is not permission to reproduce it. Keep that check and the [footer confirmation workflow](../../references/site-footer.md) as the final website steps. Preserve approval for an unchanged footer.

For a seminar, reuse this verified collection and link to useful materials from the accompanying reader or a separate resources section outside the slides. Keep the requested slide count and the seminar's essential scientific citations intact.
