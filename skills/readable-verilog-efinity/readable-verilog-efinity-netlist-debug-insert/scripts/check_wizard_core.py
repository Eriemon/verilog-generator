"""Check saved Efinity debug core metadata; this does not run implementation or acquisition."""
import argparse
import json
from pathlib import Path


def check(profile, core_name, depth, requested):
    cores = [core for core in profile["debug_cores"] if core["name"] == core_name]
    if len(cores) != 1:
        raise ValueError(f"expected one saved core named {core_name}, found {len(cores)}")
    core = cores[0]
    observed = {}
    for probe in core["probes"]:
        name, width = probe["name"], probe["width"]
        if not name or name in observed or type(width) is not int or width <= 0:
            raise ValueError(f"invalid or duplicate probe: {name}")
        observed[name] = width
    issues = []
    if core["type"] != "la" or core["auto_inserted"] is not True:
        issues.append("selected core is not marked as an auto-inserted logic analyzer")
    if type(core["data_depth"]) is not int or core["data_depth"] != depth:
        issues.append(f"saved depth is {core['data_depth']}, expected {depth}")
    for name in sorted(requested.keys() | observed.keys()):
        if requested.get(name) != observed.get(name):
            issues.append(f"{name}: expected {requested.get(name)}, saved {observed.get(name)}")
    return {"core": core_name, "depth": core["data_depth"], "probes": observed, "issues": issues}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("profile", type=Path)
    cli.add_argument("--core", required=True)
    cli.add_argument("--depth", type=int, required=True)
    cli.add_argument("--probe", action="append", required=True, metavar="NAME=WIDTH")
    args = cli.parse_args()
    try:
        requested = {}
        for spec in args.probe:
            name, sep, width = spec.rpartition("=")
            if not sep or not name or name in requested or int(width) <= 0:
                raise ValueError(f"invalid or duplicate request: {spec}")
            requested[name] = int(width)
        if args.depth <= 0:
            raise ValueError("expected positive capture depth")
        result = check(json.loads(args.profile.read_bytes()), args.core, args.depth, requested)
    except (OSError, ValueError, KeyError, TypeError) as error:
        result = {"issues": [str(error)]}
    print(json.dumps(result))
    raise SystemExit(bool(result["issues"]))
