# Review an audience's path through the slides

This adapts the parent's [blind reader review](../../../references/blind-reader-review.md). Retain fresh contexts, independent retellings, visible revisions, source checks, honest verdicts, and the limit of three assessment rounds. Change the unit of review from every wiki branch to the conceptual sections actually presented. An accepted wiki is useful input, not evidence that the shortened talk has passed.

## Coverage and packets

Use at least two independent fresh reader agents overall, collectively covering the opening, each conceptual section and its transition, and the final assembly and takeaway. Two reviews of every slide are unnecessary. For a very short deck that forms one section, two readers can each review that section. Start at most two readers concurrently and honor actual runtime capacity; sequential scheduling is fine.

Readers should be unfamiliar with the work and have the declared foundational background, normally a general graduate-student background in the corresponding field. Start a fresh context that inherits no conversation history or source-aware material, and supply only the permitted review packet. If the environment cannot provide this isolation, record the review as limited. Do not reuse the author, a source auditor, or a reviewer already exposed to unpresented details as a blind reader.

Place review checkpoints at the opening's take-home message and roadmap, at each selected part's summary before its detailed justification, and at the final assembly. Combine checkpoints when they are the same slide or no deeper explanation follows. Review the intervening details and transitions as conceptual sections, not one isolated slide at a time.

Each packet contains:

- The audience profile, target section and slide IDs, and the review questions below.
- The actual visible slides up to the assigned checkpoint, including equations, figures, captions, and diagrams. For a summary checkpoint, stop before the slides that unpack its proof or mechanism. Supply rendered views where visual arrangement conveys meaning, together with text for accurate mathematical reading.
- Earlier slides the audience has already seen and needs for this section. State which earlier slides are supplied; do not replace them with an author's improved private summary.

Exclude the paper, hidden speaker notes, unpresented wiki descendants, later slides, and private author reasoning. Citation labels may stay visible, but reviewers must not follow them to obtain missing explanations. A reviewer may evaluate several consecutive checkpoints in one forward pass: collect its questions, retelling, and verdict before sending the next packet. Do not give it the complete deck at the start and merely ask it to pretend it has not seen later slides. Otherwise use isolated target packets. A satisfied assessment cannot be based on first reading a later explanation.

For a section that announces an intermediate result before proving it, readers may accept the stated result provisionally. They should still understand what it says, its scope, and why it helps. Requiring every announced lemma to be proved immediately would defeat the hierarchy.

## Reader task

Ask the reader to act as a questioning audience member, not an editor guessing the intended argument. Request a short retelling before a verdict:

1. What question is being answered, and what does this section establish? For the opening, what is the scoped take-home message and why does it matter?
2. What premises, earlier outputs, or explicitly announced results does it use? Are any essential terms or assumptions unavailable at this point?
3. How do the parts combine? Which are independent, which depend on others, and are any inputs required jointly?
4. What is the nonroutine idea, as distinct from routine implementation? What is merely promised and what has actually been justified at this depth?
5. What question would you ask the speaker before you could follow the next step? Cite the slide and offending phrase, formula, or diagram. Flag overload or unreadable figure labels where visible.

Use verdicts `satisfied`, `needs_revision`, `needs_prerequisite`, or `limited`. A vague “looks clear” is not adequate evidence. The author must inspect the retelling: a confident misunderstanding does not become a pass because the reviewer marked it satisfied.

## Revise, reassess, and stop

Freeze packets for each assessment round. Gather feedback before changing the slides in that round. Answer questions by revising visible claims, explanations, figures, or earlier prerequisite slides. Check scientific changes against the source. If a question asks for an intentionally omitted proof, explain that disposition and make the intermediate result's promise and role clear; do not automatically consume the budget proving every lemma.

Run at most three rounds total, including the initial assessment. Reassess affected sections and any later sections whose supplied prerequisite slides changed. A pass is reusable only while its packet content and supplied context remain unchanged. Renaming slides, replacing reviewers, or splitting sections does not restart the round count.

After the cap, deliver the best deck with unresolved questions and changed-but-unreviewed material identified. If agents are unavailable, preserve assessments already completed, finish source and HTML checks, and label the blind review `limited`. Follow the parent's capacity guidance instead of repeatedly attempting new spawns or claiming self-review is independent.

Keep `slides-review.json` or an equivalent compact record: section coverage, audience, round count, packet paths and hashes (including figure content), reviewer IDs, retellings, questions, author dispositions, and current verdicts. Do not expose a large review dashboard in the slides. Retain the distinction between comprehension review, source fidelity, and rendered HTML checks; none substitutes for the others.
