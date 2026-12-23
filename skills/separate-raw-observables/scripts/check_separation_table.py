"""Check that an Observable-Model Separation Table in JSON is complete and consistent.

The checker validates structure only: layers, links between quantities, recorded
assumptions, flags, and the verdict. It does not judge the physics.
"""

import argparse
import json
from pathlib import Path

LAYERS = ("raw", "reduction", "interpreted")
STATED = ("yes", "no", "partial", "n.a.")
FLAGS = ("circularity", "unstated-prior", "prior-sensitivity")
VERDICTS = ("raw-observable", "model-dependent", "inconclusive")


def load(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except OSError as error:
        raise ValueError(f"cannot read {path}: {error.strerror}") from error
    except json.JSONDecodeError as error:
        raise ValueError(f"{path} is not valid JSON: {error}") from error


def nonempty(value):
    return isinstance(value, str) and value.strip() != ""


def check(table):
    errors, warnings = [], []
    if not isinstance(table, dict):
        return {"status": "invalid", "errors": ["table must be a JSON object"], "warnings": []}

    for field in ("claim", "source"):
        if not nonempty(table.get(field)):
            errors.append(f"missing or empty '{field}'")

    quantities = table.get("quantities")
    if not isinstance(quantities, list) or not quantities:
        errors.append("'quantities' must be a nonempty list")
        quantities = []

    by_id = {}
    for index, item in enumerate(quantities):
        where = f"quantities[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{where} must be an object")
            continue
        qid = item.get("id")
        if not nonempty(qid):
            errors.append(f"{where} has no 'id'")
            continue
        where = qid
        duplicate = qid in by_id
        if duplicate:
            errors.append(f"{qid}: duplicate id; keeping the first definition")
        else:
            by_id[qid] = item
        if not nonempty(item.get("quantity")):
            errors.append(f"{where}: missing 'quantity'")
        layer = item.get("layer")
        if layer not in LAYERS:
            errors.append(f"{where}: 'layer' must be one of {', '.join(LAYERS)}, got {layer!r}")
        assumptions = item.get("assumptions", [])
        if not isinstance(assumptions, list) or not all(nonempty(a) for a in assumptions):
            errors.append(f"{where}: 'assumptions' must be a list of nonempty strings")
            assumptions = []
        if layer == "interpreted" and not assumptions:
            errors.append(f"{where}: an interpreted quantity must list at least one assumption")
        stated = item.get("stated_in_source", "n.a.")
        if stated not in STATED:
            errors.append(f"{where}: 'stated_in_source' must be one of {', '.join(STATED)}")
        flags = item.get("flags", [])
        if not isinstance(flags, list) or any(flag not in FLAGS for flag in flags):
            errors.append(f"{where}: 'flags' must be a list drawn from {', '.join(FLAGS)}")
            flags = []
        if "unstated-prior" in flags and stated not in ("no", "partial"):
            warnings.append(f"{where}: flagged 'unstated-prior' but 'stated_in_source' is not 'no' or 'partial'")
        if assumptions and stated == "n.a.":
            warnings.append(f"{where}: lists assumptions but 'stated_in_source' is 'n.a.' or omitted; say whether the source states them")
        if layer == "raw" and assumptions:
            warnings.append(f"{where}: a raw observable lists assumptions; check whether it belongs to reduction")

    # Links and ordering of layers.
    for qid, item in by_id.items():
        inputs = item.get("obtained_from", [])
        if not isinstance(inputs, list):
            errors.append(f"{qid}: 'obtained_from' must be a list of ids")
            continue
        layer = item.get("layer")
        if layer in ("reduction", "interpreted") and not inputs:
            warnings.append(f"{qid}: {layer} quantity lists no inputs in 'obtained_from'")
        for parent in inputs:
            if not isinstance(parent, str):
                errors.append(f"{qid}: 'obtained_from' entries must be id strings, got {parent!r}")
            elif parent not in by_id:
                errors.append(f"{qid}: 'obtained_from' refers to unknown id {parent!r}")
            elif parent == qid:
                errors.append(f"{qid}: cannot be obtained from itself")
            elif layer == "raw" and by_id[parent].get("layer") in ("reduction", "interpreted"):
                warnings.append(f"{qid}: raw observable obtained from {parent} ({by_id[parent].get('layer')})")
            elif layer == "reduction" and by_id[parent].get("layer") == "interpreted":
                warnings.append(f"{qid}: reduction obtained from interpreted quantity {parent}; check the layers")

    # Cycles.
    state = {}

    def valid_parents(qid):
        parents = by_id[qid].get("obtained_from", [])
        if not isinstance(parents, list):
            return []
        return [p for p in parents if isinstance(p, str) and p in by_id and p != qid]

    for start_id, item in by_id.items():
        if start_id in state or not isinstance(item.get("obtained_from", []), list):
            continue
        state[start_id] = "open"
        trail = [start_id]
        stack = [(start_id, iter(valid_parents(start_id)))]
        while stack:
            qid, it = stack[-1]
            parent = next(it, None)
            if parent is None:
                state[qid] = "done"
                stack.pop()
                trail.pop()
                continue
            if state.get(parent) == "open":
                errors.append("cycle in 'obtained_from': " + " -> ".join(trail + [parent]))
            elif parent not in state:
                state[parent] = "open"
                trail.append(parent)
                stack.append((parent, iter(valid_parents(parent))))

    def ancestors(qid):
        seen = set()
        work = [qid]
        while work:
            cur = work.pop()
            for parent in valid_parents(cur):
                if parent not in seen:
                    seen.add(parent)
                    work.append(parent)
        return seen

    verdict = table.get("verdict")
    level = None
    if not isinstance(verdict, dict):
        errors.append("missing 'verdict' object with 'level' and 'basis'")
    else:
        level = verdict.get("level")
        if level not in VERDICTS:
            errors.append(f"'verdict.level' must be one of {', '.join(VERDICTS)}, got {level!r}")
        if not nonempty(verdict.get("basis")):
            errors.append("missing or empty 'verdict.basis'")
        raw_depends = verdict.get("depends_on", [])
        depends = []
        if not isinstance(raw_depends, list):
            errors.append("'verdict.depends_on' must be a list of ids from 'quantities'")
        else:
            for d in raw_depends:
                if not isinstance(d, str):
                    errors.append(f"'verdict.depends_on' entries must be id strings, got {d!r}")
                elif d not in by_id:
                    errors.append(f"'verdict.depends_on' refers to unknown id {d!r}")
                else:
                    depends.append(d)
        given = bool(depends)
        if not given and level in ("raw-observable", "model-dependent"):
            warnings.append(f"verdict is '{level}' but 'verdict.depends_on' is missing or empty; checking every quantity instead")
        reach = set(depends) if given else set(by_id)
        for d in list(reach):
            reach |= ancestors(d)
        scope = "depends on" if given else "the table contains"

        def flags_of(q):
            flags = by_id[q].get("flags", [])
            return flags if isinstance(flags, list) else []

        def assumptions_of(q):
            assumptions = by_id[q].get("assumptions", [])
            return assumptions if isinstance(assumptions, list) else []

        if level == "raw-observable":
            modelled = sorted(q for q in reach if by_id[q].get("layer") == "interpreted")
            if modelled:
                warnings.append(f"verdict is 'raw-observable' but {scope} interpreted quantities: " + ", ".join(modelled))
            reduced = sorted(
                q for q in reach
                if by_id[q].get("layer") == "reduction"
                and (assumptions_of(q) or "prior-sensitivity" in flags_of(q))
            )
            if reduced:
                warnings.append(
                    f"verdict is 'raw-observable' but {scope} reduction quantities with assumptions or 'prior-sensitivity': "
                    + ", ".join(reduced)
                )
            flagged = sorted(q for q in reach if "circularity" in flags_of(q))
            if flagged:
                warnings.append(f"verdict is 'raw-observable' but circularity is flagged on: " + ", ".join(flagged))
        if level == "model-dependent":
            has_model_step = any(
                by_id[q].get("layer") == "interpreted"
                or (
                    by_id[q].get("layer") == "reduction"
                    and (assumptions_of(q) or "prior-sensitivity" in flags_of(q))
                )
                for q in reach
            )
            if not has_model_step:
                warnings.append(
                    "verdict is 'model-dependent' but no quantity it depends on is 'interpreted' or a 'reduction' with assumptions or 'prior-sensitivity'"
                    if given
                    else "verdict is 'model-dependent' but no quantity in the table is 'interpreted' or a 'reduction' with assumptions or 'prior-sensitivity'"
                )

    counts = {layer: sum(1 for i in by_id.values() if i.get("layer") == layer) for layer in LAYERS}
    return {
        "status": "invalid" if errors else ("complete-with-warnings" if warnings else "complete"),
        "quantities_by_layer": counts,
        "verdict": level,
        "errors": errors,
        "warnings": warnings,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    check_cmd = commands.add_parser("check", help="Check one separation table given as JSON")
    check_cmd.add_argument("table", help="Path to the table JSON file")
    check_cmd.add_argument("--strict", action="store_true", help="Treat warnings as failure")
    args = parser.parse_args()
    try:
        result = check(load(args.table))
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))
    if result["errors"] or (args.strict and result["warnings"]):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
