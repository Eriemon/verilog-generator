"""Check designated XML fields in a reference design without executing that design."""
import argparse
import json
from pathlib import Path
from xml.etree import ElementTree


def inspect(root, plan):
    root = root.resolve(strict=True)
    issues, observed = [], []
    checks = plan["checks"]
    if not isinstance(checks, list) or not checks:
        raise ValueError("no expected native fields")
    for item in checks:
        rel = Path(item["file"])
        file = (root / rel).resolve()
        if rel.is_absolute() or ".." in rel.parts or not file.is_relative_to(root):
            raise ValueError(f"outside project: {rel}")
        doc = ElementTree.parse(file).getroot()
        if doc.tag != item["root_tag"]:
            raise ValueError(f"unexpected format: {rel}")
        nodes = doc.findall(item["path"], item.get("namespaces", {}))
        values = [node.get(item["attribute"]) if "attribute" in item else (node.text or "").strip()
                  for node in nodes]
        observed.append({"file": str(rel), "path": item["path"], "values": values})
        if values != [item["expected"]]:
            issues.append(f"{rel}: expected one {item['expected']!r} at {item['path']}, got {values}")
    return {"observed": observed, "issues": issues}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("plan", type=Path)
    cli.add_argument("root", type=Path)
    cli.add_argument("--project", type=Path, help="generated implementation .pds, relative to root")
    cli.add_argument("--constraints", type=Path, help="matching generated .fdc, relative to root")
    args = cli.parse_args()
    try:
        result = inspect(args.root, json.loads(args.plan.read_bytes()))
        if args.project is not None or args.constraints is not None:
            root = args.root.resolve()
            outputs = {}
            for path, suffix in ((args.project, ".pds"), (args.constraints, ".fdc")):
                if path is None or path.is_absolute() or path.suffix.lower() != suffix:
                    raise ValueError(f"supply both generated paths relative to the root, including {suffix}")
                file = (root / path).resolve()
                if not file.is_relative_to(root) or not file.is_file() or not file.stat().st_size:
                    raise ValueError(f"missing or empty implementation output: {path}")
                outputs[str(path)] = file.stat().st_size
            result["implementation_files"] = outputs
    except (OSError, ValueError, KeyError, TypeError, SyntaxError, ElementTree.ParseError) as error:
        result = {"issues": [str(error)]}
    print(json.dumps(result))
    raise SystemExit(bool(result["issues"]))
