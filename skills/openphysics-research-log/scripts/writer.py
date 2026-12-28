"""Local proposals with exact-diff review, optimistic concurrency and fixed paths."""
import difflib
import hashlib
import json
import os
import re
import stat
import subprocess
import tempfile
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any
from jsonschema import Draft202012Validator, FormatChecker, SchemaError
from mcp.types import ToolAnnotations

FILES = ("authors.json", "claims.json", "contributions.json", "slack.md")
SCHEMAS = ("claim.schema.json", "contribution.schema.json")
FORMATS = FormatChecker(formats=[])


def require(ok, message):
    if not ok:
        raise ValueError(message)


def moment(stamp):
    dt = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    require(dt.tzinfo is not None and "T" in stamp, "Use an ISO timestamp with time zone")
    return dt


@FORMATS.checks("date-time", raises=ValueError)
def zoned_timestamp(value):
    if not isinstance(value, str):
        return True
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
                        r"(?:\.[0-9]+)?(?:Z|[+-][0-9]{2}:[0-5][0-9])", value):
        return False
    moment(value)
    return True


def project_validator(name, raw):
    """Accept only the offline subset used by the project record schemas."""
    def unique(pairs):
        fields = dict(pairs)
        require(len(fields) == len(pairs), "Duplicate JSON field")
        return fields

    def invalid_number(_):
        raise ValueError("invalid number")

    def check(node):
        # Check before invoking jsonschema. Never resolve references or run arbitrary patterns.
        allowed = {"$schema", "title", "description", "type", "properties", "required",
                   "additionalProperties", "items", "uniqueItems", "minItems", "maxItems",
                   "enum", "format", "pattern", "minLength", "maxLength"}
        require(isinstance(node, dict) and node.keys() <= allowed, "unsupported keyword or schema")
        if "$schema" in node:
            require(node["$schema"] == Draft202012Validator.META_SCHEMA["$id"], "unsupported dialect")
        if "pattern" in node:
            require(node["pattern"] in (r"\S", "^[0-9a-f]{40}$"), "unsupported pattern")
        if "format" in node:
            require(node["format"] == "date-time", "unsupported format")
        require(isinstance(node.get("additionalProperties", False), bool), "expected boolean additionalProperties")
        require(isinstance(node.get("properties", {}), dict), "expected property map")
        for child in node.get("properties", {}).values():
            check(child)
        if "items" in node:
            check(node["items"])

    try:
        schema = json.loads(raw, object_pairs_hook=unique, parse_constant=invalid_number)
        check(schema)
        require(schema.get("type") == "object" and schema.get("properties"), "expected a record schema")
        Draft202012Validator.check_schema(schema)
    except (ValueError, SchemaError, RecursionError) as exc:
        reason = str(exc) if isinstance(exc, ValueError) else "malformed schema"
        raise ValueError(f"Cannot validate against project {name} ({reason})") from exc
    return Draft202012Validator(schema, format_checker=FORMATS)


def validate(kind, record, project):
    name = kind + ".schema.json"
    schema = json.loads((Path(__file__).parent / "schemas" / name).read_bytes())
    Draft202012Validator(schema, format_checker=FORMATS).validate(record)
    if name in project:
        error = next(project[name].iter_errors(record), None)
        if error:
            raise ValueError(f"Project {name} rejects proposed {kind} at {error.json_path}. {error.message}")


def history(root):
    args = ["git", "-C", str(root), "--no-pager", "log", "--all", "HEAD", "--no-show-signature",
            "--format=%H%x09%(trailers:key=Contribution-ID,valueonly,separator=%x2C)"]
    if subprocess.run(["git", "-C", str(root), "rev-parse", "--verify", "--quiet", "HEAD"],capture_output=True).returncode:
        require(subprocess.run(["git", "-C", str(root), "rev-parse", "--git-dir"],capture_output=True).returncode == 0, "Expected a Git checkout")
        return {}
    data = subprocess.check_output(args, text=True, timeout=30)
    result = {}
    for line in data.splitlines():
        sha, _, ids = line.partition("\t")
        result[sha] = set(filter(None, ids.split(",")))
    return result


def snapshot(folder):
    require(not folder.is_symlink() and not folder.parent.is_symlink(), "Unsafe log directory")
    result = {}
    for name in FILES + SCHEMAS:
        path = folder / name
        try:
            mode = path.lstat().st_mode
        except FileNotFoundError:
            require(name in SCHEMAS or name == "slack.md", "Missing " + name)
            continue
        require(stat.S_ISREG(mode), "Expected regular file " + name)
        result[name] = path.read_bytes()
    return result


def replace(path, data):
    fd, name = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            os.fchmod(f.fileno(), path.stat().st_mode & 0o777)
            f.flush()
            os.fsync(f.fileno())
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def attach(server, root, reload_records):
    folder = root / ".openphysics/research"
    drafts = {}
    ro = ToolAnnotations(readOnlyHint=True, openWorldHint=False)

    @server.tool(annotations=ro)
    def contribution_commits(contribution_id: str) -> dict[str, Any]:
        """List commits resolved from history and explicit IDs. Report historic split links."""
        _, logs, _ = reload_records()
        require(contribution_id in logs, "Unknown contribution")
        by_sha = history(root)
        for key, row in logs.items():
            for sha in row.get("commits", []):
                by_sha.setdefault(sha, set()).add(key)
        return {"commits": [k for k, v in by_sha.items() if contribution_id in v],
                "shared": {k: sorted(v) for k, v in by_sha.items() if contribution_id in v and len(v)>1}}

    @server.tool(annotations=ro)
    def draft_contribution(contribution: dict[str, Any], chips: list[dict[str, Any]] | None = None,
                           new_authors: dict[str, str] | None = None,
                           slack_entry: str = "") -> dict[str, Any]:
        """Preview a full contribution and optional complete chip upserts. Supply id, authors, title,
        summary, at, claims, flags. Check project requirements for files, commits and sources.
        No disk change. Use only approved Slack content."""
        before = snapshot(folder)
        project = {name: project_validator(name, before[name]) for name in SCHEMAS if name in before}
        claims, logs, authors = (dict(rows) for rows in reload_records())
        require(before == snapshot(folder), "Records changed during read")
        for k, name in (new_authors or {}).items():
            require(k.strip() and name.strip() and k not in authors, "Invalid or existing author")
            authors[k] = name
        r = contribution
        validate("contribution", r, project)
        key = r["id"]
        require(re.fullmatch(r"[A-Za-z0-9._+-]+", key), "Use a stable ID without whitespace")
        require(r.get("flags"), "Flags required")
        require(len(r["authors"]) == 1 and r["authors"][0] in authors, "One known researcher required")
        when = moment(r["at"])
        old = logs.get(key)
        if old:
            require(old["authors"] == r["authors"] and moment(old["at"]) <= when, "Preserve credit and latest time")
            for field in ("claims", "sources", "commits", "files", "flags"):
                require(set(old.get(field, [])) <= set(r.get(field, [])), "Preserve existing " + field)
        hashes = history(root)
        added = set(r.get("commits", [])) - set((old or {}).get("commits", []))
        for sha in added:
            require(sha in hashes and not hashes[sha] - {key}, "Unknown or already linked commit " + sha)
        for other, entry in logs.items():
            if other == key:
                continue
            if r["authors"][0] in entry["authors"]:
                require(abs(when - moment(entry["at"])) >= timedelta(hours=3), "Review nearby log " + other)
            require(not added.intersection(entry.get("commits", [])), "Commit belongs to " + other)
        logs[key] = r
        from claim_quality import check_card
        edits = chips or []
        require(len({c['id'] for c in edits}) == len(edits), "Duplicate chip edit")
        for c in edits:
            validate("claim", c, project)
            cid = c["id"]
            require(cid in r["claims"] and set(c["credit"]) <= authors.keys(), "Check chip link and credit")
            require(set(claims.get(cid, {}).get("credit", [])) <= set(c["credit"]), "Preserve chip credit")
            claims[cid] = c
        require(set(r["claims"]) <= claims.keys(), "Unknown claim")
        for c in edits:
            check_card(c, claims.values())
            norm = lambda t: " ".join(t.split()).casefold()
            require(sum(norm(c["title"]) == norm(x["title"]) for x in claims.values()) == 1, "Resolve duplicate chip title")
            require(set(c.get("inputs", [])) <= claims.keys(), "Unknown chip input")
            pending, seen = list(c.get("inputs", [])), set()
            while pending:
                item = pending.pop()
                require(item != c["id"], "Dependency cycle")
                if item not in seen:
                    seen.add(item)
                    pending.extend(claims.get(item, {}).get("inputs", []))
        after = dict(before)
        for file, data in [("authors.json", authors), ("claims.json",list(claims.values())),
                           ("contributions.json",list(logs.values()))]:
            if json.loads(before[file]) != data:
                after[file] = (json.dumps(data, ensure_ascii=False, indent=2)+"\n").encode()
        require(not slack_entry or "Slack" in r["flags"], "Slack flag required")
        if "Slack" in r["flags"]:
            require("slack.md" in before, "Slack contributions require an existing slack.md")
            notes = before["slack.md"].decode()
            if slack_entry:
                notes = notes.rstrip()+"\n\n"+slack_entry.strip()+"\n"
                after["slack.md"] = notes.encode()
            if r["claims"]:
                linked = [f for f in r.get("files", []) if re.fullmatch(r"notes/[A-Za-z0-9_-]+[.]md", f)
                          and f in r.get("sources", []) and "(../../"+f+")" in notes
                          and (root/f).resolve().parent == root.resolve()/"notes" and (root/f).is_file()]
                require(linked, "Create notes/<slug>.md and link it in slack.md, files and sources")
                text = "\n".join((root/f).read_text() for f in linked)
                require(all(cid in text for cid in r["claims"]), "Include claim IDs in the linked note")
            urls = [u for u in r.get("sources", []) if re.fullmatch(r"https://openphysics\.slack\.com/archives/[A-Z0-9]+/p\d{16}(?:\?.*)?", u)]
            require(urls and all(notes.count(u) == 1 for u in urls), "Include each source permalink once in slack.md")
            if slack_entry:
                require(any(u in slack_entry for u in urls), "Link the Slack entry to its message")
        diff = "".join("".join(difflib.unified_diff(before[f].decode().splitlines(True),
            after[f].decode().splitlines(True), fromfile="a/"+f, tofile="b/"+f)) for f in FILES if f in before)
        require(diff, "No changes")
        require(history(root) == hashes, "Git history changed")
        require(snapshot(folder) == before, "Records or schemas changed during draft")
        token = hashlib.sha256(os.urandom(32)).hexdigest()
        drafts.clear()
        drafts[token] = (before, after, hashes, key)
        return {"draft_id": token, "diff": diff, "commit_trailer": "Contribution-ID: "+key,
                "commit_pending": not (r.get("commits") or any(key in ids for ids in hashes.values()))}

    @server.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=True, openWorldHint=False))
    def apply_contribution(draft_id: str, approved: bool) -> dict[str, Any]:
        """Apply only the latest explicitly approved diff to local files. Never stages, commits or pushes."""
        require(approved and draft_id in drafts, "Review and approve the current draft first")
        before, after, hashes, key = drafts.pop(draft_id)
        written = []
        require(snapshot(folder) == before, "Stale draft, review again")
        lock = folder / ".log-write.lock"
        with lock.open("x"):
            try:
                require(history(root) == hashes and snapshot(folder) == before, "Stale draft, review again")
                for name in FILES:
                    if name in before and before[name] != after[name]:
                        replace(folder/name, after[name])
                        written.append(name)
                reload_records()
            except Exception:
                for name in reversed(written):
                    replace(folder/name, before[name])
                reload_records()
                raise
            finally:
                lock.unlink()
        return {"changed": written, "commit_trailer": "Contribution-ID: "+key, "committed": False}
