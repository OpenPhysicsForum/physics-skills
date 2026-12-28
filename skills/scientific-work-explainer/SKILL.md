---
name: scientific-work-explainer
description: Build an interactive HTML reader that lets a researcher explore a paper, proof or derivation in increasing detail through an expandable logic diagram. Use the supporting-materials subskill for related resources and scientific-work-slides for HTML seminars.
---

# Explain a scientific work as a hierarchy

Build a wiki-like reader for one scientific work. Optimize for the reader's time to accurate understanding: its main result, the decisive ideas, why the argument works, and the details they choose to inspect. The primary deliverable is a working HTML reader plus its editable content. Start with the root box visible. Clicking a box displays its explanation and expands its immediate parts, with explicit arrows flowing horizontally from prerequisites on the left to later conclusions on the right. Group frames show which parts explain a parent; independent parts have no arrow between them. Separate controls collapse expanded parts.

For a seminar or slide presentation of the work, use the [scientific-work-slides subskill](subskills/scientific-work-slides/SKILL.md). It turns the existing structured explanation into an HTML deck at the user's requested slide count, with essential background, motivation, an early take-home message, and selective expansion of the argument. Its deck-specific review replaces the reader's per-node review for this derivative artifact; it does not require rebuilding an existing reader.

For a private draft, work from supplied materials and keep unpublished identifiers, equations and author details out of external searches. For a public work or a search within explicitly authorized terms, use the [scientific-work-supporting-materials subskill](subskills/scientific-work-supporting-materials/SKILL.md) to find and verify author talks, code, data, and other online resources directly tied to the work, including useful resources not linked in the paper. Place them in a separate **Supporting Materials** section below **Source References**; keep background literature among the scientific references. The subskill can also enrich an existing reader without rewriting its scientific explanation.

## The recursive explanation contract

Treat the work as something to refactor for comprehension. Preserve its meaning while choosing clearer module boundaries, interfaces, names, and order. A paper's section boundaries are evidence about its organization, not a required outline for the explanation.

**A reader must understand a node's result and the logic of its decomposition before opening any child.** Opening children supplies justification and detail; it must not be necessary to discover what the parent was claiming. A summary can take clearly stated child results as given without proving them there.

For the root and every internal node:

- State the result, the setting, and the assumptions needed to understand its scope. At the root, explain the scientific question and the theorem, derivation, or finding. At a child, briefly restore the local context so a direct link is understandable.
- Explain the strategy in a few connected paragraphs. Identify the obstacle and the idea that overcomes it. Use short equations when they clarify an implication; avoid calculations that obscure the strategy.
- Decompose the argument into coherent parts. For each child, explain what goes in, what comes out, and why it is useful here. Refer to each child with an informative link in the prose.
- Explain how the children's results combine to establish the current result. Make joint requirements, alternatives, and exhaustive case splits explicit. A list of topics or links is not this explanation.
- Record the prerequisite relations among direct children in the branch's `logic` field. Use an explicit empty list when the parts are parallel. A joint input names every required child together; never draw a sequence merely because children appear in a reading order.
- Spend most of the explanatory effort on unfamiliar or nonroutine ideas. Compress familiar steps while naming the method and its relevant conditions.

Use a few paragraphs as a starting point, not a quota. Add the scope or logical connection needed for a faithful summary; refactor a crowded node instead of shrinking its font or packing it with jargon.

**Maintain a boundary between adjacent levels.** At the root, normally use 3–5 short paragraphs, with a compact theorem statement if helpful. Describe each major part through its promised result, not the machinery inside its proof. If a symbol, operator, decomposition, coefficient, or technical construction is needed only to justify a child's promised output, introduce it in that child. Do not pull a child's detailed explanation upward merely because it is interesting or difficult. A parent can identify a breakthrough through the obstacle it resolves and the guarantee it gains, in language already meaningful at that level.

Before accepting a summary, try removing each newly introduced technical term or formula. If the strategy and scope remain clear without it, move it down a level. In a synthetic elementary example, the parent may need the fact that a real number's square is nonnegative; it usually does not need the sign cases proving that fact. Essential hypotheses of the current claim must remain visible. This distinction keeps mathematical scope precise without mixing the theorem's conditions with the internal proof machinery.

## Model the reader

Use the audience supplied by the user. Otherwise assume a researcher in the work's field who knows standard foundations but has not read this paper or learned its paper-specific terminology. Record the assumed background briefly in the reader. Ask about background only when different plausible audiences would materially change the explanation; proceed on source analysis while waiting.

At each level, distinguish knowledge the reader is expected to bring, concepts already introduced on the current path, and new concepts needing a local explanation. A direct link should include a short orientation and a route to any necessary prerequisites.

Prefer descriptive language to names invented by the paper. Introduce a paper-specific term only when it earns its keep: first explain the object or idea in familiar terms, then give the author's term as a searchable label. Do not use an undefined term in the sentence intended to motivate its own definition. Keep the original notation available where precision requires it.

Judge whether a step is routine relative to this audience. Distinguish an established method, a difficult adaptation, and a new contribution when the source supports the distinction. Length, technical difficulty, and novelty are different properties. If priority is unclear, describe the mechanism and label the attribution uncertainty rather than inventing a breakthrough claim.

## Read, reconstruct, and decompose

1. **Fix the source and scope.** Identify the work and edition. Prefer original LaTeX or author text when available; inspect PDF pages for equations and ambiguous extraction. Inventory the paper's figures and locate their original artwork or PDF pages. Retain any license notices and figure-specific credits for the final reuse check. Keep raw sources unchanged. For publicly identified material or an authorized search, use the [supporting-materials search](subskills/scientific-work-supporting-materials/SKILL.md) after identifying the source; reuse its verified resources during explanation and preserve its separate catalogue in the reader. Add background only when needed to understand the work. Keep different versions' statements and numbering separate. If online discovery is unavailable or the user excludes it, proceed with the supplied sources and report the limitation rather than claiming the search was completed.
2. **Recover the argument before choosing the tree.** Identify the main result, its assumptions and the obstacle that the key intermediate results overcome. If a literature search or reading note supplied a claim, reopen the passage in the edition being explained. Translate the notation at the point of use. Record any gap between the source and the conclusion.
3. **Choose meaningful modules.** Group steps by the result they establish, construction they complete, or scientific question they answer. Record which direct children actually supply inputs to which conclusions, including jointly required inputs. Parts with no such relation remain parallel. A shared lemma has one canonical home and links from each use. Allow uneven depth and unequal branch sizes; do not force a balanced tree or a fixed branching factor.
4. **Draft and recurse.** Write the root explanation under the recursive contract. Apply that same contract to each child that needs decomposition. Refine the parent when deeper reading changes an interface. Keep every level coherent after a split, merge, or rename.
5. **Write the leaves.** Stop when one coherent part can be explained directly and clearly in no more than roughly 3–5 ordinary typeset pages, including equations and figures. This is a maximum, not a target. Use less space when sufficient. If it exceeds five pages, or hides multiple conceptual turns, split at a meaningful boundary. Do not subdivide short, clear arguments merely to grow the tree.
6. **Run the blind reader-review loop.** After drafting the structured explanation, follow [references/blind-reader-review.md](references/blind-reader-review.md). Fresh readers must assess the root and every branch summary without the paper or the target's descendants. Revise the public explanation in response to their questions, with at most three assessment rounds including the first.
7. **Check fidelity and build the reader.** Separately check the explanation against the source, then use the HTML contract in [references/reader-contract.md](references/reader-contract.md) and inspect the rendered result. Preserve editable content, source references, and the compact review record.
8. **Check reuse and confirm the site footer.** Follow [references/license-and-reuse.md](references/license-and-reuse.md) for the final source/asset check and evidence-linked rights note, including its copyright-responsibility reminder when license information is missing. Then follow [references/site-footer.md](references/site-footer.md): prepare a visible bottom footer with the creator, verified generation model or explicit uncertainty, and rights information; build the ready preview before asking the user to confirm or edit its complete exact message. Keep approval privately outside the website bundle. A pending preview is allowed, but final website delivery/publication requires confirmation; preserve prior approval of unchanged wording.

Page length is an editorial estimate, not a browser viewport count or a fixed word conversion. Dense equations need more explanation than their word count suggests. If a leaf is near the limit, inspect its print view with ordinary body text and margins. Changing display settings does not make an overlong leaf acceptable.

## Preserve the scientific argument

Give every node precise source references, and place references next to delicate claims or derivation steps. Stable section, theorem, equation, and page locators are preferable to an undifferentiated paper link. Distinguish the source's claim, an explanatory reorganization, and any additional argument you supply.

For example, suppose a child establishes convergence to zero at each fixed positive mass and its parent claims the same limit as the mass also goes to zero. Show at the parent why the joint limit needs more justification. If a uniform error bound elsewhere in the paper supplies it, link that result as a second input and explain how the two are used together.

**Include the paper's original figures in the explanations that use them.** Give each in-scope figure a home at the level where its notation and purpose can be understood, next to the claim, construction, or numerical result it supports. Do not replace a source figure with an invented redraw or merely mention it without displaying it. Prefer the author's figure files; otherwise extract the complete figure from the PDF, preserving all panels, axes, legends, labels, and scales. Preserve the original figure number and source attribution, and provide the original caption or a link to it. Label an added explanatory caption as the reader's guide rather than the author's words. Explain what to notice and how the figure supports the argument, including any difference between a schematic and the precise theorem. Record any out-of-scope omission instead of silently dropping a figure. Use the figure markup and packaging instructions in the [reader contract](references/reader-contract.md).

Figure inclusion and attribution do not themselves establish redistribution rights. Preserve third-party notices and assess the included figures separately in the final [license and reuse check](references/license-and-reuse.md). If a rights restriction changes what can be delivered or shared, explain the affected figure and any source-link alternative; do not silently omit it or substitute a lookalike.

Keep hypotheses, quantifiers, parameter regimes, and qualifications attached to the claims that need them. Where relevant, preserve units, approximation orders, limit order, uniformity, common subsequences, and equality conditions. Never turn an asymptotic statement into an exact identity, an averaged estimate into a pointwise one, or an observation into a theorem. For empirical work, separate evidence, inference, and causal claims; mark where the conclusions remain conditional.

The reading tree represents explanation containment; group frames express this in the diagram. The separate `logic` relations describe prerequisite flow among the children of each parent. Draw arrows only for those explicitly authored relations. Several `from` inputs in one relation are jointly required, and the diagram must visibly say both or all are used. Sharing a construction, notation, source, or extraction does not by itself imply that one result proves another. Cross-links and the optional `dependencies` list provide navigation and never automatically create arrows. Explain at the application point why a reused result applies, including its instantiated assumptions. Background and analogies should not appear as if they establish a conclusion.

For a familiar calculation, name the operation and show the input-to-output transition. Expand the steps an intended reader would struggle to reconstruct. For a central innovation, explain why the obvious or previous route is insufficient and how this step changes the situation, when supported by the source. Keep routine details reachable when they matter to checking the argument.

An unresolved gap stays visible at the affected node and in ancestors whose conclusions depend on it. Organizing an argument is not itself verification of the argument. Do not silently repair the scientific claim during an exposition task.

## Review for understanding

Keep review within the authorized audience and tools. If confidential material cannot be passed to another reader, keep it local, record the missing independent review and report the draft as such. A self-check cannot replace independent review.

The [blind review procedure](references/blind-reader-review.md) is mandatory after the structured draft. Use at least two independent reader agents overall, with fresh, target-specific contexts; two reviewers per node are not required. They should act as general graduate students in the field, unfamiliar with the work, and ask genuine questions about claims, assumptions, child interfaces, and how the logic combines. Explicitly supplied prerequisites are allowed; the original paper and the target's descendants are not. This review profile tests accessibility without silently replacing an explicitly requested audience for the finished reader.

Answer by improving the visible explanation or its public prerequisite material. Private tutoring is not a revision. Reassess changed packets within the three-round cap, stopping early only when every current root/branch packet is satisfactory. Record unresolved questions, changed text not reassessed, or unavailable independent review honestly; none counts as a pass. The reference defines packet isolation, coverage, verdicts, and the compact record kept beside the editable content.

Blind comprehension review does not verify scientific truth. Separately check a difficult leaf, every major branch transition, and revisions against the source passages. Check reused results at their application points, source/link coverage, and the approximate leaf-length limit. Do not substitute an attractiveness score or a node count for comprehension.

See [references/editorial-examples.md](references/editorial-examples.md) for examples of informative summaries, valid black-box boundaries, and stopping decisions.

## Deliver and maintain

Use the bundled builder for the default standalone reader:

```sh
python3 scripts/build_reader.py /path/to/work.json --output /path/to/index.html
```

Paths to bundled files are relative to this skill's directory. Read the reader contract for the exact JSON format and math-rendering options. Existing project tooling may be reused if it satisfies the same behavior and keeps its content editable.

Open the HTML and test the root, a branch, a leaf, a child link, a shared-result link, collapse/reopen, a direct node URL, browser Back/Forward, and a narrow viewport. Start with the root collapsed, then verify that clicking each branch reveals its immediate children in a nested group and preserves previously expanded groups. Confirm explicit prerequisite arrows and joint-input labels remain clear without overlaps, parallel siblings have no arrow between them, and selection stays synchronized with prose links. Direct links reveal ancestors. Selecting a box must keep the diagram visible; use an explicit read control to move to the explanation. Check that the built HTML contains a visible root before scripting starts. Confirm equations render and content fits. Check the static bottom footer and its rights link before and after navigation, including without JavaScript; use the [footer confirmation workflow](references/site-footer.md) before finalizing. Deliver the HTML with any referenced local source files, together with the editable content. Building a local reader does not require publishing it; host it only when requested.

On revision, update the affected node, its parent summaries, relevant cross-links, and source locators together. Verify that every included figure loads, its small labels remain legible, its aspect ratio is preserved, and the full original remains reachable. Preserve stable node IDs when the concept is unchanged. Keep the single-work focus and the reader's chosen background rather than accumulating a broad research wiki.
