# Local OpenPhysics log reader

Use this read-only MCP server to inspect a checkout with `.openphysics/research/{claims,contributions,authors}.json`. It loads the three files once at startup. Restart after a pull or edit. It never opens linked files or follows source URLs. Tool results can include private names and links. Only connect a client approved for that project.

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

An empty snapshot does not imply an empty project. An ID with `indexed: false` may live elsewhere. This reader does basic structural checks, not full JSON Schema validation. It reads neither the hosted Bench log nor historical Git versions. Use the separate Bench tools for drafts.

Run `uv run --script test_reader.py` for the fixture or append one or more project paths to check real records through the MCP stdio protocol.
