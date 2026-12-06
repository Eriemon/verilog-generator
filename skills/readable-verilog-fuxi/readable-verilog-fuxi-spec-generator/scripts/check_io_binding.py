"""Compare one Fuxi AOC top-level I/O with a board requirement."""
import argparse
import json
from pathlib import Path
from xml.etree import ElementTree


def read_pin(path, signal):
    root = ElementTree.parse(path).getroot()
    if root.tag != "aoc" or not root.get("device"):
        raise ValueError("missing AOC device")
    matches = [node for node in root.findall("ioConstraint/IO") if node.get("signal_name") == signal]
    if len(matches) != 1:
        raise ValueError(f"expected one binding for {signal}, found {len(matches)}")
    node = matches[0]
    return {"device": root.attrib["device"], "pin": node.attrib["pin_no"],
            "direction": node.attrib["direction"], "standard": node.attrib["io_standard"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("aoc", type=Path)
    for key in ("signal", "device", "pin", "direction", "standard"):
        parser.add_argument("--" + key, required=True)
    args = parser.parse_args()
    try:
        saved = read_pin(args.aoc, args.signal)
    except (OSError, KeyError, ValueError, ElementTree.ParseError) as error:
        parser.exit(1, f"> ERR: [Fuxi] {error}\n")
    differences = {key: {"expected": getattr(args, key), "saved": value}
                   for key, value in saved.items() if getattr(args, key) != value}
    print(json.dumps({"signal": args.signal, "binding": saved, "differences": differences}))
    raise SystemExit(bool(differences))
