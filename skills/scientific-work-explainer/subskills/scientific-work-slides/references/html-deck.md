# HTML seminar deck

Make an actual presentation, not a wiki reader with smaller text. Default to a landscape seminar layout, normally 16:9, but honor an existing template. The same ordered slides must work for someone scrolling alone and for someone presenting one slide at a time.

## Content and packaging

Use one canonical ordered slide list with stable IDs. It may be semantic `<section>` elements in editable HTML, or structured data that a renderer uses to generate those sections. If using a generator, include its content input and build instructions. Do not maintain separate slide prose for scroll and flip modes.

Deliver `index.html` and any required local assets in one portable directory. Keep the slide plan and review record nearby. HTML should open directly from disk without a server, package installation, or build step for the reader. Inline CSS and navigation code are suitable for a small deck. Bundle required math, fonts, and images locally, or render math ahead of time; external citation links are fine, but reading the slides must not depend on a network connection. Avoid runtime `fetch()` of adjacent JSON that fails under `file://`.

Apply the final [license and reuse check](../../../references/license-and-reuse.md) and [site footer and confirmation workflow](../../../references/site-footer.md). Include the readable rights note and required asset notices in the portable package; a shared note must cover the deck's actual copies and adaptations. The shared references define missing-license wording, creator/model provenance, and user approval; do not invent a second procedure here.

Keep editable `credit`, `rights`, and optional `rights_url` fields for the public footer, using the parent's `site_footer` shape when the deck has structured input. Treat both text fields as plain text and escape them; validate the URL as HTTP(S) or a relative rights-page path with the parent reader's URL rules. Do not include private approval records in these fields or in the published bundle. Render one static `<footer id="site-footer">` below the slide container, outside the canonical slide list. Show the complete credit and rights text in scroll mode even without JavaScript. In Present mode, provide a persistent Credits link that exposes that same footer and preserves the current slide. The footer is read-only for visitors, is not an extra slide, and must not generate an extra print page. If included in print, put it in an existing margin/credits area without clipping or shrinking the scientific content.

Use actual text and rendered math rather than screenshots of prose or equations. Existing project math assets can be reused. Verify every mathematical expression renders, including delimiters and macros introduced by the paper. Preserve original figure aspect ratios and labels. Make a complete figure or high-resolution version reachable when a slide uses a labeled detail. Figure enlargement is a view of the same slide, not an extra slide in the count.

## Navigation

- Offer explicit **Scroll** and **Present** controls. Default to scroll for reading; preserve the current slide when switching modes.
- In scroll mode, show all slides in order with native vertical scrolling. A narrow viewport can reflow or enlarge slide content instead of reducing it to unreadable thumbnails.
- In presentation mode, show one slide with previous/next controls and `current / total`. Support Left/Right or Page Up/Page Down, Home/End, and Escape to leave presentation or fullscreen. Space may advance if it does not conflict with a focused control.
- Do not intercept typing, shortcuts with modifiers, or keystrokes intended for links, forms, or native controls. Provide visible focus and accessible names for controls.
- Give each slide a stable fragment link, such as `#slide=main-result`, and support direct loading plus browser Back/Forward. A small slide picker or outline should allow nonsequential navigation. Debounce or replace scroll-position updates so scrolling does not fill browser history with every frame.
- Fullscreen is optional. No autoplay, required animation, or hidden reveal should be necessary to understand a slide. If using reveals, provide a show-all state and print the complete content.

Render all slides in the initial HTML when practical. If scripting fails, the default scroll view should remain readable. A direct link into the middle may presume preceding slides; keep the outline and route back to the opening readily available.

## Projection, printing, and inspection

At a typical 1280×720 presentation viewport, ordinary text should be comfortably readable at a distance; about 24–30 CSS pixels is a useful starting range, not a license to overfill the slide. Source footers may be smaller but must remain legible. If a slide overflows, edit or reallocate content rather than hiding the overflow or scaling all text down. Avoid vertical scrolling inside a projected slide. Use sufficient contrast and more than color alone to distinguish logical roles.

Show essential assumptions beside the claims they restrict. Optional speaker notes can explain a calculation, timing, or further reading; keep them clearly separate and hidden from ordinary projection. The visible slide sequence must carry the scientific story without those notes.

Print styles should reveal all slides in order, normally one slide per landscape page, with controls hidden and complete content visible. The target count is the canonical number of slide sections, not an accidental browser pagination count. Check print layout before calling a PDF export ready; PDF generation itself is optional.

Before delivery, check:

1. Exactly the requested number of canonical slides, with unique stable IDs and the same order in both modes.
2. The first, last, densest, most mathematical, and figure-heavy slides; inspect each distinct layout and any slide with suspected overflow. Check text, equations, labels, citations, and absence of clipped content at a representative presentation viewport.
3. Mode switching in the middle, previous/next, keyboard use, direct links, Back/Forward, the slide picker, and the narrow scroll view.
4. Local/offline loading of math, figures, fonts, and source links; no missing assets or runtime errors. External references may need the network when opened. Check the footer before script startup, at the bottom of scroll mode, and via Credits in presentation mode; verify its rights link and return to the selected slide.
5. Print styles and show-all behavior when applicable. If editable structured data drives the deck, rebuild once and check that the output matches it.

Use a browser or the available local rendering tools. If visual inspection is unavailable, still perform structural and asset checks and report the unverified layout rather than claiming a visual pass.

After the preview is ready, use the shared [footer workflow](../../../references/site-footer.md) to show the full proposed message and obtain or reuse exact-wording confirmation before final website delivery/publication. A draft preview awaiting confirmation is allowed. Compare the final text and URL to the private approval record; the builder and visual checks cannot establish user approval.
