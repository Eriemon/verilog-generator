"""Summarize reviewed RTL lint findings from one completed native run; waivers are finding-specific."""
import argparse
import json
from pathlib import Path


def inspect(report):
    if report["completed"] is not True or not report["top"] or not report["ruleset"]:
        raise ValueError("missing completed scan, top or active rule set")
    if not isinstance(report["reviewed_sources"],list) or not report["reviewed_sources"]:
        raise ValueError("no source coverage")
    findings, issues, waived = report["findings"], [], []
    if not isinstance(findings, list):
        raise ValueError("missing finding list")
    for finding in findings:
        rule, source, line = finding["rule"], finding["file"], finding["line"]
        if not rule or source not in report["reviewed_sources"] or type(line) is not int or line < 1:
            raise ValueError("finding lacks rule or reviewed source location")
        identity = f"{rule} {source}:{line}"
        if finding.get("waiver"):
            waiver = finding["waiver"]
            if not all(isinstance(waiver.get(k),str) and waiver[k].strip() for k in ("owner","reason")):
                raise ValueError(f"incomplete waiver: {identity}")
            waived.append(identity)
        elif finding["severity"] in ("error","warning"):
            issues.append(identity)
        elif finding["severity"] != "info":
            raise ValueError(f"unknown severity: {identity}")
    return {"top": report["top"], "open": issues, "waived": waived}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("report", type=Path)
    args = cli.parse_args()
    try:
        result = inspect(json.loads(args.report.read_bytes()))
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        result = {"open": [str(error)]}
    print(json.dumps(result))
    raise SystemExit(bool(result["open"]))
