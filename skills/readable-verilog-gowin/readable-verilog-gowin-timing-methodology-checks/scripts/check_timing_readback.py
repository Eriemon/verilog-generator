"""Compare a single-clock specification with values transcribed from a routed STA report."""
import argparse
import json
import math
from pathlib import Path


def number(value):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(f"missing or non-finite timing value: {value!r}")
    return value


def check(clock, report):
    """Check the named clock, both delay checks and whole-design coverage counts."""
    issues = []
    if report["stage"] != "post-route":
        issues.append("expected post-route timing")
    clocks = report["clocks"]
    if len(clocks) != 1 or clocks[0]["name"] != clock["name"]:
        raise ValueError("this single-clock check requires exactly the specified clock")
    row = clocks[0]
    period = number(clock["period_ns"])
    if period <= 0 or not math.isclose(number(row["period_ns"]), period, rel_tol=1e-9):
        issues.append("reported period differs from specification")
    for key in ("setup_slack_ns", "hold_slack_ns"):
        if number(row[key]) < 0:
            issues.append(f"{key} = {row[key]}")
    for key in ("unconstrained_endpoints", "ignored_constraints"):
        if type(report[key]) is not int or report[key] != 0:
            issues.append(f"{key} = {report[key]}")
    return issues


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    try:
        report = json.loads(args.report.read_bytes())
        issues = check(json.loads(args.spec.read_bytes())["clock"], report)
    except (OSError, ValueError, TypeError, KeyError, IndexError) as error:
        issues = [str(error)]
    print(json.dumps({"timing_fields_match": not issues, "issues": issues}))
    raise SystemExit(bool(issues))
