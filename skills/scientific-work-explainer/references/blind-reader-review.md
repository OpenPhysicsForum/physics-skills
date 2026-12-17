# Blind reader review

Run this loop after the structured explanation has been drafted and before treating its summaries as ready. Its purpose is to expose reasoning that is clear to an author who has read the paper but missing from the explanation itself. This is a comprehension test, not a paper referee report or a substitute for source verification.

## Reader profile and coverage

Default to a general graduate student in the relevant field who knows its ordinary foundations but has not read the work or learned its specialized terminology. State the assumed background explicitly in each packet: name the field and a short list of foundational knowledge. Do not silently grant familiarity with the paper's constructions, narrow subfield results, or nonstandard notation. Honor an explicit user choice of review audience; this test profile does not itself change an explicitly requested audience for the final reader.

Cover the root and **every internal node's summary**, not just representative branches. The root is still a required target when it is a leaf. Use at least two independent reader agents overall. One reader per target is sufficient when the assignments collectively include two or more readers; if there is only one target, assign two independent readers to it. An optional detailed-leaf review is separate and cannot replace summary coverage.

Use a fresh, target-specific agent context, normally one agent per target, configured to inherit no conversation history or source-aware context. Supply only the isolated packet and permitted images described below. If the available environment cannot provide this isolation, record the review as limited. Never reuse an author, source-aware auditor, or agent that has already read the target's descendants as its blind reader. Do not bundle ancestor and descendant targets into one context. The same reader may reassess a revised version of its own target if its context has remained uncontaminated. Fresh replacement reviewers are allowed, but do not restart the round count.

## Schedule within available agent capacity

Run the targets sequentially or in small batches; start with at most two active readers and reduce this if the runtime has fewer free slots. Finish a batch before starting the next. Keep each reviewer available for revisions of its own target instead of creating a new agent for every round. Use a supported close operation for reviewers no longer needed, when available; completion or interruption alone must not be assumed to release an open-thread limit.

Batching changes scheduling, not the review standard. Complete any delegated source check of revisions before freezing the next blind round; this also leaves capacity for readers. Keep the packets frozen across all batches of a round, then revise after collecting that round's feedback. Preserve fresh contexts and full target coverage. Do not reuse a source-aware agent or show a reviewer hidden descendants to fit a quota.

If a spawn or reviewer restart hits a limit, save completed assessments and the unassessed queue with their packet hashes. Account for other active agents, including source auditors; collect their results before retrying the pending work once, sequentially. If capacity is still unavailable, record the affected targets as `limited`; do not repeatedly retry or claim completion. On a later user-requested continuation, verify the saved packet hashes and resume pending targets in the same round when the text is unchanged. A failed agent start is not a reader assessment and does not consume a new round. Changed text follows the normal reassessment rules below. Report which scheduling strategy was actually tested and any remaining limit; a skill cannot guarantee additional runtime capacity.

## Build a limited packet

The source-aware author chooses context deliberately. Each review packet contains:

- The reader profile, target ID, title, and the target's public summary (or the root's content when it is a leaf).
- Direct child **titles** and the authored local prerequisite arrows, including joint-input labels. Child summaries, proofs, and other descendant content are excluded.
- Only explicitly approved public context: necessary ancestor summaries and named prerequisites. A prerequisite branch contributes its summary; a prerequisite leaf may contribute its complete public explanation.

Figures displayed in these permitted texts are part of the packet. Supply their actual image files and public captions, not only filenames or alt text. Only those exact figure files are allowed additional reads; do not supply the whole source PDF or neighboring pages. Record image hashes as part of the packet revision so a changed plot or diagram invalidates an old verdict even when its HTML reference is unchanged. Reviewers must inspect the permitted images and check that their notation and role are understandable at this level. If visual inspection is unavailable, record that part of the assessment as limited.

No target descendant may be included as context or as a purported prerequisite. If a reader seems to need a child's proof merely to understand the parent, improve the parent's statement of that child's promised result instead. Cross-links are not permission to fetch their destinations.

Use the bundled extractor as the author, for example:

```sh
python3 scripts/build_review_packet.py /path/to/work.json \
  --node target-id \
  --audience "Graduate student in the field; knows the stated foundations; unfamiliar with this work" \
  --context-node ancestor-id \
  --prerequisite prerequisite-id \
  --output /path/to/review-packets/target-r1.json
```

Repeat `--context-node` and `--prerequisite` only for material the reader needs; omit them when unnecessary. Paths to scripts are relative to the skill. The extractor refuses target descendants in either list and produces a packet with a content hash. Inspect the packet before assigning it: automated ancestry checks do not establish that the chosen context is pedagogically appropriate.

Give the reader only the isolated packet or its exact contents, any companion images listed under `images`, and the review instructions below. The extractor copies permitted figures into an `images/` directory beside the packet and includes their hashes in its revision; no-image packets need no companion files. Do **not** give the original paper, its source files or URLs, `work.json`, an exported HTML reader that embeds all nodes, prior author reasoning, source-aware audit notes, or a link to browse the surrounding workspace. The extractor limits supplied context; it is **not a sandbox**. Instruct the agent to read only its packet and listed images and to use no browsing, source retrieval, or other file exploration. If it accesses forbidden material, mark that assessment contaminated and replace it if rounds remain.

The reader may request a missing prerequisite from the author. It must not look that prerequisite up independently. The author decides whether it belongs in the target's explanation, its publicly reachable prerequisite material, or the assumed background. A new prerequisite must become part of the reader artifact as well as the next packet; a private explanation to the reviewer does not count.

## Ask for genuine reader questions

Send an instruction with this substance:

> Act as the graduate student described in the packet, unfamiliar with this work. Use only this packet and inspect the pixels of any companion images it explicitly lists. Do not consult the paper, follow links, browse, or inspect other files. First retell what the target establishes, its conditions, and how its child results combine, using your own words. Then ask the author the questions that prevent you from understanding it. Challenge unexplained steps and ambiguous wording rather than supplying missing reasoning from expert knowledge. Do not manufacture objections to meet a quota. You may accept a clearly stated child result without seeing its proof: test whether its meaning, inputs, output, and role are understandable, not whether the parent reproduces its derivation. If necessary background is missing, request a specific prerequisite. Return a verdict and the questions below.

Check the following through that retelling and questioning:

- Is the purpose and claim understandable, with its hypotheses, quantifiers, and regime intact?
- Can the reader say what each child takes as input, what it supplies, and how those outputs establish the parent's result?
- Are notation and specialized terms introduced before use? Is a paper-specific name being mistaken for an explanation?
- Is the difficult or novel idea visible, while routine steps are compressed only to the extent the stated background permits?
- Do the prose and arrows agree? Are parallel parts independent, and are all jointly required inputs identified? Does a displayed sequence represent dependence rather than reading order?
- Is the level boundary respected: enough information to understand the argument here without demanding lower-level derivations?

For each question return the target ID, a short quote or precise passage locator, the question, and why the stated graduate background does not resolve the confusion. A vague score such as “clarity 7/10” is not useful. Separate genuine confusion from optional stylistic preferences.

Use these verdicts:

| Verdict | Meaning |
|---|---|
| `satisfied` | The reader can retell the scoped claim and the logic correctly; no material comprehension question remains. |
| `revise` | The target text, a child interface, or the local logic leaves a specific unresolved confusion. |
| `needs_prerequisite` | A named piece of public prior knowledge is needed but absent from the packet. |
| `limited` | The assigned test could not be completed, the context was contaminated, or the claimed unfamiliarity could not be maintained. |

The source-aware author must inspect the retelling. A confident but incorrect retelling is evidence of a problem, not a pass merely because the reader wrote `satisfied`.

## At most three assessment rounds

Use **at most three assessment rounds total, including the initial assessment**. A round is a batch of reader assessments against frozen packets, followed by the author's response. Multiple targets reviewed in parallel belong to one round; repeatedly revising and resubmitting a target is not one extended round.

1. **Round 1:** Freeze the structured draft and its packets, assign all required targets, and collect retellings, questions, and verdicts.
2. **Author response:** Resolve supported questions in the public target text or prerequisite material. Clarify interfaces, reorganize a crowded summary, define essential notation, or fix a misleading arrow. If a request belongs to a child's proof, explain that disposition and ensure the child's promised result is already clear; do not drag the full proof upward. Check every scientific change against the original source. Never repair clarity by dropping hypotheses, changing quantifiers, or asserting a stronger result.
3. **Round 2, then round 3 if needed:** Regenerate and hash packets for changed targets and targets whose approved context changed. Resubmit the public text, not an oral or private answer that fills its gaps. Include newly created or split branch targets in the remaining rounds. Continue only while rounds remain and material comprehension questions or uncovered current targets remain.

Stop early when all required targets have satisfactory assessments of their **current** packets. A prior satisfactory verdict is reusable only while its target, local logic, approved prerequisites, and supplied context remain unchanged. Adding a branch, splitting a node, changing reviewers, or rewriting the root does not reset the three-round cap.

After round 3, preserve the best revised artifact but mark remaining questions unresolved. If the author changes text after its final assessment, mark that current packet `not_reviewed` rather than inheriting the old pass. Do not seek endless replacement reviewers until someone approves. Report incomplete coverage or remaining limitations briefly when delivering the artifact; do not claim the review passed.

If fresh independent agents are unavailable, record `limited`, explain that the blind test could not be performed, and still complete the authorized author/source checks and reader build. Self-review by an author who knows the work is not a fresh-reader substitute.

## Keep a compact record

Save a small JSON record such as `reader-review.json` beside the editable reader content. This is working evidence, not a new website workflow or a demand for a visible review dashboard. Store only what is needed to reproduce the review status:

- The review audience, current root/branch target inventory, and the round count with its cap of three.
- For each assessment: round, target, packet revision/path and hash, reader ID, retelling or its saved location, questions, and verdict.
- For each question: the author's visible change and location, or a reasoned disposition such as an out-of-scope request for the child's proof.
- Current coverage: each required target's latest packet hash and status, including unresolved, limited, and changed-but-not-reviewed targets.

Do not overwrite earlier questions or verdicts when a packet changes. Track revisions without copying the paper or private author reasoning into reviewer packets. The record should make it easy to distinguish “all current summaries understood by independent readers” from “the author revised the text but has not yet tested that revision.”

Finally, perform the separate source-aware fidelity check and the HTML interaction checks in the main skill. A blind reader's satisfaction supports comprehensibility of the supplied text; it does not certify the paper, the proof, or the renderer.
