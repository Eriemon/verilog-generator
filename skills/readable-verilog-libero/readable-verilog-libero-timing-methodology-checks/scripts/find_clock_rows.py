"""Find a named clock constraint in separate SmartTime max and min CSV reports."""
import argparse
import csv
import json
from pathlib import Path


def clock_rows(path, name):
    matches = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        for row in reader:
            fields = [field.strip() for field in row]
            if any(pair == (name, "Clock Constraint") for pair in zip(fields, fields[1:])):
                matches.append({"line": reader.line_num, "fields": fields})
    return matches


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("maximum", type=Path)
    parser.add_argument("minimum", type=Path)
    parser.add_argument("--clock", required=True)
    args = parser.parse_args()
    try:
        if args.maximum.samefile(args.minimum):
            raise ValueError("supply separate max and min reports")
        result = {"max_rows": clock_rows(args.maximum, args.clock),
                  "min_rows": clock_rows(args.minimum, args.clock)}
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"> ERR: [SmartTime] {error}\n")
    print(json.dumps(result))
    raise SystemExit(not all(result.values()))
