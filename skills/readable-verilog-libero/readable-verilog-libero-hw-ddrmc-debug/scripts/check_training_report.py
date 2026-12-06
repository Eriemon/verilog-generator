"""Check coverage of the requested memory-training stages for one controller/run."""
import argparse
import json
from pathlib import Path


def check(plan, report):
    if not all(isinstance(plan[k], str) and plan[k].strip() and plan[k] == report[k]
               for k in ("controller","build","memory")):
        raise ValueError("controller, build or memory identity does not match")
    required = [(r["scope"], r["stage"]) for r in plan["required"]]
    if not required or len(set(required)) != len(required):
        raise ValueError("empty or duplicate requested training checks")
    saved = {}
    for row in report["results"]:
        key = (row["scope"], row["stage"])
        if key in saved:
            raise ValueError(f"multiple observations of {key}; select one training attempt")
        saved[key] = row["status"]
    missing = [k for k in required if k not in saved or saved[k] not in ("passed", "failed")]
    failed = [k for k, v in saved.items() if v == "failed"]
    if report["reset_released"] is not True or report["reference_locked"] is not True:
        raise ValueError("reset or reference-clock precondition not established")
    status = "training_failed" if failed else "incomplete" if missing else "requested_stages_passed"
    return {"status": status, "failed": failed, "missing": missing, "checked": len(required)}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("plan", type=Path)
    cli.add_argument("report", type=Path)
    args = cli.parse_args()
    try:
        result = check(json.loads(args.plan.read_bytes()), json.loads(args.report.read_bytes()))
    except (OSError, ValueError, TypeError, KeyError) as error:
        result = {"status": "incomplete", "reason": str(error)}
    print(json.dumps(result))
    raise SystemExit(result["status"] != "requested_stages_passed")
