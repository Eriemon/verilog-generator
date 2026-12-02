"""以确认的模块规格生成 Markdown 与 WaveJSON。"""
import json
from pathlib import Path
import re
import shutil
import subprocess
from xml.etree import ElementTree


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_$]*", value):
        raise ValueError(f"不支持的模块或场景名: {value!r}")
    return value


def port_width(width, parameters, where):
    """width 表示位数；只绑定数值参数，运算采用 Verilog 的常量语义。"""
    if type(width) is int and width > 0:
        return width
    from pyslang import SVInt, ast, syntax
    atom = r"(?:\d[\d_]*(?:'[sS]?[bBoOdDhH][0-9a-fA-F_]+)?|\$clog2\b|[A-Za-z_][\w$]*|\s+|<<|>>|<=|>=|==|!=|&&|\|\||[()+*/%?:<>&|^!~-])"
    def bind(value, visiting):
        if type(value) is int:
            return str(value)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{where}: 位宽需要正整数或数值参数表达式")
        tokens = re.findall(atom, value)
        if "".join(tokens) != value or "//" in value or "/*" in value:
            raise ValueError(f"{where}: 无效位宽表达式 {value!r}")
        for i, token in enumerate(tokens):
            if re.fullmatch(r"[A-Za-z_][\w$]*", token):
                if token not in parameters or token in visiting:
                    raise ValueError(f"{where}: 位宽参数未定义或循环引用: {token}")
                tokens[i] = "(" + bind(parameters[token], visiting | {token}) + ")"
        return "".join(tokens)
    expr = bind(width, set())
    tree = syntax.SyntaxTree.fromText(expr)
    if isinstance(tree.root, syntax.ExpressionSyntax) and not any(d.isError() for d in tree.diagnostics):
        value = ast.ScriptSession().evalExpression(tree.root).value
        if isinstance(value, SVInt) and not value.hasUnknown and int(value) > 0:
            return int(value)
    raise ValueError(f"{where}: 位宽 {width!r} 在本配置下不是确定的正整数")


def interface_summary(modules):
    """按模块提供本次待确认的接口；固定值与默认展开宽度使用同一求值器。"""
    result = []
    for name, (module, ports) in modules.items():
        parameters = module.get("parameters") or []
        defaults = {p["name"]: p.get("default") for p in parameters if isinstance(p, dict) and "name" in p}
        pins = []
        for port in ports:
            row = dict(port)
            try:
                row["default_bits"] = port_width(port.get("width"), defaults, f"{name}.{port['name']}")
            except ValueError as error:
                row.update(default_bits=None, width_issue=str(error))
            pins.append(row)
        result.append({"module": name, "interfaces": module.get("bus_interfaces", []), "parameters": parameters,
                       "ports": pins})
    return result


TARGET_KINDS = ("fpga", "asic", "simulation")


def implementation_target(document):
    """读取工程级实现目标；缺失或未填的模板留给首次规格讨论。"""
    if not isinstance(document, dict):
        raise ValueError("规格顶层应为 JSON 对象")
    modules = document.get("modules")
    if isinstance(modules, list) and any(isinstance(m, dict) and "implementation_target" in m for m in modules):
        raise ValueError("多个模块共用工程顶层的 implementation_target")
    value = document.get("implementation_target", {})
    if not isinstance(value, dict) or any(not isinstance(v, str) for v in value.values()):
        raise ValueError("implementation_target 使用对象，kind、vendor、family、part、tool 取文本")
    target = {k: v.strip() for k, v in value.items() if v.strip()}
    if target.get("kind") and target["kind"] not in TARGET_KINDS:
        raise ValueError("implementation_target.kind 请选择 fpga、asic 或 simulation")
    return target


def comment_language(document):
    if not isinstance(document, dict):
        raise ValueError("规格顶层应为 JSON 对象")
    language = document.get("comment_language", "Chinese")
    if not isinstance(language, str) or not language.strip() or len(language.strip().splitlines()) != 1:
        raise ValueError("comment_language 须填写 Chinese、English 或自定义语言名称/约定")
    language = language.strip()
    if language.casefold() in {"custom", "自定义"}:
        raise ValueError("请填写自定义语言的具体名称或约定")
    return {"中文": "Chinese", "chinese": "Chinese", "英文": "English", "english": "English"}.get(language.casefold(), language)


def create_draft(names, destination, target=None, language="Chinese"):
    if len(set(names)) != len(names):
        raise ValueError("同一规格中的模块名须唯一")
    template = Path(__file__).with_name("templates") / "module-spec.json"
    modules = []
    for name in names:
        module = json.loads(template.read_text(encoding="utf-8"))
        module["name"] = identifier(name)
        modules.append(module)
    doc = modules[0]
    if len(modules) > 1:
        cases = modules[0]["model_cases"]
        for module in modules:
            del module["model_cases"]
            del module["schema"]
            del module["implementation_target"]
            del module["comment_language"]
        doc = {"schema": "readable-verilog-spec", "modules": modules, "model_top": "", "model_cases": cases}
    doc["implementation_target"] = {"kind": target or ""}
    doc["comment_language"] = comment_language({"comment_language": language})
    implementation_target(doc)
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("x", encoding="utf-8") as handle:
        handle.write(json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
    return {"passed": True, "draft": str(destination), "modules": names}


def draft_issues(document):
    """Group blank draft fields for repair; the contract validator decides acceptance."""
    issues = []

    def missing(row, prefix, fields, fact, owner):
        paths = [prefix + key for key in fields.split()
                 if row.get(key) is None or row.get(key) in ("", [], {})]
        if paths:
            issues.append({"paths": paths, "fact": fact, "owner": owner})

    modules = document.get("modules", [document])
    if not isinstance(modules, list):
        return issues
    if len(modules) > 1 and not document.get("model_top"):
        issues.append({"paths": ["model_top"], "fact": "选定进行对拍的顶层模块", "owner": "spec"})
    for i, module in enumerate(modules):
        if not isinstance(module, dict):
            continue
        prefix = f"modules[{i}]." if "modules" in document else ""
        missing(module, prefix, "description clock_reset cycle_behavior", "功能、复位及逐拍可见行为", "user_if_unresolved")
        for key, fields, fact in (
            ("parameters", "name default range meaning affects", "参数默认值、合法范围及影响；无参数填空数组"),
            ("ports", "name direction width kind role domain event active condition", "实际接口及其发生条件"),
            ("implementation", "block kind behavior drives", "依据已知行为填写功能块、驱动及优先级"),
            ("timing_diagrams", "id feature initial_state input_condition effect", "把区分行为的输入与预期结果写为波形场景"),
        ):
            rows = module.get(key)
            owner = "user_if_unresolved" if key in ("parameters", "ports") else "spec"
            if not isinstance(rows, list) or (not rows and key != "parameters"):
                issues.append({"paths": [prefix + key], "fact": fact, "owner": owner})
                continue
            for j, row in enumerate(rows):
                if isinstance(row, dict):
                    at = f"{prefix}{key}[{j}]."
                    missing(row, at, fields, fact, owner)
                    if key == "timing_diagrams" and not row.get("samples") and not row.get("wavejson"):
                        issues.append({"paths": [at + "samples", at + "wavejson"], "fact": "任选一种提供波形", "owner": "spec"})
    cases = document.get("model_cases")
    if not isinstance(cases, list) or not cases:
        issues.append({"paths": ["model_cases"], "fact": "独立验收场景、激励和关键拍期望", "owner": "spec"})
    else:
        for i, case in enumerate(cases):
            if isinstance(case, dict):
                missing(case, f"model_cases[{i}].", "id inputs checks", "场景名、逐拍输入和验收点", "spec")
                for j, check in enumerate(case["checks"] if isinstance(case.get("checks"), list) else []):
                    if isinstance(check, dict):
                        missing(check, f"model_cases[{i}].checks[{j}].", "cycle outputs", "检查拍及对应输出", "spec")
    return issues


def validate_contract(modules):
    """完整设计须逐模块说明功能、参数、接口事件和硬件实现。"""
    def require_text(item, fields, location):
        for field in fields:
            if not isinstance(item.get(field), str) or not item[field].strip():
                raise ValueError(f"{location}: 请补充 {field}")

    for name, (module, ports) in modules.items():
        require_text(module, ("description", "clock_reset", "cycle_behavior"), name)
        interfaces = module.get("bus_interfaces", [])
        if not isinstance(interfaces, list):
            raise ValueError(f"{name}: bus_interfaces 须按接口列出")
        for interface in interfaces:
            if not isinstance(interface, dict):
                raise ValueError(f"{name}: 无效的接口记录")
            require_text(interface, ("name","protocol","role","transfer"), name)
        parameters = module.get("parameters")
        if not isinstance(parameters, list):
            raise ValueError(f"{name}: 列出 parameters；固定设计填 []")
        seen = set()
        for param in parameters:
            if not isinstance(param, dict):
                raise ValueError(f"{name}: 参数条目须为对象")
            pin = identifier(param.get("name"))
            require_text(param, ("range", "meaning", "affects"), f"{name}.{pin}")
            if pin in seen or param.get("default") in (None, ""):
                raise ValueError(f"{name}.{pin}: 参数重复或缺默认值")
            seen.add(pin)
        clocks = {p["name"] for p in ports if p.get("kind") == "clock"}
        defaults = {p["name"]: p["default"] for p in parameters}
        for port in ports:
            where = f"{name}.{port['name']}"
            require_text(port, ("role", "domain", "condition"), where)
            port_width(port.get("width"), defaults, where)
            if port.get("kind") not in ("clock", "reset", "data", "control", "status"):
                raise ValueError(f"{where}: 未指定信号类型 kind")
            if port.get("active") not in ("high", "low", "both", "data"):
                raise ValueError(f"{where}: 未指定有效电平或数据语义 active")
            if port.get("event") not in ("posedge", "negedge", "both_edges", "level", "async"):
                raise ValueError(f"{where}: 未指定触发方式 event")
            if port["domain"] not in clocks | {"comb", "async", "external"}:
                raise ValueError(f"{where}: domain 须指向时钟端口或 comb/async/external")
            if port["domain"] == "comb" and port["event"] != "level":
                raise ValueError(f"{where}: 纯组合路径须写 level，不存在采样边沿")
        blocks = module.get("implementation")
        if not isinstance(blocks, list) or not blocks:
            raise ValueError(f"{name}: 请按功能块解释 implementation")
        for block in blocks:
            if not isinstance(block, dict):
                raise ValueError(f"{name}: 功能块条目须为对象")
            require_text(block, ("block", "behavior"), name)
            if block.get("kind") not in ("combinational", "sequential", "instance"):
                raise ValueError(f"{name}.{block['block']}: 指定组合、时序或实例实现")
            for key in ("inputs", "drives"):
                pins = block.get(key)
                if not isinstance(pins, list) or any(not isinstance(p, str) or not p.strip() for p in pins):
                    raise ValueError(f"{name}.{block['block']}: 请列出 {key}")
            if not block["drives"]:
                raise ValueError(f"{name}.{block['block']}: 缺少驱动或更新对象")
        if not isinstance(module.get("timing_diagrams"), list) or not module["timing_diagrams"]:
            raise ValueError(f"{name}: 至少给出一个 WaveDrom 时序场景")
        scenarios = set()
        for diagram in module["timing_diagrams"]:
            if not isinstance(diagram, dict):
                raise ValueError(f"{name}: 时序场景须为对象")
            scenario = identifier(diagram.get("id"))
            if scenario in scenarios:
                raise ValueError(f"{name}: 重复时序场景 {scenario}")
            scenarios.add(scenario)
            require_text(diagram, ("feature", "initial_state", "input_condition", "effect"), f"{name}/{scenario}")
            diagram_wave(diagram, ports)
            samples = diagram.get("samples")
            if samples:
                visible = {p["name"] for p in ports if p["direction"] in ("output", "inout")}
                if visible and not visible.intersection(samples[0]):
                    raise ValueError(f"{name}/{scenario}: 示例要展示实际输出波形")
            if "model_case" in diagram:
                case = next((c for c in module.get("model_cases", []) if c.get("id") == diagram["model_case"]), None)
                if not case:
                    raise ValueError(f"{name}/{scenario}: 找不到模型场景 {diagram['model_case']}")
                if samples:
                    if len(samples) != len(case["inputs"]):
                        raise ValueError(f"{name}/{scenario}: 波形与模型激励拍数不同")
                    anchors = [(i, values) for i, values in enumerate(case["inputs"])]
                    anchors.extend((c["cycle"], c["outputs"]) for c in case["checks"])
                    for i, values in anchors:
                        if type(i) is not int or not 0 <= i < len(samples):
                            raise ValueError(f"{name}/{scenario}: 无效拍号 {i}")
                        for pin, value in values.items():
                            if pin in samples[i] and samples[i][pin] != value:
                                raise ValueError(f"{name}/{scenario}: 第 {i} 拍 {pin} 与模型场景不一致")


def load_spec(path, *, check_contract=True):
    document = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(document, dict):
        raise ValueError("规格顶层应为 JSON 对象")
    target = implementation_target(document)
    language = comment_language(document)
    modules = document.get("modules", [document])
    if not isinstance(modules, list) or not modules:
        raise ValueError("规格必须包含模块")
    result = {}
    for item in modules:
        if not isinstance(item, dict):
            raise ValueError("模块记录应为 JSON 对象")
        name = identifier(item.get("name", item.get("module_name")))
        ports = item.get("ports", item.get("interfaces", {}).get("ports", []))
        if name in result or not isinstance(ports, list) or not ports:
            raise ValueError(f"模块重复或缺少接口: {name}")
        seen = set()
        for port in ports:
            if not isinstance(port, dict):
                raise ValueError(f"{name}: 端口记录应为对象")
            pin = identifier(port["name"])
            if pin in seen or (check_contract and port.get("direction") not in {"input", "output", "inout"}):
                raise ValueError(f"无效接口: {name}.{pin}")
            seen.add(pin)
        if "modules" in document and name == document.get("model_top", name if len(modules) == 1 else None):
            item = {**item, "model_cases": document.get("model_cases", [])}
        if target:
            item = {**item, "implementation_target": target}
        if "modules" in document and "comment_language" in item:
            raise ValueError("多个模块共用工程顶层的 comment_language")
        result[name] = ({**item, "comment_language": language}, ports)
    if check_contract and document.get("schema") == "readable-verilog-spec":
        validate_contract(result)
    return result


def wave_from_samples(samples, ports):
    if not isinstance(samples, list) or not samples or not isinstance(samples[0], dict) or not samples[0]:
        raise ValueError("时序图需要非空逐拍信号表")
    widths = {p["name"]: p.get("width", 1) for p in ports}
    names = samples[0].keys()
    if any(not isinstance(row, dict) or row.keys() != names for row in samples):
        raise ValueError("每拍须列出同一组时序信号")
    signals = []
    for name in names:
        values = [row[name] for row in samples]
        if any(type(v) not in (int, str) for v in values):
            raise ValueError(f"无效时序值: {name}")
        scalar = widths.get(name, 1) in (1, "1") and all(str(v) in ("0", "1", "x", "z") for v in values)
        if scalar:
            values = [str(v) for v in values]
        wave, data = [], []
        for i, value in enumerate(values):
            if i and value == values[i - 1]:
                wave.append(".")
            elif scalar or value in ("x", "z"):
                wave.append(str(value))
            else:
                wave.append("=")
                data.append(str(value))
        signals.append({"name": name, "wave": "".join(wave), **({"data": data} if data else {})})
    return {"signal": signals}


def scalar_holds(lane):
    """Encode a held sampled level without adding an edge or removing a time slot."""
    if isinstance(lane, list):
        return [scalar_holds(item) for item in lane]
    if not isinstance(lane, dict) or not isinstance(lane.get("wave"), str):
        return lane
    previous = None
    symbols = []
    for symbol in lane["wave"]:
        symbols.append("." if symbol in ("0", "1") and symbol == previous else symbol)
        if symbol not in (".", "|"):
            previous = symbol
    return {**lane, "wave": "".join(symbols)}


def diagram_wave(diagram, ports):
    wave = diagram.get("wavejson", diagram.get("wave"))
    if wave is None:
        wave = wave_from_samples(diagram.get("samples"), ports)
        if "clock" in diagram:
            clk = diagram["clock"]
            edges = {"posedge": "p", "negedge": "n"}
            if not isinstance(clk, dict) or clk.get("edge") not in edges or not any(
                    p["name"] == clk.get("name") and p.get("kind") == "clock" for p in ports):
                raise ValueError("clock 轨迹须指向已声明时钟并指定 posedge/negedge")
            if clk["name"] in diagram["samples"][0]:
                raise ValueError("时钟轨迹重复，请选用 clock 或逐拍值")
            wave["signal"].insert(0, {"name": clk["name"], "wave": edges[clk["edge"]] + "." * (len(diagram["samples"]) - 1)})
    def has_lane(entries):
        return any((isinstance(item, dict) and isinstance(item.get("wave"), str) and item["wave"].strip())
                   or (isinstance(item, list) and has_lane(item)) for item in entries)
    if not isinstance(wave, dict) or not isinstance(wave.get("signal"), list) or not has_lane(wave["signal"]):
        raise ValueError(f"{diagram.get('id')}: WaveDrom 至少需要一条有采样值的信号")
    if not isinstance(diagram.get("ascii_waveform", ""), str):
        raise ValueError("ascii_waveform 应为多行字符串")
    return {**wave, "signal": scalar_holds(wave["signal"])}


def center_illustrations(markdown):
    lines = markdown.splitlines()
    result, fence, i = [], False, 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            fence = not fence
        if not fence and line.startswith("!["):
            result.extend(['<div align="center">', "", line, "", "</div>", ""])
        elif not fence and line.startswith("|") and i + 1 < len(lines) and re.fullmatch(r"[|: -]+", lines[i + 1]):
            cells = line.count("|") - 1
            result.extend([line, "|" + ":---:|" * cells])
            i += 2
            while i < len(lines) and lines[i].startswith("|"):
                result.append(lines[i])
                i += 1
            result.append("")
            continue
        else:
            result.append(line)
        i += 1
    return "\n".join(result).rstrip() + "\n"


def write_wave(root, name, scenario, wave, files, lines):
    relative = Path("waveforms") / (scenario + ".json")
    path = root / name / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(wave, ensure_ascii=False, indent=2)
    path.write_text(text + "\n", encoding="utf-8")
    files.append(path.relative_to(root).as_posix())
    renderer = shutil.which("wavedrom")
    if renderer:
        rendered = subprocess.run([renderer, "--input", path.name], cwd=path.parent,
                                  capture_output=True, timeout=30)
        if rendered.returncode or not rendered.stdout.lstrip().startswith(b"<svg"):
            raise ValueError(f"WaveDrom 渲染失败: {name}/{scenario}: {rendered.stderr.decode(errors='replace')}")
        try:
            ElementTree.fromstring(rendered.stdout)
        except ElementTree.ParseError as error:
            raise ValueError(f"无效 SVG: {name}/{scenario}: {error}") from error
        svg = path.with_suffix(".svg")
        svg.write_bytes(rendered.stdout)
        files.append(svg.relative_to(root).as_posix())
        lines.extend(["", f"![{scenario}]({relative.with_suffix('.svg').as_posix()})"])
    lines.extend(["", f"[WaveJSON]({relative.as_posix()})", ""])


def readable_value(value):
    if isinstance(value, dict):
        return "；".join(f"{key}：{readable_value(item)}" for key, item in value.items())
    if isinstance(value, list):
        return "、".join(readable_value(item) for item in value)
    return str(value)


def case_notes(case):
    """Describe observations at their actual sample cycles."""
    notes = []
    if case.get("parameters"):
        notes.append("本例配置为 " + "、".join(f"`{k}={v}`" for k, v in case["parameters"].items()) + "。")
        notes.append("")
    for check in case["checks"]:
        expected = "、".join(f"`{k}={v}`" for k, v in check["outputs"].items())
        notes.append(f"- 第 {check['cycle']} 拍应观察到 {expected}。")
    return ["", *notes, ""]


def write_case_wave(root, name, case, ports, files, lines):
    """Show input transitions and independent checks on a labelled event axis."""
    inputs = case["inputs"]
    checks = {}
    for check in case["checks"]:
        checks.setdefault(check["cycle"], {}).update(check["outputs"])
    cycles = sorted({0, len(inputs) - 1, *checks,
                     *(i for i in range(1, len(inputs)) if inputs[i] != inputs[i - 1])})
    inputs_seen = dict.fromkeys(k for row in inputs for k in row)
    outputs_seen = dict.fromkeys(k for values in checks.values() for k in values)
    widths = {p["name"]: p.get("width", 1) for p in ports}
    lanes = [(k, "输入 " + k, inputs) for k in inputs_seen]
    lanes += [(k, "预期 " + k, checks) for k in outputs_seen]
    lines.extend(["", "## 模型场景 " + case["id"], "",
                  f"共 {len(inputs)} 拍。图中列出输入变化和验收采样点，列间时长以拍号差为准。"
                  "预期输出只在指定拍有效，阴影表示该拍未指定检查值。"])
    if case.get("description"):
        lines.extend(["", str(case["description"])])
    first_change = next((i for i in cycles if i and inputs[i] != inputs[i - 1]), None)
    if first_change is not None:
        changed = [f"`{k}={v}`" for k, v in inputs[first_change].items()
                   if inputs[first_change - 1].get(k) != v]
        if changed:
            lines.extend(["", f"第 {first_change} 拍首次改变输入，" + "、".join(changed) + "。"])
    for offset in range(0, len(cycles), 8):
        section = cycles[offset:offset + 8]
        signals = [{"name": "拍号", "wave": "=" * len(section), "data": list(map(str, section))}]
        for signal, label, values in lanes:
            rows = []
            for i in section:
                sample = values[i] if values is inputs or i in values else {}
                value = sample.get(signal, "x")
                rows.append({label: readable_value(value) if type(value) not in (str, int) else value})
            lane = wave_from_samples(rows, [{"name": label, "width": widths.get(signal, 1)}])["signal"][0]
            signals.append(lane)
        scenario = f"cases/{identifier(case['id'])}-{offset // 8 + 1}"
        write_wave(root, name, scenario, {"signal": signals}, files, lines)
    lines.extend(case_notes(case))


def write_specs(modules, root):
    files = []
    for name, (module, ports) in modules.items():
        def cell(value):
            return str(value).replace("|", "\\|").replace("\n", " ")
        lines = ["# " + name, "", "## 模块功能", "", str(module.get("description", "")), ""]
        lines.extend(["## 代码注释语言", "", comment_language(module), ""])
        if (target := module.get("implementation_target")) and target.get("kind"):
            labels = {"kind": "目标", "vendor": "厂商", "family": "器件族", "part": "料号", "tool": "工具"}
            lines.extend(["## 实现目标", "", *[f"- {labels.get(k, k)}：{v}" for k, v in target.items() if v], ""])
        if module.get("bus_interfaces"):
            lines.extend(["", "## 总线接口契约", "", "| 接口 | 协议 | 角色 | 事务成立条件 | 配置及边界 |",
                          "|---|---|---|---|---|"])
            for interface in module["bus_interfaces"]:
                keys = ("name", "protocol", "role", "transfer")
                settings = {k:v for k,v in interface.items() if k not in keys}
                fields = [cell(interface[k]) for k in keys]
                fields.append(cell(readable_value(settings)) if settings else "—")
                lines.append("| " + " | ".join(fields) + " |")
        if "parameters" in module:
            lines.extend(["", "## 配置参数", ""])
            if module["parameters"]:
                lines.extend(["| 参数 | 默认值与范围 | 功能与硬件影响 |", "|---|---|---|"])
                for p in module["parameters"]:
                    bounds = f"{p.get('default', '')}（范围 {p.get('range', '')}）"
                    meaning = "。".join(str(p[k]) for k in ("meaning", "affects") if p.get(k))
                    lines.append(f"| {cell(p['name'])} | {cell(bounds)} | {cell(meaning)} |")
            else:
                lines.append("无可配置参数。")
        defaults = {p["name"]: p["default"] for p in module.get("parameters", [])}
        lines.extend(["", "## 信号接口", "", "| 信号 | 方向与位宽 | 功能及采样条件 |",
                      "|---|---|---|"])
        for port in ports:
            row = dict(port)
            if isinstance(row.get("width"), str) and row["width"].strip():
                bits = port_width(row["width"], defaults, f"{name}.{port['name']}")
                row["width"] = f"{row['width']}（默认 {bits} 位）"
            signature = " ".join(str(row[k]) for k in ("direction", "width") if k in row)
            timing = "，".join(f"{label} {row[k]}" for k, label in
                              (("kind", "类型"), ("domain", "时钟域"), ("event", "采样"), ("active", "有效值"))
                              if row.get(k))
            detail = "。".join(str(v) for v in (row.get("role"), row.get("condition"), timing) if v)
            lines.append(f"| {cell(row['name'])} | {cell(signature)} | {cell(detail)} |")
        if module.get("implementation"):
            lines.extend(["", "## 功能实现", ""])
            for i, block in enumerate(module["implementation"], 1):
                sources = ", ".join(block.get("inputs", [])) or "无外部输入"
                drives = ", ".join(block.get("drives", []))
                lines.append(f"{i}. **{block.get('block', '')}**（{block.get('kind', '')}）。输入：{sources}。"
                             f"{block.get('behavior', '')} 驱动或更新：{drives}。")
        captions = {"clock_reset":"时钟与复位", "cycle_behavior":"逐周期行为", "constraints":"约束",
                    "corner_cases":"边界情况", "verification_cases":"验证场景"}
        for field, caption in captions.items():
            if field in module:
                value = module[field]
                lines.extend(["", "## " + caption, ""])
                if isinstance(value, list):
                    lines.extend("- " + readable_value(item) for item in value)
                else:
                    lines.append(readable_value(value))
        cases = {c["id"]: c for c in module.get("model_cases", [])}
        linked = {d.get("model_case") for d in module.get("timing_diagrams", [])}
        for case in cases.values():
            if case["id"] not in linked:
                write_case_wave(root, name, case, ports, files, lines)
        diagrams = module.get("timing_diagrams")
        if not diagrams:
            raise ValueError(f"完整规格缺少 timing_diagrams: {name}")
        used = set()
        for diagram in diagrams:
            scenario = identifier(diagram["id"])
            wave = diagram_wave(diagram, ports)
            if scenario in used:
                raise ValueError(f"重复或无效的 WaveJSON: {name}/{scenario}")
            used.add(scenario)
            lines.extend(["", "## " + str(diagram.get("title", scenario)), ""])
            if diagram.get("feature"):
                lines.extend([f"**对应功能**　{diagram['feature']}", "",
                              f"**进入场景前**　{diagram['initial_state']}", "",
                              f"**施加的输入**　{diagram['input_condition']}", "",
                              f"**读图与效果**　{diagram['effect']}", ""])
            write_wave(root, name, scenario, wave, files, lines)
            if diagram.get("model_case") in cases:
                lines.extend(case_notes(cases[diagram["model_case"]]))
            if diagram.get("ascii_waveform"):
                lines.extend(["", "```text", diagram["ascii_waveform"], "```"])
        path = root / name / (name + "_spec.md")
        path.write_text(center_illustrations("\n".join(lines)), encoding="utf-8")
        files.append(path.relative_to(root).as_posix())
    return files


if __name__ == "__main__":
    import sys
    from verilog_generator.__main__ import main
    sys.exit(main(["write-spec", *sys.argv[1:]]))
