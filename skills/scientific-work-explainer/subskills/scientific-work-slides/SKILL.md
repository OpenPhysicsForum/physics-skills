---
name: scientific-work-slides
description: Turn a scientific-work-explainer outline into an academic seminar at a requested slide count, delivered as HTML with scroll and flip modes. Use to present one paper or technical work with essential background, motivation, an early take-home message, and progressively deeper explanation.
---

# Present a scientific work as a seminar

This is a subskill of [scientific-work-explainer](../../SKILL.md). Reuse its structured explanation, source references, original figures, and explicit logical relations to build a talk. Optimize for what a listener can understand in sequence: the question, why it matters, what the work establishes, and how its decisive ideas fit together.

Read the parent skill for its scientific and explanatory standards. This subskill changes the output to slides, selects a depth that fits the requested length, and uses the deck review below instead of repeating the parent reader's full per-node review. The deliverable is a working, editable HTML deck with both continuous scrolling and one-slide-at-a-time presentation.

## Establish the inputs

- **Required:** the work or existing structured explanation, and the target number of slides. Treat “10 pages” as 10 slides in a slide-making request. Honor a count already supplied in the conversation. If none was supplied, ask for it; inspect the outline and sources while waiting. Do not silently substitute a default count or infer it from talk duration.
- **Audience:** use the user's choice; otherwise assume a graduate student or researcher in the corresponding field, familiar with its foundations but unfamiliar with this work. Record the assumed background in the plan.
- **Optional:** duration, emphasis, desired technical depth, and a visual template. Use duration to judge pacing as well as length; slide count alone does not determine speaking time.

An integer target means exactly that many slides unless the user says approximately. Count the title, section dividers, conclusion, bibliography, and appendices if present. Speaker notes, reveals within a slide, and the alternate navigation mode do not add slides. Do not add unrequested backup slides beyond the count. Cite sources on the slides that use them; a separate bibliography is optional.

Use the existing explanation as the organizational starting point and the original work as the authority for scientific claims. Check its edition and any recorded gaps or review limitations. Reuse satisfactory source work instead of starting over. If no structured outline exists, reconstruct the argument using the parent skill before choosing slides; creating an entire wiki website is not a prerequisite for a talk.

Reuse the reader's verified Supporting Materials collection. If one has not been prepared, use [scientific-work-supporting-materials](../scientific-work-supporting-materials/SKILL.md) to find useful talks, code, data, and supplements for this work. Keep it separate from scientific citations; link to the reader's collection or place it outside the slides so it does not change the requested count. Keep unpublished work local. Use only supplied material for a private talk unless the researcher has specified public search terms or authorized disclosure. Record any coverage gaps.

## Plan the story before the slides

Read [planning-and-depth.md](references/planning-and-depth.md) when choosing the route and allocating the slide budget. Save a compact slide plan with stable IDs, source-node mappings, and deliberate omissions.

Open like an academic seminar, in this order:

1. Establish the scientific setting and the prior knowledge needed to understand the question. Cite the essential prior works where their contribution matters.
2. Explain the motivation: what was unresolved, obstructed, or missing, and why resolving it is useful.
3. Give the take-home message early. State what this work establishes, under what conditions, and why it changes the situation. For a proof, state the theorem at an understandable level with its essential hypotheses; distinguish a proved result from conjecture, evidence, or a conditional conclusion.
4. Show the route through the argument, then explain the work itself. Use a compact horizontal logic diagram when several parts combine. Distinguish what must be accepted at this level from what the talk will justify in detail.

These are explanatory functions, not a mandatory one-slide-per-item template. They can share slides in a short talk. Do not delay the contribution behind an extended literature survey, or state it in technical terms that only later slides define. At the end, return to the take-home message, now supported by the assembled argument, with any material limitation still attached.

Present each selected part by its input, promised output, and role before descending into its proof or mechanism. A listener should understand that promise without needing the later details. Spend detail on the nonroutine ideas and difficult adaptations; summarize routine steps by naming the method, its input-to-output transition, and the conditions needed here. Be precise about novelty: neither a long calculation nor a new name establishes a breakthrough.

## Control depth, not font size

Keep the complete essential high-level argument at every length. Short decks may state intermediate results as clearly labeled claims whose proofs are omitted. Longer decks expand chosen claims into mechanisms, intermediate results, meaningful examples, original figures, and selected derivations. Allow uneven depth; prioritize what is central, unfamiliar, and useful to the audience. Do not pad a long deck with duplicate summaries, or make one slide for every tree node.

An audience may rely on its stated background, earlier visible slides, and explicitly stated premises. It should not need unopened wiki descendants, a later slide, the paper, or hidden speaker notes to understand the current claim and its role. Introduce paper-specific terminology only after explaining the concept in familiar language. Keep theorem conditions and logical qualifications visible; the calculation proving an intermediate claim can remain below the chosen depth.

Preserve three different structures: the hierarchy says what explains what; the authored `logic` says what establishes what; the slide order says what is spoken first. Sequence alone never creates a dependency arrow. Show independent branches as parallel, identify all jointly required inputs at the assembly step, and explain why they apply to the same setting or object. Link to the corresponding reader nodes for optional further study without making those links necessary to follow the talk.

## Write and build

Give each slide one main explanatory job and a title that conveys its claim or question. Use concise connected explanation, a legible figure, or a short equation as appropriate. Define symbols before use and say what an equation establishes. Split distinct conceptual turns; preserve a derivation's decisive inference rather than displaying a wall of algebra. A slide is neither a compressed paper page nor an outline of unexplained keywords.

Use the original paper's figures when they explain included material. Preserve attribution, figure numbers, labels, scales, and the distinction between the author's caption and your reading guide. A clearly labeled enlarged panel or detail can aid projection, with the complete original and caption reachable. Record figures omitted because their subject is outside the selected depth. Explanatory diagrams must be labeled as your reconstruction and must not replace original evidence.

Carry forward the figures' rights notices, including third-party exceptions. Inclusion and attribution do not establish permission to redistribute; check slide-specific copies, panels, and adaptations in the final license/reuse step. Explain any rights-driven omission or source-link alternative instead of silently changing the evidence.

Verify essential background citations in the primary literature when the needed information is not already available in the supplied sources. Cite the particular result, idea, or limitation it supplies; do not invent priority claims or include references merely as decoration. Put precise source locators next to delicate claims and retain them in the plan.

Follow [html-deck.md](references/html-deck.md) to build and check the artifact. Preserve one canonical slide order and editable content. Provide usable scroll and flip modes, stable slide links, keyboard controls, rendered math, and readable figures. Default to a clean seminar layout with strong contrast and enough white space for projection. Notes are optional elaboration, not a place to hide essential hypotheses or missing explanations.

Include the static bottom footer required by the parent's [site-footer workflow](../../references/site-footer.md). Resolve its creator, generation-model provenance (or explicit uncertainty), and rights wording through that shared procedure. Keep it outside the slides, with a persistent Credits link in presentation mode. It does not count as an extra slide and must not add a print page.

## Review the talk and deliver

Run [deck-review.md](references/deck-review.md) after the deck is drafted: at least two independent fresh reader agents overall, covering the opening, each conceptual section, transitions, and final assembly. Readers see only the audience's available material, never the original paper or unpresented descendants. Use their questions to revise the visible deck, with at most three assessment rounds in total. Existing reader reviews do not establish that a compressed deck is understandable.

Separately check scientific fidelity against the original source, including claims altered by compression, equations, assumptions, figures, and citations. Test the HTML, exact count, navigation, and layout. Record any unresolved scientific, review, or rendering limitation honestly; unavailable agents do not justify inventing a pass or withholding a usable draft.

Deliver the HTML with its required local assets, editable source, compact slide plan, and review record. Link to the deck and state the final slide count and any material limitation. Keep a local deck local unless publication is requested. On revision, update affected claims, diagrams, source mappings, and review packets together, retaining stable slide IDs where the concept is unchanged.

**Final handoff steps:** follow the parent's [license and reuse check](../../references/license-and-reuse.md), then its [site footer and confirmation workflow](../../references/site-footer.md). Verify that any existing rights note covers this deck's assets and adaptations. Build and inspect the ready preview before showing the complete proposed footer and asking the user to confirm or edit its exact message. Reuse approval for unchanged wording, reconfirm material changes, and keep the private approval record outside the website bundle. A pending preview is allowed; finalize only after confirmation. Repeat the short rights conclusion in the final response, including the shared reference's copyright-responsibility reminder if license information is missing.
