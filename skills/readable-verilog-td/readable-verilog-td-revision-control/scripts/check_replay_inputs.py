"""Check direct TD project inputs for one stage under a proposed handoff root."""
import argparse
import json
from pathlib import Path, PureWindowsPath
from xml.etree import ElementTree


def inventory(project, root, stage):
    tree = ElementTree.parse(project).getroot()
    sources = tree.find("Source_Files")
    if tree.tag != "Project" or sources is None or not root.is_dir() or not project.is_relative_to(root):
        raise ValueError("expected a TD project within the handoff root and a Source_Files list")
    entries, issues = [], []
    flag = {"syn": "UsedInSyn", "pnr": "UsedInP&R"}[stage]
    for category in sources:
        nodes = category.findall("File")
        if not nodes:
            if len(category):
                raise ValueError(f"unsupported source list: {category.tag}")
            if not (category.text or "").strip():
                continue
            nodes = [category]
        for node in nodes:
            raw = (node.get("Path") or node.text or "").strip()
            if not raw:
                raise ValueError(f"missing file in {category.tag}")
            attributes = {a.get("Name"): a.get("Val") for a in node.findall("FileInfo/Attr")}
            enabled = attributes.get(flag)
            if enabled is not None and enabled.lower() not in ("true", "false"):
                raise ValueError(f"unrecognized {flag}: {enabled}")
            row = {"path": raw, "kind": category.tag, "stage_flag": enabled, "order": attributes.get("CompileOrder")}
            entries.append(row)
            if enabled is not None and enabled.lower() == "false":
                continue
            relative = Path(raw.replace("\\", "/"))
            if relative.is_absolute() or PureWindowsPath(raw).anchor:
                issues.append(f"absolute reference: {raw}")
                continue
            target = (project.parent / relative).resolve()
            if not target.is_relative_to(root):
                issues.append(f"outside handoff root: {raw}")
            elif not target.is_file():
                issues.append(f"missing: {raw}")
    if not entries:
        raise ValueError("empty source list")
    return {"top": tree.findtext("TOP_MODULE/MODULE"), "device": tree.findtext("HardWare/Device"),
            "stage": stage, "entries": entries, "issues": issues}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--stage", choices=("syn", "pnr"), required=True)
    args = parser.parse_args()
    try:
        result = inventory(args.project.resolve(), args.root.resolve(), args.stage)
    except (ValueError, OSError, ElementTree.ParseError) as error:
        parser.exit(1, f"> ERR: [TD] {error}\n")
    print(json.dumps(result))
    raise SystemExit(bool(result["issues"]))
