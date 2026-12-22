# One result, two claims

The [example](example.json) uses invented names and a simple sequence. Copy individual records into the corresponding arrays, not the example envelope. The initial snapshot has two claims. The reviewer checks a single claim using the second term. Only that claim changes in the final snapshot. Preserve the earlier version in Git.

The existing contribution schema requires a nonempty claims list and an `at` timestamp with a time zone for every contribution. Use the original event time. If it is unknown, flag the gap before recording the entry. Omit files if none exist. A research contribution can have an empty commits list. For a contribution with no claim, keep a Bench note pending agreement on the schema. Do not manufacture a claim or a Git commit.

For a file-level link, check the compiled reader’s claim record for the same step and document. A shared commit or a pair of lists does not establish that every file supports every claim. Keep at most one contribution per researcher per project in any three-hour window. Update the existing record and reuse its ID, even if someone else posted in between. Use the latest source time in UTC. Beyond three hours, use judgment to merge a small follow-up or log it separately if it changes the science. Preserve every result, correction, file, source and credit. Describe the physics in the title and summary. Keep names in the credit field and version labels out of titles.

## When the result came from Slack

When logging a substantive Slack result, derivation, counterexample or correction, save a self-contained, approved physics note in the same commit as the log entry. Append it to `.openphysics/research/slack.md` under a heading with its UTC timestamp. Check the permalink first to avoid duplicates. Include the original credit, UTC source time, evidence and open questions. Keep private discussion and unapproved attachments out. Record the source path in `files` and the authorized permalinks in `sources`.

Use the exact message timestamp in `at`. If several messages develop one result, retain their individual permalinks and dates and use the last contributing message for `at`. Ignore the time of import and unrelated replies. Keep individual results, challenges and corrections explicit in the notes. Link every relevant note to the contribution under the three-hour rule. Keep the Slack flag when the note is saved as Markdown.

Write the source file, contribution, new author mappings and any claim changes in the same Git change. Use exactly one `Contribution-ID` trailer per research commit. Split independent contributions before committing. Maintenance and pure moves are exempt. Do not put a commit's own hash in its contents. Verify that all expected IDs and paths are present in the committed tree, that the counts match the per-path diff and that source timestamps survived the import. If the repository write fails or is pending, describe the entry as a draft.
