"""Check an authorized probe transaction transcribed from one hardware session. No device access."""
import argparse
import json
from pathlib import Path


def check(plan, capture):
    for key in ("build", "device", "unit", "probe", "width", "feedback_probe"):
        if plan[key] != capture[key]:
            raise ValueError(f"identity mismatch: {key}")
    if not all(isinstance(plan[k], str) and plan[k].strip() for k in ("build","device","unit","probe","feedback_probe")):
        raise ValueError("missing probe identity")
    if plan["feedback_probe"] == plan["probe"]:
        raise ValueError("use a separate design-side observation for feedback")
    width = plan["width"]
    if type(width) is not int or width < 1 or type(capture["width"]) is not int:
        raise ValueError("invalid width")
    for key in ("baseline", "requested", "register_readback", "restored"):
        value = capture[key]
        if type(value) is not int or value < 0 or value.bit_length() > width:
            raise ValueError(f"invalid {key} for probe width")
    wanted = plan["requested"]
    if type(wanted) is not int or capture["baseline"] == wanted:
        raise ValueError("need a distinct requested value for a demonstrated transition")
    issues = []
    if capture["requested"] != wanted or capture["register_readback"] != wanted:
        issues.append("saved write intention or register readback differs")
    if type(plan["expected_feedback"]) is not int or type(capture["feedback"]) is not int:
        raise ValueError("expected integer probe feedback from the design")
    if capture["feedback"] != plan["expected_feedback"]:
        issues.append("design-side feedback did not reach its expected state")
    if capture["restored"] != capture["baseline"]:
        issues.append("original value was not observed after restoration")
    return {"probe": plan["probe"], "checked": ["identity","width","readback","feedback","restore"], "issues": issues}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("plan", type=Path)
    cli.add_argument("observations", type=Path)
    args = cli.parse_args()
    try:
        result = check(json.loads(args.plan.read_bytes()), json.loads(args.observations.read_bytes()))
    except (OSError, ValueError, KeyError, TypeError) as error:
        result = {"issues": [str(error)]}
    print(json.dumps(result))
    raise SystemExit(bool(result["issues"]))
