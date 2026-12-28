# /// script
# requires-python = ">=3.10"
# dependencies = ["mcp==1.30.0"]
# ///
import asyncio,json,subprocess,sys,tempfile
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client

async def test(root):
    args=["-B",str(Path(__file__).with_name("reader.py")),str(root),"--write"]
    def git(*a):
        return subprocess.check_output(["git","-C",str(root),*a],text=True).strip()
    git("init","-q")
    for key,value in [("user.name","Test"),("user.email","test@example.org"),("commit.gpgsign","false"),("core.hooksPath","/dev/null")]:
        git("config",key,value)
    d=root/".openphysics/research"
    d.mkdir(parents=True)
    for name,s in [("claims.json","[]"),("contributions.json","[]"),("authors.json","{}"),("slack.md","# Slack\n")]:
        (d/name).write_text(s)
    git("add",".")
    git("commit","-m","Initial files")
    async with stdio_client(StdioServerParameters(command=sys.executable,args=args)) as (r,w),ClientSession(r,w) as client:
        await client.initialize()
        async def tool(name,fail=False,**args):
            result=await client.call_tool(name,args)
            assert bool(fail)==result.isError, result.content
            if isinstance(fail,str):
                assert fail in result.content[0].text, result.content
            return result.structuredContent
        row=dict(id="first",authors=["a"],title="Endpoints",summary="The bound needs an endpoint check.",at="2026-12-01T00:00:00Z",claims=["q"],flags=["Notes"])
        chip=dict(id="q",title="Endpoint comparison",claim="Does the estimate hold?",status="open",credit=["a"],inputs=[])
        data=dict(contribution=row,chips=[chip],new_authors={"a":"Ada"})
        await tool("draft_contribution",True,**dict(data,contribution=dict(row,flags=[])))
        # Bundled rules apply before the project supplies its own schemas.
        await tool("draft_contribution","date-time",**dict(data,contribution=dict(row,at="2026-01-02T10:30Z")))
        people=d/"authors.json"
        ambiguous='{"b":"First","b":"Second"}'
        people.write_text(ambiguous)
        await tool("draft_contribution","Duplicate JSON field",**data)
        assert people.read_text()==ambiguous
        people.write_text("{}")
        draft=await tool("draft_contribution",**data)
        assert not (await tool("get_claim",claim_id="q"))["indexed"]
        assert not (await tool("get_contribution",contribution_id="first"))["indexed"]
        await tool("draft_contribution",True,**dict(data,chips=[dict(chip,claim="theorem foo : True := by trivial")]))
        await tool("draft_contribution",True,**dict(data,contribution=dict(row,claims=["q","r"]),chips=[chip,dict(chip,id="r",title="Different title")]))
        assert not git("status","--porcelain")
        await tool("apply_contribution",True,draft_id=draft["draft_id"],approved=False)
        (d/"slack.md").write_text("# New content")
        await tool("apply_contribution",True,draft_id=draft["draft_id"],approved=True)
        draft=await tool("draft_contribution",**data)
        await tool("apply_contribution",draft_id=draft["draft_id"],approved=True)
        assert not git("diff","--cached","--name-only")
        assert (await tool("get_claim",claim_id="q"))["claim"]==chip
        git("add",".")
        git("commit","-m","Record the question","--trailer",draft["commit_trailer"])
        sha=git("rev-parse","HEAD")
        assert (await tool("contribution_commits",contribution_id="first"))["commits"]==[sha]
        await tool("draft_contribution",True,contribution=dict(row,id="other",at="2026-12-05T00:00:00Z",commits=[sha]))
        await tool("draft_contribution",True,contribution=dict(row,id="nearby"))
        await tool("draft_contribution",True,contribution=dict(row,flags=["Slack"]))
        print("MCP write, refresh, approval, stale draft, attribution window and commit resolution OK")

        # A project can tighten the requirements for new work while keeping legacy records.
        (d/"slack.md").unlink()
        (root/"notes").mkdir()
        (root/"notes/result.md").write_text("The endpoint still needs a bound for q.\n")
        later=dict(row,id="later",at="2026-12-05T00:00:00Z",sources=[],commits=[],files=["notes/result.md"])
        await tool("draft_contribution","existing slack.md",contribution=dict(later,flags=["Slack"]))
        await tool("draft_contribution","Slack flag required",contribution=later,slack_entry="Unlinked note")
        draft=await tool("draft_contribution",contribution=later)
        for kind in ("claim","contribution"):
            schema=Path(__file__).parent/"schemas"/(kind+".schema.json")
            obj=json.loads(schema.read_bytes())
            obj["required"]=list(obj["properties"])
            (d/(kind+".schema.json")).write_text(json.dumps(obj))
        await tool("apply_contribution","Stale draft",draft_id=draft["draft_id"],approved=True)
        project=d/"contribution.schema.json"
        original=project.read_bytes()
        await tool("draft_contribution","'files' is a required property",
                   contribution={k:v for k,v in later.items() if k!="files"})
        await tool("draft_contribution","'inputs' is a required property",contribution=later,
                   chips=[{k:v for k,v in chip.items() if k!="inputs"}])
        await tool("draft_contribution","date-time",contribution=dict(later,at="2026-12-05T00:00Z"))
        draft=await tool("draft_contribution",contribution=later)
        incompatible=json.loads(original)
        incompatible["properties"].pop("flags")
        incompatible["required"].remove("flags")
        project.write_text(json.dumps(incompatible))
        await tool("apply_contribution","Stale draft",draft_id=draft["draft_id"],approved=True)
        await tool("draft_contribution","'flags' was unexpected",contribution=later)
        assert not (await tool("get_contribution",contribution_id="later"))["indexed"]
        for extra in ({"$ref":"urn:test:external"}, {"$dynamicRef":"file:///unavailable"},
                      {"pattern":"(a+)+$"}, {"format":"custom"}, {"minItems":"1"}):
            invalid=json.loads(original)
            invalid["properties"]["flags"]["items"]=extra
            project.write_text(json.dumps(invalid))
            await tool("draft_contribution","Cannot validate against project",contribution=later)
        for invalid in (b"{",b'{"type":"object","type":"object"}',
                        json.dumps(dict(json.loads(original),**{"$schema":"urn:test:other"})).encode()):
            project.write_bytes(invalid)
            await tool("draft_contribution","Cannot validate against project",contribution=later)
        project.unlink()
        project.symlink_to(d/"missing")
        await tool("draft_contribution","Expected regular file",contribution=later)
        project.unlink()
        project.write_bytes(original)
        draft=await tool("draft_contribution",contribution=later)
        claim_schema=d/"claim.schema.json"
        claim_bytes=claim_schema.read_bytes()
        claim_schema.unlink()
        await tool("apply_contribution","Stale draft",draft_id=draft["draft_id"],approved=True)
        claim_schema.write_bytes(claim_bytes)
        draft=await tool("draft_contribution",contribution=later)
        (d/"slack.md").write_text("")
        await tool("apply_contribution","Stale draft",draft_id=draft["draft_id"],approved=True)
        (d/"slack.md").unlink()
        assert json.loads((d/"contributions.json").read_bytes())==[row]
        draft=await tool("draft_contribution",contribution=later)
        assert [line for line in draft["diff"].splitlines() if line.startswith("+++ ")]==["+++ b/contributions.json"]
        applied=await tool("apply_contribution",draft_id=draft["draft_id"],approved=True)
        assert applied["changed"]==["contributions.json"]
        assert json.loads((d/"contributions.json").read_bytes())==[row,later]
        assert project.read_bytes()==original and claim_schema.read_bytes()==claim_bytes
        assert not (d/"slack.md").exists()
        print("Project schemas, conflicts, unsafe inputs, drift, legacy rows and absent slack.md OK")

        (d/"slack.md").write_text("# Slack\n")
        url="https://openphysics.slack.com/archives/CTEST/p1234567890000000"
        entry=f"## 2026-12-06T00:00:00Z\n{url}\n[Endpoint](../../notes/result.md)"
        slack=dict(later,id="discussion",at="2026-12-06T00:00:00Z",flags=["Slack"],sources=[url,"notes/result.md"])
        draft=await tool("draft_contribution",contribution=slack,slack_entry=entry)
        assert (d/"slack.md").read_text()=="# Slack\n"
        applied=await tool("apply_contribution",draft_id=draft["draft_id"],approved=True)
        assert applied["changed"]==["contributions.json","slack.md"]
        assert (d/"slack.md").read_text()=="# Slack\n\n"+entry+"\n"
        print("Approved Slack entry with local note and synthetic permalink OK")
with tempfile.TemporaryDirectory() as folder:
    asyncio.run(test(Path(folder)))
