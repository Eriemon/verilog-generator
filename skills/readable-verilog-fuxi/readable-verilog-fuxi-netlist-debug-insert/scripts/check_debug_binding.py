"""Compare the requested LA configuration with the saved Fuxi Debug Insert readback."""
import argparse
import json
from pathlib import Path


def inspect(plan, saved):
    fields = ("top", "core", "clock", "depth", "data_bits", "trigger_bits")
    if not all(isinstance(plan[k], str) and plan[k].strip() for k in fields[:3]):
        raise ValueError("missing top, core or clock")
    if type(plan["depth"]) is not int or plan["depth"] <= 0:
        raise ValueError("invalid depth")
    for key in ("data_bits", "trigger_bits"):
        bits = plan[key]
        if not isinstance(bits, list) or not bits or not all(isinstance(b, str) and b for b in bits) or len(set(bits)) != len(bits):
            raise ValueError(f"invalid ordered bit map: {key}")
    issues = [f"{k} differs" for k in fields if json.dumps(plan[k]) != json.dumps(saved[k])]
    if saved["dxc_enabled"] is not True or saved["manual_debugware"] is not False:
        issues.append("expected one enabled DXC insertion flow without a manual Debugware instance")
    return {"issues": issues}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("plan", type=Path)
    cli.add_argument("readback", type=Path)
    args = cli.parse_args()
    try:
        result = inspect(json.loads(args.plan.read_bytes()), json.loads(args.readback.read_bytes()))
    except (OSError, ValueError, TypeError, KeyError) as error:
        result = {"issues": [str(error)]}
    print(json.dumps(result))
    raise SystemExit(bool(result["issues"]))
