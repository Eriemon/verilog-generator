"""Read a saved ChipWatcher CWC and verify one enabled instance against its sampling contract."""
import argparse
import json
import re
from pathlib import Path
from xml.etree import ElementTree


def read_unit(path, unit):
    raw = path.read_bytes()
    try:
        root = ElementTree.fromstring(raw)
    except ElementTree.ParseError:
        # Some CWC writers emit a literal logical AND in condition text.
        repaired = re.sub(rb"(<condition\b[^>]*>)([^<>]*)(</condition>)",
                          lambda m: m[1] + m[2].replace(b"&&", b"&amp;&amp;") + m[3], raw)
        if repaired == raw:
            raise
        root = ElementTree.fromstring(repaired)
    if root.tag != "chipwatcher":
        raise ValueError("expected a chipwatcher configuration")
    selected = [item for item in root.findall("instance") if item.get("name") == unit]
    if len(selected) != 1 or selected[0].get("enabled") != "yes":
        raise ValueError(f"missing, disabled or ambiguous unit: {unit}")
    clock = selected[0].find("clock")
    config = selected[0].find("config")
    if clock is None or config is None:
        raise ValueError("unit has no supported clock/config record")
    return {"device": root.attrib["chip_name"], "clock": clock.attrib["clk_name"],
            "edge": clock.attrib["polarity"], "depth": int(config.attrib["sample_depth"]),
            "bit_file": root.get("bit_file"), "bid_file": root.get("bid_file")}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cwc", type=Path)
    for key in ("unit", "device", "clock", "edge"):
        parser.add_argument("--" + key, required=True)
    parser.add_argument("--depth", type=int, required=True)
    args = parser.parse_args()
    try:
        if args.depth <= 0:
            raise ValueError("capture depth must be positive")
        data = read_unit(args.cwc, args.unit)
        issues = {k: {"saved": data[k], "expected": getattr(args, k)} for k in ("device", "clock", "edge", "depth")
                  if data[k] != getattr(args, k)}
    except (ValueError, KeyError, OSError, ElementTree.ParseError) as error:
        parser.exit(1, f"> ERR: [ChipWatcher] {error}\n")
    print(json.dumps({"unit": args.unit, "saved": data, "differences": issues}))
    raise SystemExit(bool(issues))
