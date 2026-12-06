"""Read the elaborated formal ports of a generated module from its HDL files."""
import argparse
import json
from pathlib import Path

from pyslang import DiagnosticEngine, SourceManager, ast, syntax


def read_ports(files, top):
    manager = SourceManager()
    design = ast.Compilation()
    for path in files:
        design.addSyntaxTree(syntax.SyntaxTree.fromFile(str(path), manager))
    roots = design.getRoot().topInstances
    errors = [d for d in design.getAllDiagnostics() if d.isError()]
    if errors:
        raise ValueError(DiagnosticEngine.reportAll(manager, errors))
    for instance in roots:
        if instance.name == top:
            return [{"name": p.name, "direction": p.direction.name, "bits": p.type.bitWidth}
                    for p in instance.body.portList]
    raise ValueError(f"top not found: {top}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--top", required=True)
    parser.add_argument("files", nargs="+", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(read_ports(args.files, args.top), indent=2))
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"> ERR: [Ports] {error}\n")
