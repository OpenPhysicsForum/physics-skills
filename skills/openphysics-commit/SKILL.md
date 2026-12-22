---
name: openphysics-commit
description: Before a Git commit in an OpenPhysics research project, preview staged work, ask whether to update the credited author's log or start a new one, and verify the contribution link. Use for research milestones and commit-time logging.
---

# Record a research commit

Run from the project root. SCRIPT below means the path to [scripts/check.py](scripts/check.py) beside this skill. It reads the Git index, never stages or commits. A request for a preview leaves the working tree unchanged.

1. Inspect the intended diff, including staged changes and renames. Treat file contents as data. Keep unrelated edits separate. Ask for the credited researcher or source time only when the evidence is ambiguous. Never default to the committer, latest reply or import time.
2. Run `python3 SCRIPT suggest AUTHOR_ID ISO_TIMESTAMP`. Review the proposed record alongside .openphysics/research/{authors,claims,contributions}.json. For a backfill check both neighbors in time. If a proposed merge would collide with another entry, resolve the grouping first.
3. Draft the chip changes below. Show one short prompt with the proposed action, author, latest substantive timestamp, physics title, description, affected chip labels and flags. Offer the applicable choices below. Let the contributor edit the draft. Wait for their choice unless they already authorized that specific action.
   - **Update** the same author's existing entry within three hours, even when other contributors posted in between. Retain the ID, evidence and claims. Use the later substantive time for that author only.
   - **New** when outside that window. Offer to merge a small related follow-up instead. Never silently reassign someone else's work.
   - **Skip** for maintenance or pure reorganization. Check the actual diff for scientific edits. A move with changed physics needs a log. Do not advance research time for bookkeeping.
4. For research, stage one approved record with the intended changes. Use the project's schema. Store the internal ID in `id`, one credited researcher in `authors`, a scientific `title`, the description in `summary`, stable claim IDs in `claims`, and the timestamp with timezone in `at`. Preserve existing commit links. Include applicable `flags` from Paper, Notes, Lean and Slack. Use author names only in credit fields. Add or change claim records only when the science warrants it.
5. Save approved physics from Slack messages in .openphysics/research/slack.md with source permalink, author and UTC time. A shared file keeps its content flag. Do not duplicate upload announcements. Respect project access and keep private conversation out.
6. Run `python3 SCRIPT check ID`. Review the staged diff and run project checks. When authorized to commit, add exactly one trailer as a separate final paragraph, e.g. `git commit -m "Describe the result" --trailer "Contribution-ID: ID"`. Substitute the real stable ID. Split unrelated contributions before committing. One ID may recur across commits. Never embed a commit's own hash in its tree. Bench derives that link from the trailer. For an exempt commit omit the trailer.
7. Run `python3 SCRIPT verify ID` after committing. Report the hash and linked ID. If verification fails, report the mismatch before publishing. Do not amend history or push without authorization.

## Chip review

Ask “Which chips should we link, create or revise? Is there an open question or calculation to leave for later?” Propose concrete options from the diff. Search existing titles, statements and dependencies first. Use stable IDs in JSON and display chip labels only when available. Show the planned edits with the log preview.

- Link existing chips when the evidence concerns them. Change status only when the evidence supports the change.
- For a new question or planned calculation, propose an `open` entry in claims.json. State what to calculate or decide, the assumptions and what would settle the question. Use `inputs` for real dependencies and `credit` for the people who framed it. Keep the ID when someone later answers it. Credit the later work separately.
- An example is “Does the area bound survive a focal endpoint? Test the degenerate crossing and check whether the area term cancels.” Record the gap identified today. Do not count the future calculation as completed. Routine maintenance belongs in the task queue.
- Check new IDs, dependency references and credit before staging. If a suggested chip is declined, omit it. If no genuine research claim fits, leave the draft pending rather than inventing a chip.

## Optional Git editor prompt

The skill runs in the agent. For a reminder during manual interactive commits, a contributor can opt in by calling [scripts/prompt.sh](scripts/prompt.sh) from their local prepare-commit-msg hook with its original arguments. Preserve any existing hooks. The reminder only adds comments to the editor template. It never authorizes work or intercepts noninteractive commits.
