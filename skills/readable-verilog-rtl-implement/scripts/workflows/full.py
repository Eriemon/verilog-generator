"""显式完整流程，比较已产生的参考向量与真实仿真轨迹。"""
import json
from pathlib import Path
import re
import tempfile

from verilog_generator.models.golden import digest
from verilog_generator.specs.specification import (external_simulator, load_spec, parameter_value,
                                                   port_width, synthesis_tool, valid_when_rules, write_specs)
from verilog_generator.verification.simulate import trace_values


def check_ports(modules, sources, includes):
    import pyslang
    from pyslang import ast
    from verilog_generator.rtl.parse import parse_files
    _, tree = parse_files(sources, includes)
    comp = ast.Compilation()
    comp.addSyntaxTree(tree)
    # A child may only appear under parameter overrides. Elaborate a separate default root for it.
    defaults = {name for name, (module, _) in modules.items() if module.get("parameters")}
    if defaults:
        options = ast.CompilationOptions()
        options.topModules = defaults
        base = ast.Compilation(pyslang.Bag([options]))
        base.addSyntaxTree(tree)
        for instance in base.getRoot().topInstances:
            name = instance.definition.name
            declared = {p.name: p for p in instance.body.parameters}
            wanted = {p["name"]: p.get("default") for p in modules[name][0]["parameters"]}
            for key, value in wanted.items():
                if key not in declared:
                    raise ValueError(f"{name}: 缺少规格参数 {key}")
                expected = parameter_value(value, wanted, f"{name}.{key}")
                actual = declared[key].value
                if parameter_number(actual) != expected:
                    raise ValueError(f"{name}.{key}: RTL 默认值 {actual} 与规格 {value} 不一致")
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


def parameter_number(constant):
    from pyslang import SVInt
    value = constant.value
    if isinstance(value, SVInt) and not value.hasUnknown:
        return int(value)
    return value if type(value) is float else None


def dut_probe(bench, dut, ports):
    return {"bench": bench, "dut": dut, "pins": [p["name"] for p in ports]}


def matches_bits(value, bits):
    """Compare packed bits without turning an unknown or a truncated integer into a match."""
    if type(value) is int:
        if value < 0:
            value += 1 << len(bits)
        return value >= 0 and format(value, f"0{len(bits)}b") == bits
    if isinstance(value, str):
        text = value.lower().replace("_", "")
        return text.rjust(len(bits), text[0] if text[:1] in ("x", "z") else "0") == bits
    return False


def trace_binding(files, includes, top, contract, probe, simulation, observed):
    """Require a reachable instance and corroborate every emitted row with the live DUT."""
    from verilog_generator.debugging.locate import index_design
    module, ports = contract
    dut = probe["dut"]
    pending = set()
    _, drivers, _, _, instances, _ = index_design(files, includes, top, trace_reads=pending)
    paths = [path for path, (parent, _, _, _, name) in instances.items() if parent and name == dut]
    if not paths:
        raise ValueError(f"测试顶层 {top} 下没有 DUT {dut} 实例")
    reached = set()
    while pending:
        signal = pending.pop()
        if signal in reached:
            continue
        reached.add(signal)
        for driver in drivers.get(signal, ()):
            pending.update(driver["data"])
    outputs = {p["name"] for p in ports if p["direction"] in ("output", "inout")}
    candidates = {path: {pin for pin in outputs if f"{path}.{pin}" in reached} for path in paths}
    cases = {c["id"]: c for c in module.get("model_cases", [])}
    defaults = {p["name"]: p["default"] for p in module.get("parameters", [])}
    rules = valid_when_rules(ports)
    lines = simulation["stages"][-1]["stdout"].splitlines()
    samples = [lines[i - 1].split()[1:] for i, line in enumerate(lines)
               if line.startswith("RVG_TRACE ") and i and lines[i - 1].startswith("RVG_DUT ")]
    actual = probe["instances"]
    pins = probe["pins"]
    if len(samples) != len(observed) or not actual:
        raise ValueError(f"DUT {dut} 缺少与 RVG_TRACE 同拍的端口采样")
    if cases and sum(len(c["inputs"]) for c in cases.values()) != len(observed):
        raise ValueError(f"DUT {dut} 轨迹拍数与已确认的场景总拍数不同")
    # Legacy scalar vectors have no case labels. Map them in the approved stimulus order.
    timeline = ((case["id"], i) for case in cases.values() for i in range(len(case["inputs"])))
    remaining = {}
    for index, (row, values) in enumerate(zip(observed, samples)):
        structured = isinstance(row, dict) and "outputs" in row
        label, cycle = next(timeline, (None, index))
        case = cases.get(label, {})
        where = f"DUT {dut} {label or 'trace'}/{cycle}"
        if len(values) != len(pins) * len(actual):
            raise ValueError(f"{where} 采样字段数量不符")
        if cases and structured and (row.get("case") != label or type(row.get("cycle")) is not int or row["cycle"] != cycle):
            raise ValueError(f"{where} 场景或拍号不符")
        if structured and (not isinstance(row["outputs"], dict) or row["outputs"].keys() != outputs):
            raise ValueError(f"{where} 轨迹输出字段与 DUT 接口不符")
        if label not in remaining:
            parameters = {**defaults, **case.get("parameters", {})}
            eligible = set(actual)
            for key, value in parameters.items():
                expected = parameter_value(value, parameters, f"{where}.{key}")
                eligible = {path for path in eligible if key in actual[path]
                            and parameter_number(actual[path][key]) == expected}
                if not eligible:
                    raise ValueError(f"{where} 实例参数 {key} 与场景配置 {value} 不一致")
            remaining[label] = eligible
        problem = "无法从打印实参追溯到 DUT 输出"
        for i, path in enumerate(actual):
            if path not in remaining[label]:
                continue
            seen = candidates.get(path, set())
            if (structured and seen != outputs) or (not structured and len(seen) != 1):
                remaining[label].discard(path)
                continue
            sampled = dict(zip(pins, values[i * len(pins):]))
            inputs = case["inputs"][cycle] if case else {}
            printed = row["outputs"] if structured else {next(iter(seen)): row}
            for pin, value in [*inputs.items(), *printed.items()]:
                if pin in rules and value is None:
                    guard, active = rules[pin]
                    if matches_bits(1 - active, sampled[guard]):
                        continue
                if pin not in sampled or not matches_bits(value, sampled[pin]):
                    problem = f"{path}.{pin} 要求 {value}，实测 {sampled.get(pin)}"
                    remaining[label].discard(path)
                    break
        if not remaining[label]:
            raise ValueError(f"{where} {problem}")
    selected = {key: sorted(paths)[0] for key, paths in remaining.items()}
    return next(iter(selected.values())) if len(set(selected.values())) == 1 else selected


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


def deliver(spec, out, sources=(), bench=(), top=None, expected=None, includes=(), *, modules=None,
            pass_marker=None, fail_marker=None):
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
        if not bench:
            report["rendered_sha256"] = {name: digest(staging / name) for name in documents}
        if bench:
            from verilog_generator.checks.design import review
            from verilog_generator.verification.simulate import verify
            if not sources or not top or not expected:
                raise ValueError("完整验证需要 RTL、testbench 顶层和参考向量")
            reference = json.loads(Path(expected).read_text(encoding="utf-8-sig"))
            if isinstance(reference, dict):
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
            simulator = external_simulator(spec_document.get("implementation_target", {}))
            if report["passed"] and simulator:
                report.update(passed=False, status="verify_external", problem=f"请使用指定的 {simulator} 工程入口验收")
            if report["passed"]:
                observed = []
                model_top = spec_document.get("model_top") or next(iter(modules))
                probe = dut_probe(bench, model_top, modules[model_top][1])
                simulation = verify([*sources, *bench], top, includes, True, 120, pass_marker, fail_marker,
                                    observed_trace=observed, exact_pass=True, probe=probe)
                report["simulation"] = simulation
                mismatch = first_mismatch(simulation, reference, modules[model_top], observed=observed) if simulation["passed"] else None
                report["trace_matches"] = simulation["passed"] and mismatch is None
                report["first_mismatch"] = mismatch
                report["passed"] = simulation["passed"] and report["trace_matches"]
                if report["passed"]:
                    try:
                        report["dut_instance"] = trace_binding([*sources, *bench], includes, top, modules[model_top],
                                                               probe, simulation, observed)
                    except ValueError as error:
                        report.update(passed=False, problem=str(error))
                if simulation["passed"]:
                    report["functional_verdict"] = "pass" if report["passed"] else "fail"
                elif simulation["functional_verdict"] == "fail":
                    report["functional_verdict"] = "fail"
                tool = synthesis_tool(spec_document.get("implementation_target", {}))
                if report["passed"] and tool:
                    report.update(passed=False, status="synthesize_external",
                                  problem=f"仿真已通过，仍须用 {tool} 完成综合并核对指定指标")
        (staging / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        staging.rename(out)
    return report


if __name__ == "__main__":
    import sys
    from verilog_generator.__main__ import main
    sys.exit(main(["run-workflow", *sys.argv[1:]]))
