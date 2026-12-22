"""Check a fresh handoff snapshot for an idle, stale or off-topic team."""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def instant(value):
    if not isinstance(value, str):
        raise ValueError("expected ISO timestamp with time zone")
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.utcoffset() is None:
        raise ValueError("time zone required")
    return dt


def assess(snapshot, now):
    if not isinstance(snapshot, dict):
        raise ValueError("expected snapshot object")
    for key in ("goal_id", "objective", "decision", "next_test"):
        if not isinstance(snapshot.get(key), str) or not snapshot[key].strip():
            raise ValueError("missing " + key)
    if snapshot.get("goal_state") != "active":
        return "hold", "Reconcile live goal before dispatch"
    if snapshot.get("stop_at") is not None and now >= instant(snapshot["stop_at"]):
        return "stop", "Retire owned jobs and verify the checkpoint"
    if not instant(snapshot.get("observed_at")) <= now < instant(snapshot.get("recheck_at")):
        return "refresh", "Recheck live goal, handles and deadlines"
    jobs = snapshot.get("jobs")
    if not isinstance(jobs, list):
        raise ValueError("jobs must be a list")
    seen = set()
    active = []
    unknown = []
    for job in jobs:
        if not isinstance(job, dict):
            raise ValueError("invalid job")
        uid = job.get("handle")
        if not isinstance(uid, str) or not uid.strip() or uid.strip() in seen:
            raise ValueError("missing or duplicate handle")
        seen.add(uid.strip())
        state = job.get("state")
        evidence = job.get("evidence")
        if state == "running" and isinstance(evidence, str) and evidence.strip():
            active.append(job)
        elif state not in ("finished", "stopped", "idle"):
            unknown.append(uid)
    if unknown:
        return "reconcile", "Recheck and reserve uncertain handles " + ", ".join(unknown)
    if not active:
        return "idle", "Dispatch ready work or record and resolve the constraint"
    if not any(job.get("decision") == snapshot["decision"] for job in active):
        return "refocus", "No active job addresses the current decision"
    return "active", f"{len(active)} workers reported active. Verify evidence separately"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    args = parser.parse_args()
    try:
        state, note = assess(json.loads(args.snapshot.read_text(encoding="utf-8")),
                             datetime.now(timezone.utc))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(state, note, sep=" - ")
    sys.exit(int(state != "active"))
