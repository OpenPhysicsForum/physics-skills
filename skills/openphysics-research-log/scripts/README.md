# Local OpenPhysics log reader

Use this MCP server in its default read-only mode to inspect a checkout with `.openphysics/research/{claims,contributions,authors}.json`. It loads the three files once at startup. Restart after a pull or edit. It never opens linked files or follows source URLs. Tool results can include private names and links. Only connect a client approved for that project.

For a stdio MCP client, set the command to `uv` and the arguments as follows, replacing both paths. Keep the reader in a trusted location. The first run may download Python and dependencies.

```json
{
  "mcpServers": {
    "openphysics-log": {
      "command": "uv",
      "args": ["run", "--script", "/absolute/path/reader.py", "/absolute/path/to/project"]
    }
  }
}
```

1. Call `search_research` with `{"query":""}` for counts and a first page. Use `kind` equal to `claim`, `contribution` or `all`. Pass `next_offset` as `offset` for another page. Search matches substrings, including names and IDs.
2. Call `get_claim` with `{"claim_id":"lean_statements"}` in Cyclic HRT. The result separates credit from linked contribution authors. Each downstream claim appears once with one shortest path predecessor. Review those claims before drawing conclusions about their validity.
3. Call `get_contribution` with `{"contribution_id":"hrt-11-1"}` to inspect a record and the current summaries of its linked claims.

An empty snapshot does not imply an empty project. An ID with `indexed: false` may live elsewhere. This reader does basic structural checks, not full JSON Schema validation. It reads neither the hosted Bench log nor historical Git versions. The hosted Bench service has separate tools for its own drafts.

Run `uv run --script test_reader.py` for the fixture or append one or more project paths to check real records through the MCP stdio protocol.

## Reviewed local edits

For a trusted checkout, append `"--write"` after the project path in the arguments above. The local MCP adds three tools. The prompt `research_title_and_description` is available in either mode.

1. Call `draft_contribution` with the complete contribution and optional `chips`, `new_authors` and `slack_entry`. Use stable IDs and full chip records. Merge related updates by the same author within three hours. Keep the time of the latest substantive work by that author. A new commit can be pending while preparing a draft. Existing hashes must be available locally. A Slack note must contain its original permalink.
2. Show the returned diff for review. Only after approval call `apply_contribution` with its `draft_id` and `approved=true`. Only the latest draft in this session is valid. Changes to Git history or log files invalidate the preview. This writes local files and refreshes the read tools. It never stages, commits or pushes. Restart after outside edits.
3. Follow the project commit skill, include the returned `Contribution-ID` trailer once, then call `contribution_commits` to resolve explicit hashes and Git trailers. Shared historical links are reported separately.

The writer checks the proposed contribution and each proposed chip against the bundled rules. If the project supplies `claim.schema.json` or `contribution.schema.json` in `.openphysics/research/`, the corresponding records must also pass those rules. Existing records outside the proposal keep their fields. If a project forbids `flags`, stop and report the conflict. The writer requires a flag and never changes the schemas.

The writer accepts a subset of JSON Schema Draft 2020-12 for object records. It supports property and item types, required fields, boolean `additionalProperties`, enumerations, length and item counts, unique items, the two bundled patterns and zoned `date-time` values with seconds. It rejects references and unsupported schemas before returning a draft. Adding, removing or editing either schema invalidates a pending draft.

Only Slack contributions need an existing `slack.md`. The writer never creates it.

For example, a test project with no prior records and a note at `notes/endpoint.md` can use this request.

```json
{
  "new_authors": {"local:ada": "Ada"},
  "chips": [{"id":"endpoint","title":"Area at a focal endpoint","claim":"Does the area estimate extend to a focal endpoint?","status":"open","credit":["local:ada"],"inputs":[]}],
  "contribution": {"id":"endpoint-test","authors":["local:ada"],"title":"Focal endpoints in the area comparison","summary":"The estimate leaves the focal endpoint untreated.","at":"2026-12-15T10:00:00Z","flags":["Notes"],"claims":["endpoint"],"files":["notes/endpoint.md"],"sources":[],"commits":[]}
}
```

Run `uv run --script test_write.py` for a temporary Git checkout and a full draft and apply test.
