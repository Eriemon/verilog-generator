"""Check a single-clock design specification, optionally checking its actual RTL declaration."""
import argparse
import json
import math
from pathlib import Path

def formal_ports(top, sources):
    """Elaborate the supplied sources and compare the selected top's formal ports."""
    from pyslang import DiagnosticEngine, SourceManager, ast, syntax

    manager = SourceManager()
    compilation = ast.Compilation()
    for source in sources:
        compilation.addSyntaxTree(syntax.SyntaxTree.fromFile(str(source), manager))
    instances = compilation.getRoot().topInstances
    errors = [d for d in compilation.getAllDiagnostics() if d.isError()]
    if errors:
        raise ValueError(DiagnosticEngine.reportAll(manager, errors))
    found = [instance for instance in instances if instance.name == top]
    if len(found) != 1:
        raise ValueError(f"expected top {top}, available: {[i.name for i in instances]}")
    directions = {"In": "input", "Out": "output", "InOut": "inout"}
    return {p.name: {"direction": directions.get(p.direction.name, p.direction.name),
                      "bits": p.type.bitWidth} for p in found[0].body.portList}


def check(spec, sources):
    """Validate the draft on its own, then compare RTL ports when sources are available."""
    issues = []
    top, ports = spec["top"], spec["ports"]
    if not isinstance(top, str) or not top.strip() or not isinstance(ports, dict) or not ports:
        raise ValueError("missing top or ports")
    for name, port in ports.items():
        if not name.strip() or port["direction"] not in ("input", "output", "inout"):
            issues.append(f"invalid port: {name}")
        if type(port["bits"]) is not int or port["bits"] <= 0:
            issues.append(f"invalid width: {name}")
    if sources:
        actual = formal_ports(top, sources)
        for name in sorted(actual.keys() | ports.keys()):
            if actual.get(name) != ports.get(name):
                issues.append(f"{name}: specified {ports.get(name)}, RTL {actual.get(name)}")
    clock = spec["clock"]
    if ports.get(clock["port"]) != {"direction": "input", "bits": 1}:
        issues.append("clock.port must name a scalar RTL input")
    if not isinstance(clock["name"], str) or not clock["name"].strip():
        issues.append("missing timing clock name")
    period = clock["period_ns"]
    if type(period) not in (int, float) or not math.isfinite(period) or period <= 0:
        issues.append("clock.period_ns must be positive and finite")
    if not isinstance(spec["behavior"], str) or not spec["behavior"].strip():
        issues.append("missing cycle behavior")
    cases = spec["acceptance"]
    if not isinstance(cases, list) or not cases or not all(isinstance(s, str) and s.strip() for s in cases):
        issues.append("missing acceptance cases")
    if spec["open_questions"] != []:
        issues.append(f"unresolved questions: {spec['open_questions']}")
    return issues


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("sources", type=Path, nargs="*", help="RTL sources in compilation order")
    args = parser.parse_args()
    try:
        issues = check(json.loads(args.spec.read_bytes()), args.sources)
    except (ImportError, OSError, TypeError, KeyError, ValueError, AttributeError, RuntimeError) as error:
        issues = [str(error)]
    print(json.dumps({"spec_ok": not issues, "rtl_checked": bool(args.sources), "issues": issues}, ensure_ascii=True))
    raise SystemExit(bool(issues))
