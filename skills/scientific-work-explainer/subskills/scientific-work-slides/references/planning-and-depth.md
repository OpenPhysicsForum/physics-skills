# Plan a dependency-complete seminar

The outline is a map of possible explanations, not a slide sequence. Choose a coherent route through it that fits the target length and the audience. A short talk can explain the whole strategy without proving every intermediate statement.

## Choose the level of explanation

First identify the question, scoped main result, decisive ideas, and the minimal set of intermediate outputs needed to connect them. Preserve that path at every requested length. Mark other topics as background, optional depth, or outside this talk's scope.

For each major part, decide whether the audience will:

- Accept its precisely stated output, understanding its inputs and use, while its proof is omitted.
- Understand the mechanism and why it overcomes the relevant obstacle.
- Follow selected technical steps that justify the mechanism.

Then allocate slides to the opening, major parts, assembly, and conclusion. Reserve explanatory space for transitions and prerequisites before expanding technical branches. Prefer extra depth where it resolves a likely misunderstanding or illuminates the work's central contribution. Familiar background needs less time than a subtle new interface even if the background occupied more pages of the paper.

These examples illustrate depth choices, not fixed allocations:

| Target | Typical treatment of the same substantial work |
| --- | --- |
| 10 slides | Essential setting and motivation; scoped result; whole strategy; major parts through their inputs, outputs, and central ideas; final assembly and takeaway. Most proofs stay as stated intermediate results. |
| 30 slides | The same complete argument, plus mechanisms of the decisive parts, explanations of the important interfaces, selected derivations, original figures, and examples that expose the difficulty. |
| 40 slides | Further justification where it materially improves understanding: a difficult construction, a delicate limit or compatibility condition, a comparison explaining novelty, or selected technical lemmas. More background or a full leaf-by-leaf traversal is not automatically warranted. |

Adjust for the work and audience. If the requested budget cannot accommodate both the essential premises and a requested detailed proof at readable size, first remove optional depth and redundant transitions. If the constraints still conflict, present the concrete scope tradeoff to the user. Do not silently change the count, drop a hypothesis, or shrink text to claim compliance. An unnecessarily large exact target also calls for useful agreed scope rather than filler.

## Keep the logic visible

A useful section pattern is: restate the part's promise, explain the obstacle and idea, show the selected justification, and return to what has now been established. Combine these functions when they fit one slide; do not multiply dividers and recaps mechanically.

At a descent, show which claim is being opened. At the return, name the output now available for later use. A small recurring map or breadcrumb can orient the audience without redrawing the full tree on every slide.

Suppose the top level has independent results A and B and a step C that requires both. Show A and B in parallel with both feeding C; a joint label can say “A and B, for the same construction.” Presenting A before B does not mean A proves B. If A has a subproof A1 → A2, that expansion belongs inside A. A shared lemma can be introduced once and recalled at later applications, with its relevant assumptions checked each time.

When aggregating several source nodes into one box, explain the aggregate result. Do not infer new arrows from grouping, shared vocabulary, or source order. If a dependency is omitted from the diagram for space, state the required premise visibly in the accompanying explanation.

## Keep a compact plan

Save `slide-plan.json` (or an existing equivalent) beside the deck. It is a planning and traceability record, not a second independent copy of all slide prose. Include:

- Source work, edition, and the path or revision of the structured explanation.
- Audience and assumed foundations, target slide count, optional duration and emphasis, and the counting convention.
- Ordered slide IDs and numbers. For each slide: its explanatory job, central claim or question, source node IDs, introduced concepts, required premises or earlier slide IDs, precise source references, and figure use if any.
- Coverage of the indispensable top-level parts: where each is stated, where it is explained, and whether its proof is shown or omitted. Record excluded optional branches, figures, and the reason for exclusion.
- New or modified explanatory diagrams and their logical relations, so their arrows can be compared with the outline.

For example, a plan entry can have this shape; identifiers and locators below are illustrative:

```json
{
  "id": "combine-estimates",
  "number": 8,
  "job": "assembly",
  "message": "The two estimates apply to the same object and together give the claimed bound.",
  "node_ids": ["assembly"],
  "introduces": [],
  "requires": ["estimate-a", "estimate-b"],
  "sources": [{"work": "primary", "locator": "Theorem 1, final proof paragraph"}],
  "logic": [{"from": ["estimate-a", "estimate-b"], "to": "bound", "joint": true}],
  "figures": []
}
```

Check that every required concept is part of the declared background, introduced earlier, or defined on the slide using it. State an intermediate result before using it even if its proof will come later. A preview may announce a future result after defining its meaning; it may not require future definitions for comprehension.

References and optional reader links enrich this route. They do not repair a missing step in the visible explanation.
