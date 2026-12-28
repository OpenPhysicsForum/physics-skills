# /// script
# requires-python = ">=3.10"
# dependencies = ["mcp==1.30.0"]
# ///
import asyncio
import json
from pathlib import Path
import sys
import tempfile
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from reader import load


async def check(root, fixture=False):
    params = StdioServerParameters(command=sys.executable, args=[str(Path(__file__).with_name("reader.py")), str(root)])
    async with stdio_client(params) as (r, w), ClientSession(r, w) as client:
        await client.initialize()
        tools = (await client.list_tools()).tools
        assert {t.name for t in tools} == {"search_research", "get_claim", "get_contribution"}
        assert all(t.annotations.readOnlyHint for t in tools)

        async def call(name, **kwargs):
            res = await client.call_tool(name, kwargs)
            assert not res.isError, res.content
            return res.structuredContent

        c, u, a = load(root)
        res = await call("search_research", query="", limit=1)
        assert res["total"] == len(c) + len(u)
        for cid in c:
            hit = await call("get_claim", claim_id=cid)
            assert hit["claim"] == c[cid]
        for uid in u:
            assert (await call("get_contribution", contribution_id=uid))["contribution"] == u[uid]
        assert not (await call("get_claim", claim_id="../../etc/passwd"))["indexed"]
        if fixture:
            assert res["next_offset"] == 1
            assert (await call("search_research", query="nAmE", kind="contribution"))["total"] == 1
            assert (await client.call_tool("search_research", {"query": "", "limit": 100})).isError
            hit = await call("get_claim", claim_id="A")
            assert [(k["id"], k["distance"]) for k in hit["potential_downstream"]] == [("B", 1), ("C", 2)]
            assert hit["credit"][0]["id"] == "x" and hit["contributions"][0]["authors"][0]["id"] == "y"
            assert not (await call("get_contribution", contribution_id="U"))["claims"][1]["indexed"]
        print(root.name, res["snapshot_counts"], "OK")


async def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        d = root / ".openphysics/research"
        d.mkdir(parents=True)
        claims = [dict(id=k, title=k, claim=k, credit=["x"], inputs=[parent], status="proposed")
                  for k, parent in zip("ABC", "CAB")]
        for key, data in {"claims": claims, "authors": {"x": "Author", "y": "Name"},
                          "contributions": [dict(id="U", title="U", summary="text", claims=["A","D"], authors=["y"])]}.items():
            (d / (key + ".json")).write_text(json.dumps(data))
        await check(root, True)
        # A duplicate inside one record can silently replace its attribution.
        for filename, field in (("authors.json", "x"), ("claims.json", "credit"),
                                ("contributions.json", "authors")):
            path = d / filename
            saved = path.read_text()
            path.write_text(saved.replace("{", '{"' + field + '": "discarded", ', 1))
            try:
                load(root)
            except ValueError as exc:
                assert "Duplicate JSON field" in str(exc)
            else:
                raise AssertionError(f"Duplicate field accepted in {filename}")
            path.write_text(saved)
        p = d / "claims.json"
        p.write_text(json.dumps(claims * 2))
        for i in range(2):
            try:
                load(root)
            except ValueError:
                pass
            else:
                raise AssertionError("invalid log accepted")
            p.unlink()
            p.symlink_to(d / "authors.json")
    for project in sys.argv[1:]:
        await check(Path(project))


if __name__ == "__main__":
    asyncio.run(main())
