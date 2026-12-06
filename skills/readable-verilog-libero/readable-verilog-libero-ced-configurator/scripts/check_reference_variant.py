"""Check declared artifacts and exact identity anchors in a generated reference project copy."""
import argparse
import hashlib
import json
from pathlib import Path


def inspect(root, request):
    root = root.resolve(strict=True)
    files = request["artifacts"]
    if not isinstance(files, list) or not files:
        raise ValueError("no artifacts selected")
    rows, issues, seen = [], [], set()
    for item in files:
        name = item["file"]
        rel = Path(name)
        if rel.is_absolute() or ".." in rel.parts or not rel.parts or rel in seen:
            raise ValueError(f"invalid or duplicate relative file: {name}")
        seen.add(rel)
        path = (root / rel).resolve()
        if not path.is_relative_to(root):
            raise ValueError(f"outside project root: {name}")
        anchors = item["contains"]
        if not isinstance(anchors, list) or not anchors or not all(isinstance(x,str) and x for x in anchors):
            raise ValueError(f"no identity anchors: {name}")
        if not path.is_file():
            issues.append(f"missing: {name}")
            continue
        data = path.read_bytes()
        text = data.decode("utf-8-sig")
        missing = [x for x in anchors if x not in text]
        rows.append({"file": name, "sha256": hashlib.sha256(data).hexdigest(), "missing_anchors": missing})
        if missing:
            issues.append(f"expected selections absent: {name}")
    return {"artifacts": rows, "issues": issues}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("plan", type=Path)
    cli.add_argument("root", type=Path)
    args = cli.parse_args()
    try:
        result = inspect(args.root, json.loads(args.plan.read_bytes()))
    except (OSError, ValueError, KeyError, TypeError) as error:
        result = {"issues": [str(error)]}
    print(json.dumps(result))
    raise SystemExit(bool(result["issues"]))
