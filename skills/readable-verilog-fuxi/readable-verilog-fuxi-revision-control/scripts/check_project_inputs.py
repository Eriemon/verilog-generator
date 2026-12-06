"""Report the device, top and listed project inputs of a Fuxi AgateProject."""
import argparse
import json
from pathlib import Path
from xml.etree import ElementTree


def inspect(project):
    root = ElementTree.parse(project).getroot()
    if root.tag != "AgateProject":
        raise ValueError("expected an AgateProject XML root")
    device = (root.findtext("device") or "").strip()
    top = (root.findtext("topModule") or "").strip()
    entries = root.findall("./files/file")
    if not device or not top or not entries:
        raise ValueError("missing device, topModule or files/file list")
    files, missing = [], []
    for entry in entries:
        source = (entry.text or "").strip()
        if not source:
            raise ValueError("empty file entry")
        relative = source.replace("\\", "/").removeprefix("$(PRJ_DIR)/")
        if "$(" in relative:
            raise ValueError(f"unresolved project variable: {source}")
        files.append(source)
        if not (project.parent / relative).is_file():
            missing.append(source)
    return {"device": device, "top": top, "inputs": files, "missing": missing}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    args = parser.parse_args()
    try:
        result = inspect(args.project.resolve())
    except (OSError, ValueError, ElementTree.ParseError) as error:
        parser.exit(1, f"> ERR: [Fuxi] {error}\n")
    print(json.dumps(result, ensure_ascii=True, indent=2))
    raise SystemExit(bool(result["missing"]))
