"""Check the nonzero separated-point tail missed by a finite local bubble expansion."""

import argparse
import json
from fractions import Fraction
from pathlib import Path

CLAIM = "A finite local large-mass expansion of the 3D Euclidean scalar bubble reproduces the exact kernel at separated points."
WITNESS_MR = "4"


def ratio(text):
    try:
        return Fraction(text)
    except (ValueError, ZeroDivisionError) as error:
        raise ValueError(f"expected a finite rational separation, got {text!r}") from error


def probe(mr_text, min_mr_text=None):
    mr = ratio(mr_text)
    minimum = ratio(min_mr_text) if min_mr_text is not None else None
    if minimum is not None and minimum < 0:
        raise ValueError("minimum mr must be nonnegative")
    result = {
        "claim": CLAIM,
        "conventions": "3D Euclidean, heavy scalar mass m > 0, separation r > 0",
        "domain": {"mr_gt": "0", "mr_min_inclusive": str(minimum) if minimum is not None else None},
        "mr": str(mr),
    }
    if mr <= 0 or (minimum is not None and mr < minimum):
        return dict(result, status="out-of-scope", reason="Candidate is outside the stated separation domain.")

    # The scaled exact kernel is exp(-2mr) > 0, even if a float would underflow.
    # The local polynomial transforms into delta derivatives supported only at r=0.
    return dict(
        result,
        status="counterexample",
        scaling="16π²r² times the separated-point kernel",
        exact_exponent=str(-2 * mr),
        exact_sign="positive",
        finite_local_value="0",
    )


def witness_memo(result):
    return (
        "# Counterexample: a non-local tail missed by the local expansion\n\n"
        f"**Claim:** {result['claim']}\n\n"
        "**Domain:** Three Euclidean dimensions, mass $m>0$, and separation $r>0$.\n\n"
        f"**Witness:** At $mr={result['mr']}$, the scaled kernel $16\\pi^2r^2K(r)$ is exactly "
        f"$e^{{{result['exact_exponent']}}}>0$. A finite polynomial in $p^2$ transforms into "
        f"delta functions and their derivatives, giving ${result['finite_local_value']}$ at $r>0$.\n\n"
        "The non-local response is exponentially suppressed at large $mr$, not absent. "
        "This does not refute the small-momentum expansion in its intended regime.\n\n"
        f"From the skill directory: `python3 scripts/bubble_probe.py check --mr={result['mr']}`. "
        "See the [JSON witness](witness.json).\n"
    )


def demo(directory):
    result = probe(WITNESS_MR)
    directory.mkdir()
    (directory / "witness.md").write_text(witness_memo(result), encoding="utf-8")
    (directory / "witness.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="Check one candidate, without writing files")
    check.add_argument("--mr", required=True, help="Candidate dimensionless separation, such as 4 or 7/2")
    check.add_argument("--min-mr", help="Optional inclusive lower bound in the declared domain")
    generate = commands.add_parser("demo", help="Write the bundled witness as Markdown and JSON")
    generate.add_argument("--out", type=Path, required=True, help="New output directory; parent must exist")
    args = parser.parse_args()
    try:
        result = probe(args.mr, args.min_mr) if args.command == "check" else demo(args.out)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(json.dumps(result))


if __name__ == "__main__":
    main()
