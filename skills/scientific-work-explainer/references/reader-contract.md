# Content and HTML reader contract

Read this when turning the explanation into HTML. The bundled builder renders authored content; it does not extract the scientific argument or certify its correctness.

Deliver and link the generated `index.html`. Opening `assets/reader.html` directly shows a labeled sample demonstrating the template; it does not contain the user's paper. This distinction should be explicit when sharing links.

## Reader behavior

- Show a horizontal logic flow diagram as the primary navigation: prerequisites on the left, their conclusions on the right. Independent steps at the same stage may stack vertically without arrows between them. Use readable boxes and explicit prerequisite arrows, with enough width to see neighboring steps and horizontal scrolling for wider graphs. The bundled reader places it above the explanation. An indented outline alone does not satisfy this contract.
- Include a real positioned root box in the built HTML before JavaScript runs. Enhance that initial view with interaction; do not deliver an empty chart container that requires successful script startup to become visible.
- Open on the root explanation with the root collapsed. Clicking a branch box selects its summary and reveals its immediate children in a group frame. Clicking a child branch similarly reveals its parts, preserving the other expanded groups. Lay out visible groups without overlapping boxes or connectors running through boxes. Provide scrolling or pan/zoom when needed rather than shrinking labels to unreadable sizes.
- Provide a separate collapse control. Selecting an expanded branch keeps it expanded. Collapsing a branch must not erase or change the currently displayed explanation.
- A branch displays its summary, including contextual links to every direct child. A leaf displays its complete explanation. Avoid a summary-only landing page between the reader and a leaf's content.
- A prose link, graph node, breadcrumb, or cross-reference selects the same canonical node. Expand the selected node's ancestors, bring its box into view, highlight the selection and its containing groups, and support a direct URL to the node and browser Back/Forward. Keep the graph and displayed explanation synchronized.
- Selecting a graph box must leave the diagram in view, including on narrow screens. Offer explicit controls to read the selected explanation and return to the graph. A prose link can bring the newly selected explanation into view because the reader is already reading its text.
- Group frames and nesting express explanation containment. Only explicit `logic` relations create arrows, from prerequisite results toward the conclusions that use them. Never infer arrows from child order or navigational `dependencies`. Parallel siblings have no arrow between them. A relation with several inputs must visibly join them and say both or all are used, so separate inputs are not mistaken for individually sufficient proofs. Explain the corresponding inference and its assumptions in the prose.
- Keep the current location and parent route visible. At narrow widths, make navigation and content usable without clipping or unreadably small text. Native keyboard controls and visible focus indicators are required.
- Typeset mathematics, preserve source locators, and use readable body text and line length. Print the selected explanation without navigation clutter. No search service, account system, or hosted backend is required for this reader.
- Keep scientific citations in the bottom **Source References** section. When a node has supporting resources, show them in a separate sibling **Supporting Materials** section immediately afterward. Optional descriptions appear beneath their own citations in both the initial HTML and after navigation; these resources do not become scientific nodes or prerequisite arrows.
- Every newly authored website has a static bottom footer with the creator/model credit and copyright/reuse statement. Keep it outside the dynamically replaced article, visible without JavaScript and after node navigation, and readable on narrow screens and in print. It is ordinary read-only text, not a scientific node or a visitor editor. Follow [site-footer.md](site-footer.md) for provenance, wording, and user confirmation before finalizing.

## Editable content

Default to one JSON file for a small work. For a large work, individual authored pages may compile into the same JSON interface. Keep stable IDs and regenerate HTML after content edits. Source files remain separate and unchanged.

The schema is:

```json
{
  "title": "A descriptive title for the work",
  "audience": "Researcher background assumed by the explanations",
  "root_id": "main-result",
  "site_footer": {
    "credit": "This is created by {confirmed creator} with {verified generation model}.",
    "rights": "{copyright/reuse statement confirmed by the user}",
    "rights_url": "rights.html"
  },
  "nodes": [
    {
      "id": "main-result",
      "title": "What the work establishes",
      "children": ["key-estimate"],
      "logic": [],
      "summary_html": "<p>The local estimate is the only remaining input to this example's result: <a href=\"#node=key-estimate\">it controls the error uniformly</a>. State the actual result and explain this implication in the authored version.</p>",
      "sources": [{"label": "Author, work title, version, Theorem 1"}]
    },
    {
      "id": "key-estimate",
      "title": "Control the error uniformly",
      "children": [],
      "content_html": "<p>The complete, source-grounded explanation of this part goes here.</p>",
      "sources": [{"label": "Author, work title, version, Lemma 3"}]
    }
  ]
}
```

This is a format illustration, not adequate scientific content. Replace it with the work's actual explanation.

`site_footer` is optional for backward compatibility: existing JSON without it remains valid and renders without a footer. New skill runs must supply it before finalizing a website. If present, it is an object with required nonempty plain-text `credit` and `rights`, and an optional nonempty `rights_url`. No other footer keys are accepted; private approval/provenance records belong outside the public content and website bundle. Do not use HTML in the text fields: characters are preserved as text and HTML-escaped; control characters are rejected. The complete visible message is `credit` followed by `rights`, displayed as two paragraphs. The optional URL links the rights paragraph and uses the source-URL safety rules below. The builder emits the footer at `<!--SITE_FOOTER-->`, after the reader layout and outside `#article`; it does not depend on the runtime renderer.

Each node has exactly one place in the tree. Branches have a nonempty `children` array, an explicit `logic` array, and `summary_html`. Leaves have an empty `children` array and `content_html`; their `logic` may be omitted or empty. Do not put the opposite content field on the same node. The root may itself be a leaf for a short work; do not manufacture intermediate levels.

`children` gives explanation containment and a stable display order. `logic` separately describes prerequisite relations among those direct children. In a synthetic elementary example proving that x² + y² ≥ 0 for real x and y, a branch with children `first-square`, `second-square`, and `sum-bound` can declare:

```json
"logic": [
  {
    "from": ["first-square", "second-square"],
    "to": "sum-bound",
    "label": "Use both results"
  }
]
```

Every `from` list is nonempty and names distinct direct children. Its inputs are jointly required (AND); one input creates an ordinary prerequisite arrow. `to` names a different direct child. `label` is required, contains nonempty text, and is at most 120 characters. Choose a short description of the use, without inventing a stronger claim than the source supports. Use `"logic": []` explicitly when no sibling supplies a prerequisite to another. In particular, two independent estimates may jointly prove their parent while having no arrow between them.

If several relations have the same target, all their inputs are required, and the reader joins them at that target. Do not use separate relations to encode alternative sufficient proofs.

The relations in each branch must be acyclic. A source-to-target pair may appear only once, including across joint-input groups. These relations explain a use within the stated setting; they do not certify logical entailment. Keep external assumptions and the inference itself visible in the summary. A shared extraction or common notation does not establish a prerequisite arrow. If an argument contains alternative proofs or cases, explain that distinction in the prose and choose clear module boundaries; a multi-input relation always means jointly required inputs, never alternatives.

IDs use letters, digits, underscores, and hyphens, beginning with a letter or digit. Prefer short, lowercase descriptive IDs. Titles should describe an idea, result, or question rather than repeat a section number or opaque source jargon.

Every node needs a nonempty `sources` list and at least one scientific citation: an entry whose category is `primary`, `background`, or omitted. A list containing only supporting resources is invalid. Each entry requires a nonempty `label`. A scientific label should identify the work or inherited edition and a precise locator. Add `url` when a real link exists: an HTTP(S) source, or a relative file URL such as `sources/paper.pdf#page=12`. For local sources, paths are relative to the generated HTML, not the input JSON. Ship those files at the stated paths if the reader will be moved. A citation without a URL still renders its label; never invent a URL to satisfy the schema.

Each entry also accepts these optional fields:

- `category`: exactly `primary`, `supporting`, or `background`. Omission means `primary`, including in a mixed list. Primary entries cite the work and its direct scientific sources; background entries cite prior literature needed to understand it. Supporting entries identify directly related talks, code, datasets, author notes, or other resources found with the [supporting-materials subskill](../subskills/scientific-work-supporting-materials/SKILL.md).
- `description`: nonempty plain text explaining what the resource contains and why it is useful for this work or node. It is displayed directly beneath the citation, with or without a URL. Characters such as `<`, `>`, and `&` are preserved as text and HTML-escaped; control characters are rejected. Do not supply HTML markup.

For example, a root catalogue can extend the required paper citation with background and supporting resources:

```json
"sources": [
  {"label": "Author, work title, version, Theorem 1", "url": "sources/paper.pdf#page=12"},
  {
    "label": "Earlier author, background result, Theorem 2",
    "category": "background",
    "description": "States the background result used by this explanation."
  },
  {
    "label": "Author's talk on this work",
    "url": "https://example.org/work-talk",
    "category": "supporting",
    "description": "Explains the central construction and gives a worked example."
  }
]
```

The example links and labels are illustrative; replace them with verified resources. `primary` and `background` entries remain in **Source References**. If background entries are present, render nonempty groups in the order **Paper and primary sources**, then **Background literature**; otherwise keep the original flat citation list. `supporting` entries render only in the separate **Supporting Materials** section, which is absent when empty. Preserve authored order within each group. Legacy entries with only `label` and optional `url` validate and display as before. Both optional fields survive validation and are included in the embedded reader data.

Keep the work-wide supporting catalogue at the root, and add especially relevant resources to the individual nodes where they help. Do not copy every extra link into every node. Keep precise scientific citations on those nodes even when a supporting resource offers a useful alternative explanation.

Use inline citations when different passages depend on different locations, in addition to the node's source list. Include supplementary references only when they serve the current work. Clearly identify authored examples or additional derivations.

An optional `dependencies` array links canonical nodes needed for context or reused results. It provides navigation only and never generates an arrow. Explain the relationship, actual application, and jointly required premises in the prose. Use `logic` for explicit relations between siblings. Other explanatory cross-links can appear in prose without being listed as dependencies.

## HTML fragments and mathematics

Author semantic HTML fragments, not entire pages, inside the two content fields. The builder accepts basic paragraphs, emphasis, lists, headings, links, quotations, code, and tables. Use `<sub>` and `<sup>` for simple expressions. Do not include scripts, inline event handlers, embedded frames, or arbitrary presentation styling in the content.

Use `href="#node=stable-id"` for internal links. Every direct child must be referred to in its parent's summary. The surrounding sentence should explain the child's role; a disconnected navigation list does not satisfy the editorial requirement even if it passes structural validation.

For substantial equations, use TeX delimiters `\(...\)` and `\[...\]`, or `$...$` and `$$...$$`. Remember that JSON escapes backslashes: a literal `\(` is written as `\\(` in the JSON file. Supply a local KaTeX distribution with the build command; the builder embeds its scripts, stylesheet, and fonts. It makes no network requests to obtain dependencies. Preserve the renderer's license when redistributing it.

```sh
python3 scripts/build_reader.py /path/to/work.json \
  --output /path/to/index.html \
  --katex-dir /path/to/katex/dist
```

For content without TeX delimiters, omit `--katex-dir`; the basic reader is dependency-free. The explicit `--allow-raw-tex` option is for draft inspection only. A scientific reader with raw TeX where equations should be typeset is unfinished.

## Original paper figures

Include original figures next to the explanations that use them. A figure with detailed notation usually belongs in the relevant detailed node; an overview figure may belong in a summary when that summary explains its labels. Preserve the original figure number, panels, axes, legend, scale, and aspect ratio. Add a short reading guide explaining the visual's role. Retain the original caption or link to its exact paper page through the node's `sources`; distinguish an authored guide from the original caption. Include a source link to the original vector artwork when available.

Use semantic figure markup inside the node's `summary_html` or `content_html`:

```html
<figure>
  <img src="figures/figure-1.png" alt="A concise description of what the original figure shows.">
  <figcaption><strong>Figure 1 (original).</strong> Reader's guide: explain the relevant panels and the inference they support. Credit the authors and retain applicable attribution.</figcaption>
</figure>
```

Authored image paths are relative to the input JSON and point to local PNG, JPEG, or WebP files within its directory. The builder checks these assets and embeds their bytes into the generated HTML, so displaying the figures works offline even if the HTML is moved. Keep the separate image files with the editable JSON for rebuilding. Original PDF artwork can be rendered to a sufficiently sharp PNG without redrawing its content. Do not use generated lookalikes, active SVG, remote image URLs, or manually inserted data URLs in authored content. Optional positive integer `width` and `height` attributes describe intrinsic dimensions; the reader scales images responsively.

Inspect the actual extracted figures, including small labels and every panel, before delivery. Keep a compact figure inventory with source figure/page, original file or extraction region, asset path, and destination node. Record any transformations such as PDF-to-PNG rendering or whitespace cropping; do not silently crop out scientific content. Reusing one figure in several places is acceptable when it helps understanding, but prefer one canonical explanation and links to it over repeated large images.

If other content requires a different renderer, keep the same behavior and editable tree contract, and visually verify those additions. Do not flatten the explanation into one long page to accommodate a renderer.

## Validation and delivery

Before final delivery, run the [blind reader-review loop](blind-reader-review.md) on the root and branch summaries and retain its coverage and unresolved-question record. Structural validation below does not replace that comprehension review.

Run a content check without creating HTML:

```sh
python3 scripts/build_reader.py /path/to/work.json --check
```

The builder checks IDs, a rooted single-parent tree, reachability, dangling links and dependency IDs, branch/leaf content, source entries (including categories, descriptions, and a scientific citation on every node), direct-child links, and the optional footer's plain-text fields and safe URL. Footer and source URLs accept HTTP(S) or relative paths, rejecting credentials, control characters, backslashes, protocol-relative URLs, and active URL schemes. It requires branch `logic`, verifies every relation connects direct children, and rejects self relations, repeated pairs, and cycles. This validates structure and supported markup, not scientific truth, provenance, copyright ownership, or user approval.

After building, open the actual HTML. Verify that the initial root box is visible before script startup. Click the root and a deeper branch to reveal successive groups; check an ordered pair, a joint-input inference, and parallel siblings. Expanded and collapsed layouts must keep node boxes, group frames, and prerequisite arrows clear. Exercise selection with expansion, nested inline links, cross-branch links, ancestor revelation and highlighting, direct URLs, Back/Forward, and collapse while a descendant is selected. Confirm that selecting a box keeps the diagram visible and that the read control moves to the explanation. Check a leaf with math, tables, or figures and a narrow viewport. Print a near-limit leaf to inspect its approximate page length.

Deliver `index.html`, editable content, and any local linked assets. Basic reading should work locally. Source URLs may still require access to the source. If the user later changes background assumptions or asks for a different explanatory route, revise the hierarchy and summaries while retaining canonical references and source fidelity.

As the last handoff steps, apply [license-and-reuse.md](license-and-reuse.md) and [site-footer.md](site-footer.md). Package the readable rights note and required asset notices, link the note through `site_footer.rights_url`, and verify that the link resolves after moving the package. Preserve existing scientific citations and useful root source links. Inspect the complete footer in the ready preview, including with JavaScript off and after node navigation, then obtain or reuse the user's confirmation of that exact message before final delivery/publication. Keep the approval record outside the public bundle. The shared references define the rights reminder and confirmation procedure; do not add a licensing node to the scientific hierarchy.
