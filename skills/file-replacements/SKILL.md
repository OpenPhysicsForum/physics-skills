---
name: file-replacements
description: Review arXiv revisions, superseded notes and scratch dates when a project imports a paper, replaces a file, audits its claim map or runs the file-replacements maintenance task.
---

Use the project's maintenance queue and the contributor's authorized scope. Run `python3 maintenance/skills/file-replacements/scripts/review.py` from the project root. In the shared skill, use the copy in this skill's scripts folder. The default scan only reads local records.

Group paper versions by base arXiv ID. A versionless citation identifies a paper but supplies no revision number. Check the paper's own versioned source, the contribution and the indexed document path before pairing revisions. A citation in another paper, a shared title, or a similar filename alone is insufficient. For non-arXiv files compare the work, provenance, paths and Git rename evidence. Flag parallel alternatives, uncertain relationships and branches for review.

Show the old and new paths, document identity, revision numbers, proposed archive time and evidence. Preserve the existing contribution IDs, attribution, research timestamps and stable claim IDs. Confirm the scope before moving anything. A newer version can coexist with an older version. Use the actual retirement date when known. Mark an approved estimate as inferred. Never infer a date from Git import time.

For an approved arXiv transition run the script with `--record OLD_LOG NEW_LOG --paths OLD_PATH NEW_PATH --scratch-at UTC_TIMESTAMP`. Add `--inferred` for an estimate and `--record-path PATH` for a citation file representing a virtual document. This writes only the file history. For other works use the same file-history format with the known replacement and omit unverified arXiv fields.

After approval, move the superseded repository file to the matching scratch/ path with git mv. Preserve source links, document history and the prior claim graph. Check for path collisions and broken references. Test the map just before and at scratchAt. Claims with other active sources stay visible. Verify the project reader inventory when required. Report any unresolved revisions before closing the task.
