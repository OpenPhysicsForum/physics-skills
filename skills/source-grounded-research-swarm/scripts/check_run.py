"""Check the coordinator's recorded evidence before reporting completion."""
import argparse
import json
import sys
from pathlib import Path

def gaps(board):
    if not isinstance(board, dict):
        return ["expected a JSON object"]
    errors = []
    for key in ("integration", "verification"):
        if not strval(board.get(key)):
            errors.append("missing " + key + " evidence")
    people = set()
    if "coordinator" in board:
        if not strval(board["coordinator"]):
            errors.append("invalid coordinator")
        else:
            people.add(board["coordinator"].strip())
    for group in ("workers", "tasks"):
        rows = board.get(group)
        if not isinstance(rows, list) or not rows:
            errors.append("missing " + group)
            continue
        seen = set()
        for i, row in enumerate(rows):
            label = f"{group}[{i}]"
            if not isinstance(row, dict):
                errors.append(label + " must be an object")
                continue
            uid = row.get("id")
            if not strval(uid) or uid in seen:
                errors.append(label + " missing or duplicate id")
            else:
                seen.add(uid)
            if not strval(row.get("evidence")):
                errors.append(label + " missing evidence")
            if group == "workers":
                if strval(uid):
                    people.add(uid.strip())
                if row.get("state") not in ("stopped", "finished"):
                    errors.append(label + " shutdown unconfirmed")
            else:
                if row.get("state") == "superseded":
                    if row.get("required") is not False or not strval(row.get("reason")):
                        errors.append(label + " cannot retire required or unexplained work")
                    continue
                if "coordinator" in board:
                    for role in ("author", "reviewer"):
                        if strval(row.get(role)) and row[role].strip() not in people:
                            errors.append(label + " unknown " + role)
                if row.get("state") != "accepted":
                    errors.append(label + " incomplete")
                if not all(strval(row.get(k)) for k in ("author","reviewer","revision")) or row["author"].strip() == row["reviewer"].strip():
                    errors.append(label + " needs revision and independent review")
                if row.get("open_objections") != []:
                    errors.append(label + " objections unresolved or missing")
    tasks = board.get("tasks")
    if isinstance(tasks, list) and not any(isinstance(t, dict) and
            t.get("state") == "accepted" and t.get("required") is not False for t in tasks):
        errors.append("no accepted required task")
    return errors

def strval(value):
    return isinstance(value, str) and bool(value.strip())

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    args = parser.parse_args()
    try:
        issues = gaps(json.loads(args.board.read_text(encoding="utf-8")))
    except (OSError,ValueError) as exc:
        parser.error(str(exc))
    print("\n".join(issues) if issues else "Recorded completion checks passed.")
    sys.exit(bool(issues))
