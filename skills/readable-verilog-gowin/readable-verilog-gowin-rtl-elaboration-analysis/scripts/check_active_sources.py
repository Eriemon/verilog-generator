"""Inspect a Gowin FileList without loading libraries or changing the project."""
import argparse
import json
from pathlib import Path
from xml.etree import ElementTree


def inspect(path):
    root = ElementTree.parse(path).getroot()
    nodes = root.findall("./FileList/File")
    if root.tag != "Project" or not nodes:
        raise ValueError("missing project FileList")
    enabled, disabled, missing = [], [], []
    for node in nodes:
        name = node.get("path")
        kind = node.get("type")
        flag = node.get("enable")
        if not name or not kind or flag not in ("0", "1"):
            raise ValueError(f"unrecognized File entry: {node.attrib}")
        if flag == "0":
            disabled.append(name)
            continue
        enabled.append({"path": name, "type": kind})
        if not (path.parent / name.replace("\\", "/")).is_file():
            missing.append(name)
    return {"enabled": enabled, "disabled": disabled, "missing": missing}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--require", required=True, help="exact project-relative path expected to be enabled")
    args = parser.parse_args()
    try:
        result = inspect(args.project)
    except (ElementTree.ParseError, OSError, ValueError) as error:
        parser.exit(1, f"> ERR: [Gowin] {error}\n")
    result["required_enabled"] = args.require in [item["path"] for item in result["enabled"]]
    print(json.dumps(result))
    raise SystemExit(not result["required_enabled"] or bool(result["missing"]))
