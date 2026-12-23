# /// script
# requires-python = ">=3.10"
# dependencies = ["mcp==1.30.0"]
# ///
import asyncio,json,subprocess,sys,tempfile
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client

async def test(root):
    args=[str(Path(__file__).with_name("reader.py")),str(root),"--write"]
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
            assert fail==result.isError, result.content
            return result.structuredContent
        row=dict(id="first",authors=["a"],title="Endpoints",summary="The bound needs an endpoint check.",at="2026-12-01T00:00:00Z",claims=["q"],flags=["Notes"])
        chip=dict(id="q",title="Endpoint comparison",claim="Does the estimate hold?",status="open",credit=["a"],inputs=[])
        data=dict(contribution=row,chips=[chip],new_authors={"a":"Ada"})
        await tool("draft_contribution",True,**dict(data,contribution=dict(row,flags=[])))
        draft=await tool("draft_contribution",**data)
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
with tempfile.TemporaryDirectory() as folder:
    asyncio.run(test(Path(folder)))
