"""Check the requested clock and its intra-clock setup/hold rows in a PDS RTR."""
import argparse
import json
import math
import re
from pathlib import Path


def worst_paths(text, clock):
    """Select detailed paths where both printed clock edges use the requested clock."""
    worst = {}
    for block in re.split(r"(?m)^Startpoint\s*:\s*", text)[1:]:
        first, _, rest = block.partition("\n")
        endpoint = re.search(r"(?m)^Endpoint\s*:\s*(.+)$", rest)
        path_type = re.search(r"(?mi)^Path Type\s*:\s*(max|min)\s+\(([^)]+)\)", rest)
        slack = re.search(r"(?mi)^\s*Slack\s*\([^)]*\)\s+([-+]?\d+(?:\.\d+)?)\s*$", rest)
        if not (endpoint and path_type and slack):
            continue
        edges = re.findall(r"(?m)^\s*Clock\s+(\S+)\s+\((?:rising|falling) edge\)", rest[:slack.start()])
        if edges != [clock, clock]:
            continue
        kind = "setup" if path_type[1].lower() == "max" else "hold"
        corner = path_type[2].strip().lower()
        key = (kind, corner)
        value = float(slack[1])
        if key not in worst or value < worst[key]["slack_ns"]:
            worst[key] = {"check": kind, "corner": corner, "startpoint": first.strip(),
                          "endpoint": endpoint[1].strip(), "slack_ns": value}
    return list(worst.values())


def check(text, clock, expected_period):
    section = None
    corner = None
    rows_active = False
    periods = []
    corners = set()
    rows = []
    issues = []
    violations = []
    if not re.search(r"(?im)^\s*Total real time to report_timing completion\s*:", text):
        issues.append("missing report completion footer")
    for line in text.splitlines():
        line = line.strip()
        header = re.fullmatch(r"(Setup|Hold) Summary\s*\(([^)]+)\):", line, re.I)
        if header:
            section, corner = header[1].lower(), header[2]
            corners.add(corner)
            rows_active = False
        elif line == "Clock Summary:":
            section, rows_active = "clock", False
        elif line.startswith("===="):
            section, rows_active = None, False
        elif section and line.startswith("----"):
            rows_active = True
        elif section and rows_active and line:
            parts = line.split()
            if parts[0] != clock:
                continue
            if section == "clock":
                periods.append(float(parts[1]))
            elif len(parts) >= 2 and parts[1] == clock:
                if len(parts) != 6:
                    issues.append(f"unrecognized {section} row: {line}")
                    continue
                slack, total_slack = map(float, parts[2:4])
                failing, endpoints = map(int, parts[4:])
                if not all(map(math.isfinite, (slack, total_slack))) or not 0 <= failing <= endpoints:
                    raise ValueError(f"invalid summary values: {line}")
                rows.append({"check": section, "corner": corner, "slack_ns": slack,
                             "total_slack_ns": total_slack, "failing": failing, "endpoints": endpoints})
                if slack < 0 or total_slack < 0 or failing:
                    violations.append(f"{corner}: {section}")
    if not math.isfinite(expected_period) or expected_period <= 0:
        raise ValueError("period must be positive and finite")
    if not periods:
        issues.append(f"clock not found: {clock}")
    elif len(periods) > 1:
        issues.append(f"clock has multiple period entries: {clock}: {periods}")
    elif not math.isclose(periods[0], expected_period, abs_tol=0.00005):
        issues.append(f"period mismatch for {clock}: expected {expected_period:g} ns, actual {periods[0]:g} ns")
    covered = {(r["corner"], r["check"]) for r in rows if r["endpoints"] > 0}
    for name in sorted(corners):
        for kind in ("setup", "hold"):
            if (name, kind) not in covered:
                issues.append(f"{name}: no covered {kind} endpoints for {clock}")
    if not corners:
        issues.append("no setup/hold corner summaries found")
    status = "violation" if violations else "insufficient" if issues else "clock_pair_met"
    return {"status": status, "clock": clock, "period_ns": periods, "rows": rows,
            "worst_reported_paths": worst_paths(text, clock), "issues": issues, "violations": violations}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--clock", required=True)
    parser.add_argument("--period", type=float, required=True)
    args = parser.parse_args()
    try:
        result = check(args.report.read_text(encoding="utf-8-sig", errors="replace"), args.clock, args.period)
    except (OSError, ValueError, IndexError) as error:
        result = {"status": "invalid_report", "reason": str(error)}
    print(json.dumps(result))
    raise SystemExit(result["status"] != "clock_pair_met")
