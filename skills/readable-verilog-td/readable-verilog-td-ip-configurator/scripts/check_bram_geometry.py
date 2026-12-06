"""Compare port A of a saved TD BramConfig with the requested geometry."""
import argparse
import json
from pathlib import Path
from xml.etree import ElementTree


def read_port_a(path):
    root = ElementTree.parse(path).getroot()
    if root.tag != "BramConfig":
        raise ValueError("expected BramConfig")
    fields = {}
    for key, location in (("device", "GeneralConfig/Device"), ("instance", "GeneralConfig/inst"),
                          ("mode", "MemoryType/mem_type"), ("depth", "PortAOption/depth_a"),
                          ("width", "PortAOption/width_a"), ("register", "PortAOption/register_a")):
        nodes = root.findall(location)
        if len(nodes) != 1 or not (nodes[0].text or "").strip():
            raise ValueError(f"missing or ambiguous {location}")
        fields[key] = nodes[0].text.strip()
    for key in ("depth", "width"):
        fields[key] = int(fields[key])
        if fields[key] <= 0:
            raise ValueError(f"invalid {key}")
    return fields


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ipc", type=Path)
    parser.add_argument("--device", required=True)
    parser.add_argument("--depth", type=int, required=True)
    parser.add_argument("--width", type=int, required=True)
    args = parser.parse_args()
    try:
        actual = read_port_a(args.ipc)
        issues = {k: {"requested": v, "saved": actual[k]} for k, v in
                  (("device", args.device), ("depth", args.depth), ("width", args.width)) if actual[k] != v}
    except (ElementTree.ParseError, OSError, ValueError) as error:
        parser.exit(1, f"> ERR: [TD] {error}\n")
    print(json.dumps({"port_a": actual, "differences": issues}))
    raise SystemExit(bool(issues))
