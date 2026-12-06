"""Compare a spare-pin probe plan with the post-layout mapping read back from SmartDebug."""
import argparse
import json
from pathlib import Path


def compare(plan, readback):
    spare = plan["spare_pins"]
    nets = plan["assignments"]
    actual = readback["assignments"]
    if not isinstance(nets, dict) or not nets or not isinstance(actual, dict):
        raise ValueError("expected nonempty requested assignments and an observed mapping")
    if not isinstance(spare, list) or not all(isinstance(pin, str) and pin for pin in spare):
        raise ValueError("invalid spare pin list")
    issues = []
    if readback["stage"] != "post-layout":
        issues.append("expected post-layout mapping")
    for mapping in (nets, actual):
        if any(not isinstance(net, str) or not net or not isinstance(pin, str) or not pin for net, pin in mapping.items()):
            raise ValueError("expected net and package-pin names")
        if len(set(mapping.values())) != len(mapping):
            issues.append("multiple nets assigned to one pin")
        if set(mapping.values()) - set(spare):
            issues.append("mapping contains a pin outside the agreed spare-pin list")
    for net in sorted(nets.keys() | actual.keys()):
        if nets.get(net) != actual.get(net):
            issues.append(f"{net}: planned {nets.get(net)}, read back {actual.get(net)}")
    return issues


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("readback", type=Path)
    args = parser.parse_args()
    try:
        issues = compare(json.loads(args.plan.read_bytes()), json.loads(args.readback.read_bytes()))
    except (OSError, KeyError, TypeError, ValueError) as error:
        issues = [str(error)]
    print(json.dumps({"pins_match": not issues, "issues": issues}))
    raise SystemExit(bool(issues))
