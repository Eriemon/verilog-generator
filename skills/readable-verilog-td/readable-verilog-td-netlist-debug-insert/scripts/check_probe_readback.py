"""Compare one probe group's intended wiring with the saved configuration readback."""
import argparse
import json
from pathlib import Path


def check(plan, saved):
    """Match signal names by role and width, depth, domain and device memory budget."""
    issues = []
    if not isinstance(plan["clock"], str) or not plan["clock"].strip():
        raise ValueError("missing acquisition clock")
    if type(plan["depth"]) is not int or plan["depth"] <= 0:
        raise ValueError("depth must be a positive sample count")
    if not plan["capture"]:
        raise ValueError("empty capture list")
    for role in ("capture", "trigger"):
        for name, bits in plan[role].items():
            if not name.strip() or type(bits) is not int or bits <= 0:
                raise ValueError(f"invalid {role} entry: {name}, {bits}")
    if not isinstance(plan["trigger_condition"], str) or not plan["trigger_condition"].strip():
        raise ValueError("missing trigger condition")
    for key in ("clock", "depth", "capture", "trigger", "trigger_condition"):
        if json.dumps(plan[key], sort_keys=True) != json.dumps(saved[key], sort_keys=True):
            issues.append(f"{key}: requested {plan[key]}, read back {saved[key]}")
    needed, available = saved["required_blocks"], saved["free_before_insertion"]
    if not isinstance(saved["memory_type"], str) or not saved["memory_type"].strip():
        raise ValueError("missing storage resource type")
    if any(type(n) is not int or n < 0 for n in (needed, available)) or needed > available:
        issues.append(f"resource budget: requested {needed}, available {available}")
    return issues


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("readback", type=Path)
    args = parser.parse_args()
    try:
        issues = check(json.loads(args.plan.read_bytes()), json.loads(args.readback.read_bytes()))
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as error:
        issues = [str(error)]
    print(json.dumps({"probe_fields_match": not issues, "issues": issues}))
    raise SystemExit(bool(issues))
