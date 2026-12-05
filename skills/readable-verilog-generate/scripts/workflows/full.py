"""显式完整流程，比较已产生的参考向量与真实仿真轨迹。"""
import json
from pathlib import Path
import re
import tempfile

from verilog_generator.specs.specification import load_spec, port_width, valid_when_rules, write_specs
from verilog_generator.verification.simulate import trace_values


def check_ports(modules, sources, includes):
    from pyslang import ast
    from verilog_generator.rtl.parse import parse_files
    _, tree = parse_files(sources, includes)
    comp = ast.Compilation()
    comp.addSyntaxTree(tree)
    observed = set()
    def inspect(node):
        if not isinstance(node, ast.InstanceBodySymbol) or node.definition.name not in modules:
            return
        name = node.definition.name
        observed.add(name)
        module, ports = modules[name]
        if [p.name for p in node.portList] != [p["name"] for p in ports]:
            raise ValueError(f"RTL 模块或端口顺序不符合规格: {name}")
        params = {p.name: p for p in node.parameters}
        values = {key: str(parameter.value) for key, parameter in params.items()}
        width_names = {token for port in ports for token in re.findall(r"[A-Za-z_][\w$]*", str(port.get("width", "")))}
        for param in module.get("parameters", []):
            if param["name"] not in params:
                raise ValueError(f"{name}: 缺少规格参数 {param['name']}")
            p = params[param["name"]]
            if p.name in width_names and not p.isOverridden and type(param.get("default")) is int:
                if getattr(p.value.value, "hasUnknown", True) or int(p.value.value) != param["default"]:
                    raise ValueError(f"{name}.{p.name}: RTL 默认值 {p.value} 与规格 {param['default']} 不一致")
        for port, actual in zip(ports, node.portList):
            directions = {"input": ast.ArgumentDirection.In, "output": ast.ArgumentDirection.Out,
                          "inout": ast.ArgumentDirection.InOut}
            if directions[port["direction"]] != actual.direction:
                raise ValueError(f"{name}.{actual.name}: 方向不符合规格")
            width = port.get("width")
            if width is not None:
                bits = port_width(width, values, f"{name}.{actual.name}")
                if bits != actual.type.bitWidth:
                    raise ValueError(f"{name}.{actual.name}: 期望 {bits} 位，RTL 展开为 {actual.type.bitWidth} 位")
    comp.getRoot().visit(inspect)
    if modules.keys() - observed:
        raise ValueError(f"RTL 缺少规格模块: {sorted(modules.keys() - observed)}")


def first_mismatch(simulation, reference, contract=None, *, observed=None):
    if observed is None:
        observed = list(trace_values(simulation["stages"][-1]["stdout"]))
    module, ports = contract or ({}, [])
    rules = valid_when_rules(ports)
    checks = {(case["id"], check["cycle"], pin) for case in module.get("model_cases", [])
              for check in case["checks"] for pin in check["outputs"]}
    for i in range(max(len(reference), len(observed))):
        expected = reference[i] if i < len(reference) else None
        actual = observed[i] if i < len(observed) else None
        compared = actual
        invalid_pin = None
        if rules and isinstance(expected, dict) and isinstance(actual, dict):
            left, right = expected.get("outputs"), actual.get("outputs")
            if isinstance(left, dict) and isinstance(right, dict):
                normalized = right.copy()
                for pin, (guard, active) in rules.items():
                    if type(right.get(guard)) is not int or right[guard] not in (0, 1):
                        invalid_pin = guard
                        break
                    if right[guard] == active and (right.get(pin) is None or
                            isinstance(right[pin], str) and re.fullmatch(r"[01xz?_]*[xz?][01xz?_]*", right[pin], re.I)):
                        invalid_pin = pin
                        break
                    if (pin in left and pin in right and type(left.get(guard)) is int and type(right.get(guard)) is int
                            and left[guard] == right[guard] == 1 - active
                            and (expected.get("case"), expected.get("cycle"), pin) not in checks):
                        normalized[pin] = left[pin]
                compared = {**actual, "outputs": normalized}
        if invalid_pin or i >= min(len(reference), len(observed)) or json.dumps(expected, sort_keys=True) != json.dumps(compared, sort_keys=True):
            pin = invalid_pin
            if pin is None and isinstance(expected, dict) and isinstance(compared, dict):
                left, right = expected.get("outputs"), compared.get("outputs")
                if isinstance(left, dict) and isinstance(right, dict):
                    pin = next((p for p in left if p not in right or left[p] != right[p]), None)
            return {"index": i, "expected": expected, "actual": actual,
                    "port": pin,
                    "expected_count": len(reference), "actual_count": len(observed)}
    return None


def deliver(spec, out, sources=(), bench=(), top=None, expected=None, includes=(), *, modules=None):
    if modules is None:
        modules = load_spec(spec)
    out = Path(out).resolve()
    if out.exists():
        raise ValueError("输出目录已存在，请指定新的输出目录")
    if sources:
        check_ports(modules, sources, includes)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as work:
        staging = Path(work, "results")
        staging.mkdir()
        documents = write_specs(modules, staging)
        missing_svg = [p for p in documents if Path(p).parts[1:2] == ("waveforms",) and p.endswith(".json") and str(Path(p).with_suffix(".svg")).replace("\\", "/") not in documents]
        modern = json.loads(Path(spec).read_text(encoding="utf-8-sig")).get("schema") == "readable-verilog-spec"
        report = {"passed": not (modern and missing_svg), "documents": documents, "wavejson_without_svg": missing_svg}
        if bench:
            from verilog_generator.checks.design import review
            from verilog_generator.verification.simulate import verify
            if not sources or not top or not expected:
                raise ValueError("完整验证需要 RTL、testbench 顶层和参考向量")
            reference = json.loads(Path(expected).read_text(encoding="utf-8-sig"))
            if isinstance(reference, dict):
                from verilog_generator.models.golden import digest
                if reference.get("passed") is not True or reference.get("spec_sha256") != digest(spec):
                    raise ValueError("golden 与当前规格版本不一致")
                reference = reference.get("trace")
            if not isinstance(reference, list) or not reference:
                raise ValueError("参考轨迹必须为非空 JSON 数组")
            report["functional_verdict"] = "not_checked"
            spec_document = json.loads(Path(spec).read_bytes())
            hardware = spec_document.get("implementation_target", {}).get("kind") != "simulation"
            spec_dir = Path(spec).resolve().parent
            root = spec_dir.parent.parent if spec_dir.parts[-2:] == ("docs", "spec") else spec_dir
            owned = [p for p in sources if not Path(p).resolve().is_relative_to(root / "ip")]
            report["review"] = review(sources, includes, hardware=hardware, comment_files=owned, fix_alignment=True)
            report["passed"] = report["passed"] and report["review"]["passed"]
            if report["passed"]:
                observed = []
                simulation = verify([*sources, *bench], top, includes, True, 120, observed_trace=observed)
                report["simulation"] = simulation
                model_top = spec_document.get("model_top") or next(iter(modules))
                mismatch = first_mismatch(simulation, reference, modules[model_top], observed=observed) if simulation["passed"] else None
                report["trace_matches"] = simulation["passed"] and mismatch is None
                report["first_mismatch"] = mismatch
                report["passed"] = simulation["passed"] and report["trace_matches"]
                if simulation["passed"]:
                    report["functional_verdict"] = "pass" if report["trace_matches"] else "fail"
                elif simulation.get("trace_error"):
                    report["functional_verdict"] = "fail"
        (staging / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        staging.rename(out)
    return report


if __name__ == "__main__":
    import sys
    from verilog_generator.__main__ import main
    sys.exit(main(["run-workflow", *sys.argv[1:]]))
