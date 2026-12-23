"""Read staged project records and verify the new commit's link."""
import argparse
import json
import subprocess
from datetime import datetime, timedelta

PREFIX = ".openphysics/research/"
WINDOW = timedelta(hours=3)
FLAGS = {"Paper", "Notes", "Lean", "Slack"}


def git(*args):
    return subprocess.check_output(["git", *args], text=True)


def read(name, tree=""):
    return json.loads(git("show", tree + ":" + PREFIX + name + ".json"))


def timestamp(value):
    time = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if time.tzinfo is None or "T" not in value:
        raise ValueError("Provide an ISO timestamp with timezone")
    return time


def require(ok, message):
    if not ok:
        raise ValueError(message)


def run(args):
    tree = "HEAD" if args.action == "verify" else ""
    rows = read("contributions", tree)
    entries = {r["id"]: r for r in rows}
    require(len(entries) == len(rows), "Duplicate contribution ID")
    if args.action == "suggest":
        moment = timestamp(args.at)
        require(args.author in read("authors"), "Confirm the credited author in authors.json")
        own = sorted((r for r in rows if args.author in r["authors"]),
                     key=lambda r: timestamp(r["at"]), reverse=True)
        close = [r for r in own if abs(moment - timestamp(r["at"])) < WINDOW]
        prior = next((r for r in own if timestamp(r["at"]) <= moment), None)
        action = "new" if not close else "update"
        if len(close) > 1 or any(len(r["authors"]) > 1 for r in close):
            action = "review grouping"
        changes = git("diff", "--cached", "--name-status", "--find-renames=100%")
        from chips import review
        print(json.dumps(dict(action=action, nearby=close, prior=prior, staged=changes.splitlines(),
                              chipReview=review(read("claims"))), indent=2))
        return
    key = args.id
    require(key in entries, "No matching contribution")
    row = entries[key]
    require(len(row["authors"]) == 1 and row["authors"][0] in read("authors", tree), "Check author")
    require(all(row[f].strip() for f in ("title", "summary")), "Missing physics title or description")
    records = read("claims", tree)
    claims = {c["id"] for c in records}
    require(len(claims) == len(records), "Duplicate claim ID")
    previous = subprocess.run(["git", "show", ("HEAD^" if tree else "HEAD") + ":" + PREFIX + "claims.json"],
                              capture_output=True, text=True)
    prior = {c["id"]: c for c in json.loads(previous.stdout)} if previous.returncode == 0 else {}
    from claim_quality import check_card
    from chips import title_conflicts, title_key
    renamed = {c["id"] for c in records if c["id"] not in prior or
               title_key(prior[c["id"]]["title"]) != title_key(c["title"])}
    for ids in title_conflicts(records):
        require(not renamed.intersection(ids),
                "Title conflict between " + ", ".join(ids) +
                ". Keep the existing ID for a correction or distinguish the scope of separate claims.")
    for chip in records:
        if prior.get(chip["id"]) == chip:
            continue
        check_card(chip, records)
        require(chip["id"] in row["claims"], "Link the changed chip " + chip["id"])
        require(chip["title"].strip() and chip["claim"].strip(), "Missing chip statement")
        require(chip["status"] in {"open","proposed","conditional","reported","checked","proved","disputed","refuted"}, "Unknown status")
        require(chip["credit"] and set(chip["credit"]) <= set(read("authors",tree)), "Check chip credit")
        added = set(chip.get("inputs", [])) - set(prior.get(chip["id"], {}).get("inputs", []))
        require(added <= claims - {chip["id"]}, "Unknown or circular chip input")
    require(row["claims"] and set(row["claims"]) <= claims, "Missing or unknown claim")
    require(row.get("flags") and set(row["flags"]) <= FLAGS, "Check contribution flags")
    if "Slack" in row["flags"]:
        notes = git("show", tree + ":" + PREFIX + "slack.md")
        require(any(".slack.com/archives/" in url and url in notes for url in row.get("sources", [])),
                "Missing Slack permalink in slack.md")
    moment = timestamp(row["at"])
    for other in rows:
        if other["id"] == key:
            continue
        if row["authors"][0] in other["authors"]:
            require(abs(timestamp(other["at"]) - moment) >= WINDOW, "Review nearby entry " + other["id"])
        require(not set(row.get("commits", [])) & set(other.get("commits", [])),
                "Commit already assigned to " + other["id"])
    if tree:
        sha = git("rev-parse", "HEAD").strip()
        trailers = git("log", "-1", "--format=%(trailers:key=Contribution-ID,valueonly)").split()
        require(trailers == [key], "Expected exactly one matching Contribution-ID trailer")
        print(sha, key)
    else:
        prev = subprocess.run(["git", "show", "HEAD:" + PREFIX + "contributions.json"],
                              capture_output=True, text=True)
        if prev.returncode == 0:
            old = {r["id"]: r for r in json.loads(prev.stdout)}
            changed = {k for k in old.keys() | entries.keys() if old.get(k) != entries.get(k)}
            require(changed <= {key}, "Split edits to other contribution records")
            if key in old:
                require(row["authors"] == old[key]["authors"], "Credit changed")
                require(moment >= timestamp(old[key]["at"]), "Contribution time went backwards")
        print("Contribution-ID: " + key)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="action", required=True)
    suggest = commands.add_parser("suggest")
    suggest.add_argument("author")
    suggest.add_argument("at")
    for operation in ("check", "verify"):
        commands.add_parser(operation).add_argument("id")
    try:
        run(parser.parse_args())
    except (KeyError, ValueError, TypeError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error))
