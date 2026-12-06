"""Compare Efinity XML target and fabric root with an intended design."""
import argparse
import json
from pathlib import Path
from xml.etree import ElementTree


def target(path):
    root = ElementTree.parse(path).getroot()
    ns = {"e": "http://www.efinixinc.com/enf_proj"}
    if root.tag != "{%s}project" % ns["e"]:
        raise ValueError("expected an Efinity project with its XML namespace")
    result = {}
    for key, location in (("family", "e:device_info/e:family"), ("device", "e:device_info/e:device"),
                          ("top", "e:design_info/e:top_module")):
        matches = root.findall(location, ns)
        if len(matches) != 1 or not matches[0].get("name"):
            raise ValueError(f"missing or ambiguous {key}")
        result[key] = matches[0].get("name")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--device", required=True)
    parser.add_argument("--top", required=True)
    args = parser.parse_args()
    try:
        saved = target(args.project)
    except (ElementTree.ParseError, OSError, ValueError) as error:
        parser.exit(1, f"> ERR: [Efinity] {error}\n")
    mismatches = [key for key in ("device", "top") if saved[key] != getattr(args, key)]
    print(json.dumps({"saved": saved, "mismatches": mismatches}))
    raise SystemExit(bool(mismatches))
