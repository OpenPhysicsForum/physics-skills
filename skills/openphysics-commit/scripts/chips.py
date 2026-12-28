"""Read staged blobs with a trusted ResearchCircuit checkout. No project writes."""
import json
import os
import shutil
import subprocess
import tempfile
import unicodedata
from pathlib import Path


def git(*args):
    return subprocess.check_output(["git", *args])


def text(s):
    return " ".join(s.split())


def title_key(title):
    return unicodedata.normalize("NFC", text(title)).casefold()


def title_conflicts(records):
    groups = {}
    for chip in records:
        groups.setdefault(title_key(chip["title"]), []).append(chip["id"])
    return [ids for ids in groups.values() if len(ids) > 1]


def candidates(before, after, path, claims):
    # Never use ordinal IDs from two independent extractions as identity.
    remaining = list(before)
    pairs = []
    pending = []
    for new in after:
        old = next((r for r in remaining if text(r["claim"]) == text(new["claim"])), None)
        if old is None:
            pending.append(new)
        else:
            remaining.remove(old)
            pairs.append(("check evidence", old, new))
    for new in pending:
        matches = [r for r in remaining if text(r["title"]) == text(new["title"])]
        if len(matches) == 1 and sum(n["title"] == new["title"] for n in pending) == 1:
            remaining.remove(matches[0])
            pairs.append(("possible revision", matches[0], new))
        else:
            pairs.append(("possible new claim", None, new))
    pairs.extend(("review lost evidence", old, None) for old in remaining)
    for action, old, new in pairs:
        rows = [r for r in (old, new) if r]
        exact = [c["id"] for c in claims if any(text(c["claim"]) == text(r["claim"]) for r in rows)]
        titles = [c["id"] for c in claims if any(title_key(c["title"]) == title_key(r["title"]) for r in rows)]
        yield dict(file=path, proposal=action, before=old, after=new,
                   statementMatches=exact, titleOnly=[i for i in titles if i not in exact])


def extract(rc, python, temp, tree, path, manual=None):
    rev = tree + ":" + path
    blob = subprocess.run(["git", "cat-file", "blob", rev], capture_output=True)
    if blob.returncode:
        raise ValueError("unreadable blob")
    with tempfile.TemporaryDirectory(dir=temp) as folder:
        root = Path(folder)
        source = root / "input"
        source.mkdir()
        (source / Path(path).name).write_bytes(blob.stdout)
        out = root / "draft"
        result = subprocess.run([python, "-B", str(rc), "collection", str(source), "--out", str(out)],
                                cwd=root, capture_output=True, timeout=60)
        # A structural scan can miss scientific content on either side of a diff.
        # Never display raw CLI output or interpret arbitrary failures as empty files.
        if result.returncode and b"No claim candidates. Supply reviewed source readings." in result.stderr:
            if manual is not None:
                manual.append([path, ("HEAD" if tree else "staged") +
                               " has no automatic candidates. Review prose, equations and assumptions directly."])
            return []
        result.check_returncode()
        audit = out / "audit.json"
        if manual is not None and audit.is_file():
            unresolved = json.loads(audit.read_text()).get("unresolved", [])
            if unresolved:
                manual.append([path, ("HEAD" if tree else "staged") +
                               " has unresolved source passages or references. Check the full argument."])
        sources = json.loads((out / "sources.json").read_text())
        return [{k: r[k] for k in ("title", "claim", "source", "original_inputs") if k in r}
                for group in sources.values() for r in group]


def review(claims):
    root = Path(git("rev-parse", "--show-toplevel").decode().strip())
    rc = Path(os.environ.get("RESEARCH_CIRCUIT", root / "ResearchCircuit")).resolve() / "cli.py"
    python = os.environ.get("RC_PYTHON") or shutil.which("python3.11")
    if not python:
        import sys
        python = sys.executable if sys.version_info >= (3, 11) else None
    report = dict(proposals=[], manualReview=[], skippedMoves=[], agentReview="pending")
    changes = git("diff", "--cached", "--name-status", "-z", "-M100%").decode().split("\0")
    fields = iter(changes[:-1])
    with tempfile.TemporaryDirectory() as temp:
        for status in fields:
            path = next(fields)
            if status.startswith("R"):
                report["skippedMoves"].append([path, next(fields)])
                continue
            if path.startswith(("scratch/", "_scratch/", "external/", "maintenance/", "agents/", ".agents/")):
                continue
            if path.startswith(".openphysics/") and path != ".openphysics/research/slack.md":
                continue
            if Path(path).suffix.lower() not in {".md", ".tex", ".txt", ".lean", ".pdf"}:
                report["manualReview"].append([path, "unsupported format"])
                continue
            if not rc.is_file() or not python:
                report["manualReview"].append([path, "set RESEARCH_CIRCUIT and RC_PYTHON (3.11+)"])
                continue
            if status not in ("A", "D", "M"):
                report["manualReview"].append([path, "check Git status " + status])
                continue
            try:
                old = [] if status == "A" else extract(rc, python, temp, "HEAD", path, report["manualReview"])
                new = [] if status == "D" else extract(rc, python, temp, "", path, report["manualReview"])
                report["proposals"].extend(candidates(old, new, path, claims))
                if ((not new and status != "D") or (not old and status != "A")) and not any(
                        item[0] == path for item in report["manualReview"]):
                    report["manualReview"].append([path, "no statements recovered on one side"])
            except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
                report["manualReview"].append([path, type(error).__name__ + " during extraction"])
    report["titleConflicts"] = title_conflicts(claims)
    groups = {}
    for i, item in enumerate(report["proposals"]):
        if item["after"]:
            for field in ("title", "claim"):
                value = item["after"][field]
                key = title_key(value) if field == "title" else text(value)
                groups.setdefault((field, key), []).append(i)
    report["compareTogether"] = [dict(match=field, proposals=indices)
                                 for (field, _), indices in groups.items() if len(indices) > 1]
    return report
