"""Check a selected synchronous block-design contract transcribed from the saved native design."""
import argparse
import json
from pathlib import Path


def inspect(design):
    ports, links, ranges = design["ports"], design["connections"], design["windows"]
    if not ports or not links:
        raise ValueError("expected endpoints and connections")
    issues, driven = [], set()
    for name, port in ports.items():
        if (not name or port["direction"] not in ("out","in") or type(port["width"]) is not int
                or port["width"] <= 0 or not port["clock"] or not port["reset"]):
            raise ValueError(f"invalid endpoint: {name}")
    for link in links:
        source, sink = link["source"], link["sink"]
        left, right = ports[source], ports[sink]
        if left["direction"] != "out" or right["direction"] != "in" or sink in driven:
            issues.append(f"invalid driver: {source} -> {sink}")
        driven.add(sink)
        for key in ("width", "clock", "reset"):
            if left[key] != right[key]:
                issues.append(f"{key} mismatch: {source} -> {sink}; describe adapter ports separately")
    for name, port in ports.items():
        if port["direction"] == "in" and name not in driven:
            issues.append(f"unconnected required input: {name}")
    ends = {}
    for win in sorted(ranges, key=lambda w: (w["master"], int(w["base"], 0))):
        master, base, size = win["master"], int(win["base"], 0), int(win["size"], 0)
        if base < 0 or size <= 0 or not master or not win["slave"]:
            raise ValueError("invalid address window")
        if base < ends.get(master, 0):
            issues.append(f"overlap at {master} -> {win['slave']}")
        ends[master] = max(ends.get(master, 0), base + size)
    return {"connections_checked": len(links), "windows_checked": len(ranges), "issues": issues}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("design", type=Path)
    args = cli.parse_args()
    try:
        result = inspect(json.loads(args.design.read_bytes()))
    except (OSError, ValueError, TypeError, KeyError) as error:
        result = {"issues": [str(error)]}
    print(json.dumps(result))
    raise SystemExit(bool(result["issues"]))
