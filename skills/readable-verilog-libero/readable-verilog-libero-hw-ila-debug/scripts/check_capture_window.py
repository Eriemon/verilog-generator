"""Check a single synchronous capture window, using sample indices and an explicit trigger condition."""
import argparse
import csv
import json
from pathlib import Path


def check(path, signal, index, expected, before, after, edge):
    if min(index, before, after, expected) < 0:
        raise ValueError("indices, window sizes and expected value must be nonnegative")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        fields = reader.fieldnames or []
        if len(set(fields)) != len(fields) or signal == "sample" or not {"sample", signal} <= set(fields):
            raise ValueError("missing or ambiguous sample/signal column")
        values = {}
        previous = None
        for row in reader:
            position = int(row["sample"])
            if position < 0 or (previous is not None and position != previous + 1):
                raise ValueError("expected contiguous samples from one capture window")
            previous = position
            values[position] = row[signal].strip()
    if index not in values or index - before not in values or index + after not in values:
        raise ValueError("requested trigger window is missing or truncated")
    actual = int(values[index], 0)
    issues = []
    if actual != expected:
        issues.append(f"trigger sample: expected {expected}, observed {actual}")
    if edge:
        if expected not in (0, 1) or index - 1 not in values:
            raise ValueError("an edge needs one-bit data and a previous sample")
        if int(values[index - 1], 0) != 1 - expected:
            issues.append("previous sample does not establish the requested edge")
    return {"trigger_sample": index, "observed": actual, "samples": len(values), "issues": issues}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("capture", type=Path)
    cli.add_argument("--signal", required=True)
    cli.add_argument("--index", type=int, required=True)
    cli.add_argument("--value", type=int, required=True)
    cli.add_argument("--before", type=int, required=True)
    cli.add_argument("--after", type=int, required=True)
    cli.add_argument("--edge", action="store_true")
    args = cli.parse_args()
    try:
        result = check(args.capture, args.signal, args.index, args.value, args.before, args.after, args.edge)
    except (OSError, ValueError, TypeError, AttributeError, csv.Error) as error:
        result = {"issues": [str(error)]}
    print(json.dumps(result))
    raise SystemExit(bool(result["issues"]))
