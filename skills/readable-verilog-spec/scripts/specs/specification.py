"""以确认的模块规格生成 Markdown 与 WaveJSON。"""
import json
from itertools import combinations
from pathlib import Path
import re
import shutil
import subprocess
from xml.etree import ElementTree
from verilog_generator.specs.parameter_names import config_name


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_$]*", value):
        raise ValueError(f"不支持的模块或场景名: {value!r}")
    return value


def integer_value(width, parameters, where):
    """按 Verilog 常量语义计算参数默认值或位宽，允许参数为零或负数。"""
    if type(width) is int:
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
        if isinstance(value, SVInt) and not value.hasUnknown:
            return int(value)
    raise ValueError(f"{where}: {width!r} 不是确定的整数表达式")


def parameter_value(value, parameters, where):
    """Compare Verilog integer expressions, real constants and packed string literals."""
    if isinstance(value, str):
        value = value.strip()
        if re.fullmatch(r'"(?:[^"\\]|\\.)*"', value):
            from pyslang import ast, syntax
            return int(ast.ScriptSession().evalExpression(syntax.SyntaxTree.fromText(value).root).value)
        if re.fullmatch(r"[+-]?(?:\d+\.\d+(?:[eE][+-]?\d+)?|\d+[eE][+-]?\d+)", value):
            value = float(value)
    if type(value) is float:
        import math
        if not math.isfinite(value):
            raise ValueError(f"{where}: 实数参数必须为有限值")
        return value
    return integer_value(value, parameters, where)


def port_width(width, parameters, where):
    bits = integer_value(width, parameters, where)
    if bits > 0:
        return bits
    raise ValueError(f"{where}: 位宽 {width!r} 在本配置下不是确定的正整数")


def interface_summary(modules):
    """按模块提供本次待确认的接口；固定值与默认展开宽度使用同一求值器。"""
    result = []
    for name, (module, ports) in modules.items():
        parameters = module.get("parameters") or []
        defaults = {p["name"]: p.get("default") for p in parameters if isinstance(p, dict) and "name" in p}
        pins = []
        interfaces = module.get("bus_interfaces", [])
        protocols = ({str(item.get("protocol", "")).casefold() for item in interfaces if isinstance(item, dict)}
                     if isinstance(interfaces, list) else set())
        for port in ports:
            row = dict(port)
            direction = {"input": "i", "output": "o", "inout": "io"}.get(port.get("direction"))
            if protocols == {"uart"} and direction:
                short = re.fullmatch(r"(?:(?:i|o|io)_)?(?:uart_)?((?:rx|tx)(?:_\w+)?)", port["name"], re.I)
                if short:
                    suggested = f"{direction}_uart_{short[1].lower()}"
                    if suggested != port["name"]:
                        row["suggested_protocol_name"] = suggested
            try:
                row["default_bits"] = port_width(port.get("width"), defaults, f"{name}.{port['name']}")
            except ValueError as error:
                row.update(default_bits=None, width_issue=str(error))
            pins.append(row)
        result.append({"module": name, "interfaces": module.get("bus_interfaces", []), "parameters": parameters,
                       "ports": pins})
    return result


TARGET_KINDS = ("fpga", "asic", "simulation")


ICARUS_NAMES = {"iverilog", "icarus", "icarus verilog"}
NO_SYNTHESIS = {"无需综合", "不综合", "none"}


def external_simulator(target):
    name = target.get("simulator", "").strip()
    return name if name.casefold() not in ICARUS_NAMES else ""


def synthesis_tool(target):
    name = target.get("tool", "").strip()
    return name if name.casefold() not in NO_SYNTHESIS else ""


def tool_location_questions(target):
    """Ask for the actual tool name and the run-host location of each external selection."""
    questions = []
    for key, label, built_in in (("simulator", "仿真", ICARUS_NAMES),
                                 ("tool", "综合", NO_SYNTHESIS)):
        name = target.get(key, "").strip()
        if not name or name.casefold() in built_in:
            continue
        if name.casefold() in {"其他", "other", "custom"}:
            questions.append({"name": f"implementation_target.{key}", "question": f"您选择了其他{label}软件，请填写实际软件名称。"})
        location = target.get(key + "_path", "").strip()
        if not ("/" in location or "\\" in location):
            questions.append({"name": f"implementation_target.{key}_path",
                              "question": f"您选择了{label}软件 {name}，请填写运行主机上的安装目录或可执行文件路径；远程工具请同时注明主机。"})
    return questions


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


def check_fpga_target(target):
    """Reject a contradictory pair only when both entries are independently catalogued."""
    if target.get("kind") != "fpga":
        return
    from verilog_generator.devices.catalog import lookup
    fields = {k: target[k] for k in ("vendor", "family", "part") if target.get(k)}
    for a, b in combinations(fields, 2):
        pair = {a: fields[a], b: fields[b]}
        if lookup(**pair, detail=False)["status"] != "unmatched_target":
            continue
        if all(lookup(**{k: v}, detail=False)["status"] in ("select_family", "family_reference", "ambiguous_target")
               for k, v in pair.items()):
            raise ValueError(f"FPGA 目标冲突：{a}={fields[a]} 与 {b}={fields[b]} 不相容，请核对工程目标")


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


def create_draft(names, destination, target=None, language="Chinese", simulator=None, synthesis_tool=None):
    if len(set(names)) != len(names):
        raise ValueError("同一规格中的模块名须唯一")
    template = Path(__file__).with_name("templates") / "module-spec.json"
    example = json.loads(template.with_name("sample-register.json").read_bytes())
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
            del module["input_defaults"]
            del module["schema"]
            del module["implementation_target"]
            del module["comment_language"]
            # Only model_top owns the project cases; other modules can supply local samples.
            diagram = module["timing_diagrams"][0]
            del diagram["signals"], diagram["model_case"]
            diagram["samples"] = []
        doc = {"schema": "readable-verilog-spec", "modules": modules, "model_top": "", "input_defaults": {}, "model_cases": cases}
    doc["implementation_target"] = {key: value for key, value in
                                    (("kind", target), ("simulator", simulator), ("tool", synthesis_tool)) if value}
    doc["comment_language"] = comment_language({"comment_language": language})
    implementation_target(doc)
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("x", encoding="utf-8") as handle:
        handle.write(json.dumps(doc, ensure_ascii=False, indent=2) + "\n")
    return {"passed": True, "draft": str(destination), "modules": names,
            "authoring": {
                "references": "按 IEEE 编号制在正文首次引用处写 [1]，description 的 ## 参考资料 下每项独占一行。"
                              "论文给完整出处，GitHub 给可点击的仓库 URL，手册和标准按类型著录。没有来源不编造。",
                "ports": "每个信号一条。width 是位数或 C_ 参数表达式。direction=input/output/inout，kind=clock/reset/data/control/status，"
                         "domain=时钟端口名或 comb/async/external，event=posedge/negedge/both_edges/level/async，active=high/low/both/data。"
                         "role 写用途，condition 写采样或观察时机、成立条件和无效时的处理，注明关联信号。",
                "implementation": "kind=combinational/sequential/instance。inputs、drives 为信号名数组，behavior 写采样条件、优先级与可见拍。"
                                  "计算块用多行 Markdown 写公式、计算分解和伪代码。流水线在伪代码首行注释总级数，逐级注释级号和职责，"
                                  "说明沿前取值、并行更新及数据和控制对齐。纯组合逻辑注明无流水线。",
                "bus_interfaces": [{"name": "cfg", "protocol": "AXI4-Lite", "role": "subordinate",
                                   "transfer": "AR 和 R 各自在 VALID 与 READY 同拍为高时握手", "clock": "i_clk"}],
                "parameters": "default 可填 JSON 整数、Verilog 数值字符串（如 32'h0000_1000）或引用 C_ 参数的表达式。width 表示位数。",
                "implementation_target": "工程顶层 kind=fpga/asic/simulation；simulator=iverilog。指定外部仿真器填 simulator_path，综合器用 tool 和 tool_path。",
                "example": example,
                "usage": "示例名和值替换为本设计事实。先写 model_cases，再按 model_case 和 signals 引用作图；"
                         "长图用 start_cycle 和 cycles 截取。未设输出检查点的拍显示为阴影。多模块将场景放在工程顶层并填写 model_top，"
                         "其他模块的独立图使用 samples 或 wavejson。checks.outputs 逐项填写按需求和采样时刻独立推出的期望常量。组装 JSON 可循环展开端口；禁止先仿真 DUT 或临时行为模型再把输出回填为期望。"}}


def case_diagram(diagram, cases, ports, where):
    """Project an existing stimulus and its independent checks onto ordered waveform lanes."""
    if any(k in diagram for k in ("samples", "wavejson", "wave")):
        raise ValueError(f"{where}: signals 引用场景时不能同时指定 samples 或 wavejson")
    case = next((c for c in cases if isinstance(c, dict) and c.get("id") == diagram.get("model_case")), None)
    if not case or not isinstance(case.get("inputs"), list):
        raise ValueError(f"{where}.model_case: 请绑定本模块的有效模型场景")
    pins = diagram["signals"]
    directions = {p["name"]: p["direction"] for p in ports}
    if (not isinstance(pins, list) or not pins or not all(isinstance(p, str) and p in directions for p in pins)
            or len(set(pins)) != len(pins)):
        raise ValueError(f"{where}.signals: 须按显示顺序列出不重复的实际端口名")
    inputs = case["inputs"]
    start = diagram.get("start_cycle", 0)
    if type(start) is not int or not 0 <= start < len(inputs):
        raise ValueError(f"{where}.start_cycle: 起始拍超出场景")
    count = diagram.get("cycles", len(inputs) - start)
    if type(count) is not int or count < 1 or start + count > len(inputs):
        raise ValueError(f"{where}.cycles: 波形窗口超出场景")
    checks = {}
    for row in case.get("checks", []):
        if not isinstance(row, dict) or type(row.get("cycle")) is not int or not isinstance(row.get("outputs"), dict):
            raise ValueError(f"{where}.model_case: 检查点需要 cycle 和 outputs")
        checks.setdefault(row["cycle"], {}).update(row["outputs"])
    samples = []
    observed = False
    for i in range(start, start + count):
        if not isinstance(inputs[i], dict):
            raise ValueError(f"{where}.model_case: 第 {i} 拍输入须为对象")
        expected = checks.get(i, {})
        values = {}
        for pin in pins:
            if directions[pin] != "input" and pin in expected:
                values[pin] = expected[pin]
                observed = True
            else:
                values[pin] = inputs[i].get(pin, "x") if directions[pin] != "output" else "x"
        samples.append(values)
    if not observed:
        raise ValueError(f"{where}.signals: 所选窗口须包含至少一个所列输出的独立检查点")
    return {**diagram, "start_cycle": start, "samples": samples}


def wave_window(diagram, total):
    count = len(diagram["samples"])
    start = diagram.get("start_cycle", 0)
    if (type(start) is not int or start < 0 or start + count > total
            or ("start_cycle" not in diagram and count != total)):
        raise ValueError(f"{diagram['model_case']} 波形与模型激励拍数不同或窗口越界："
                         f"start_cycle={start!r}，samples={count}，inputs={total}；节选须注明起始拍")
    return range(start, start + count)


def expand_case_inputs(case, where, defaults=None):
    """Expand changes into the per-cycle interface used by models and waveform rendering."""
    if not isinstance(case, dict) or "input_changes" not in case:
        return case
    changes, cycles = case["input_changes"], case.get("cycles")
    if "inputs" in case or type(cycles) is not int or cycles < 1 or not isinstance(changes, list) or not changes:
        raise ValueError(f"{where}: input_changes 需要正整数 cycles 和非空变化表，不能同时填写 inputs")
    snapshots = []
    previous, signals = -1, defaults or {}
    for index, change in enumerate(changes):
        at = change.get("cycle") if isinstance(change, dict) else None
        values = change.get("set") if isinstance(change, dict) else None
        if (type(at) is not int or not previous < at < cycles or (index == 0 and at != 0)
                or not isinstance(values, dict)):
            raise ValueError(f"{where}.input_changes[{index}]: 起始拍为 0，后续拍号须严格递增且小于 cycles；set 须为对象")
        if index and values.keys() - signals.keys():
            missing = {key for row in changes if isinstance(row, dict) and isinstance(row.get("set"), dict)
                       for key in row["set"] if key not in signals}
            raise ValueError(f"{where}.input_changes[{index}] 第 {at} 拍引用未初始化的输入：{', '.join(sorted(missing))}。"
                             "只补本场景第 0 拍 set 或顶层共享 input_defaults 的实际初值，保留后续激励和检查点。")
        signals = {**signals, **values}
        snapshots.append((at, signals))
        previous = at
    inputs = []
    for index, (at, values) in enumerate(snapshots):
        stop = snapshots[index + 1][0] if index + 1 < len(snapshots) else cycles
        inputs.extend(values.copy() for _ in range(at, stop))
    return {**{k: v for k, v in case.items() if k not in ("cycles", "input_changes")}, "inputs": inputs}


def parameter_name_issues(document):
    """Report every nonempty public configuration name that violates C_UPPER_CASE."""
    issues = []
    modules = document.get("modules", [document])
    for i, module in enumerate(modules if isinstance(modules, list) else []):
        params = module.get("parameters") if isinstance(module, dict) else None
        prefix = f"modules[{i}]." if "modules" in document else ""
        for j, param in enumerate(params if isinstance(params, list) else []):
            name = param.get("name") if isinstance(param, dict) else None
            wanted = config_name(name)
            if name in (None, "") or name == wanted:
                continue
            fact = f"配置参数 {name!r} 须采用 C_ 前缀及大写功能名（C_XXXX）"
            if wanted:
                fact += f"，建议 {wanted}；同步修改默认值表达式、端口位宽和参数覆盖中的引用"
            issues.append({"paths": [f"{prefix}parameters[{j}].name"], "owner": "spec", "fact": fact})
        cases = module.get("model_cases", [])
        case_prefix = prefix
        if "modules" in document and module.get("name") == document.get("model_top", module.get("name") if len(modules) == 1 else None):
            cases, case_prefix = document.get("model_cases", []), ""
        declared = {p["name"] for p in (params if isinstance(params, list) else [])
                    if isinstance(p, dict) and isinstance(p.get("name"), str)}
        for j, case in enumerate(cases if isinstance(cases, list) else []):
            overrides = case.get("parameters") if isinstance(case, dict) else None
            for key in overrides if isinstance(overrides, dict) else ():
                if key not in declared:
                    issues.append({"paths": [f"{case_prefix}model_cases[{j}].parameters.{key}"], "owner": "spec",
                                   "fact": f"参数覆盖 {key!r} 未在模块配置参数表中声明；请与 C_XXXX 声明同步"})
    return issues


def value_issues(document):
    """Collect invalid block kinds and mismatched bound wave lengths in one pass."""
    issues = parameter_name_issues(document)
    modules = document.get("modules", [document])
    if not isinstance(modules, list):
        return issues
    for i, module in enumerate(modules):
        if not isinstance(module, dict):
            continue
        prefix = f"modules[{i}]." if "modules" in document else ""
        blocks = module.get("implementation")
        for j, block in enumerate(blocks if isinstance(blocks, list) else []):
            if isinstance(block, dict) and block.get("kind") and block["kind"] not in ("combinational", "sequential", "instance"):
                issues.append({"paths": [f"{prefix}implementation[{j}].kind"], "owner": "spec",
                               "fact": f"实际 {block['kind']!r}；允许 combinational、sequential、instance"})
        cases = module.get("model_cases", [])
        if "modules" in document and module.get("name") == document.get("model_top", module.get("name") if len(modules) == 1 else None):
            cases = document.get("model_cases", [])
        counts = {}
        for case in cases if isinstance(cases, list) else []:
            if isinstance(case, dict) and isinstance(case.get("id"), str):
                if isinstance(case.get("inputs"), list):
                    counts[case["id"]] = len(case["inputs"])
                elif "input_changes" in case and type(case.get("cycles")) is int:
                    counts[case["id"]] = case["cycles"]
        waves = module.get("timing_diagrams")
        for j, wave in enumerate(waves if isinstance(waves, list) else []):
            if not isinstance(wave, dict) or not isinstance(wave.get("model_case"), str):
                continue
            label, samples = wave["model_case"], wave.get("samples")
            if isinstance(samples, list) and samples and label in counts:
                try:
                    wave_window(wave, counts[label])
                except ValueError as error:
                    issues.append({"paths": [f"{prefix}timing_diagrams[{j}].samples"], "owner": "spec", "fact": str(error)})
    return issues


def valid_when_rules(ports):
    outputs = {p["name"]: p for p in ports if p.get("direction") in ("output", "inout")}
    rules = {}
    for pin in ports:
        if "valid_when" not in pin:
            continue
        name, rule = pin["name"], pin["valid_when"]
        guard = rule.get("port") if isinstance(rule, dict) else None
        if (name not in outputs or not isinstance(guard, str) or guard not in outputs
                or "valid_when" in outputs[guard] or outputs[guard].get("width", 1) not in (1, "1")
                or type(rule.get("equals")) is not int or rule["equals"] not in (0, 1)):
            raise ValueError(f"{name}.valid_when 需要无条件比较的 1 位输出 port 和整数 equals (0/1)")
        rules[name] = (guard, rule["equals"])
    return rules


def draft_issues(document):
    """Group blank draft fields for repair; the contract validator decides acceptance."""
    issues = value_issues(document)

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
                    if key == "timing_diagrams" and not (row.get("signals") or row.get("samples") or row.get("wavejson")):
                        issues.append({"paths": [at + "signals", at + "samples", at + "wavejson"], "fact": "引用场景的实际端口作图，或提供独立波形", "owner": "spec"})
    cases = document.get("model_cases")
    if not isinstance(cases, list) or not cases:
        issues.append({"paths": ["model_cases"], "fact": "独立验收场景、激励和关键拍期望", "owner": "spec"})
    else:
        for i, case in enumerate(cases):
            if isinstance(case, dict):
                fields = "id cycles input_changes checks" if "input_changes" in case else "id inputs checks"
                missing(case, f"model_cases[{i}].", fields, "场景名、逐拍输入和验收点", "spec")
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
            if "start_cycle" in diagram and (not samples or not diagram.get("model_case")):
                raise ValueError(f"{name}/{scenario}: start_cycle 需要绑定 model_case 和 samples")
            if samples:
                visible = {p["name"] for p in ports if p["direction"] in ("output", "inout")}
                if visible and not visible.intersection(samples[0]):
                    raise ValueError(f"{name}/{scenario}: 示例要展示实际输出波形")
            if "model_case" in diagram:
                case = next((c for c in module.get("model_cases", []) if c.get("id") == diagram["model_case"]), None)
                if not case:
                    raise ValueError(f"{name}/{scenario}: 找不到模型场景 {diagram['model_case']}")
                if samples:
                    window = wave_window(diagram, len(case["inputs"]))
                    anchors = [(i, case["inputs"][i]) for i in window]
                    anchors.extend((c["cycle"], c["outputs"]) for c in case["checks"])
                    for i, values in anchors:
                        if type(i) is not int or not 0 <= i < len(case["inputs"]):
                            raise ValueError(f"{name}/{scenario}: 无效拍号 {i}")
                        if i not in window:
                            continue
                        for pin, value in values.items():
                            if pin in samples[i - window.start] and samples[i - window.start][pin] != value:
                                raise ValueError(f"{name}/{scenario}: 第 {i} 拍 {pin} 与模型场景不一致")


def check_stimulus(case, module, ports, where):
    """Check dense and expanded stimuli, including cycles outside diagram windows."""
    parameters = {p["name"]: p["default"] for p in module.get("parameters", [])}
    parameters.update(case.get("parameters", {}))
    pins = {p["name"]: p for p in ports}
    widths = {}

    def check_row(row, location, direction):
        if not isinstance(row, dict):
            raise ValueError(f"{location} 应为端口取值对象")
        for pin, value in row.items():
            field = f"{location}.{pin}"
            if pin not in pins or pins[pin]["direction"] not in (direction, "inout"):
                raise ValueError(f"{field} 不是 {direction} 或 inout 端口")
            if pin not in widths:
                widths[pin] = port_width(pins[pin].get("width", 1), parameters, field)
            bits = widths[pin]
            if type(value) is int:
                # With no signedness declaration allow both bit patterns and signed notation.
                signed = pins[pin].get("signed")
                needed = (~value).bit_length() + 1 if value < 0 else value.bit_length() + (signed is True)
                if needed > bits or (value < 0 and signed is False):
                    raise ValueError(f"{field}={value} 超出 {bits} 位端口范围")
            elif not (isinstance(value, str) and re.fullmatch(r"[01xXzZ](?:_?[01xXzZ])*", value)
                      and len(value.replace("_", "")) <= bits):
                raise ValueError(f"{field} 需要 {bits} 位内的整数或四态位串")

    for cycle, row in enumerate(case["inputs"]):
        check_row(row, f"{where}.inputs[{cycle}]", "input")
    for i, check in enumerate(case.get("checks", [])):
        check_row(check["outputs"], f"{where}.checks[{i}].outputs", "output")


def load_spec(path, *, check_contract=True):
    document = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(document, dict):
        raise ValueError("规格顶层应为 JSON 对象")
    target = implementation_target(document)
    if check_contract:
        check_fpga_target(target)
    if check_contract and (missing := tool_location_questions(target)):
        raise ValueError(" ".join(item["question"] for item in missing))
    language = comment_language(document)
    modules = document.get("modules", [document])
    if not isinstance(modules, list) or not modules:
        raise ValueError("规格必须包含模块")
    result = {}
    stimulus_errors = []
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
        if check_contract and isinstance(item.get("model_cases"), list):
            defaults = document.get("input_defaults", {}) if name == document.get("model_top", name if len(modules) == 1 else None) else {}
            inputs = {p["name"] for p in ports if p.get("direction") in ("input", "inout")}
            if not isinstance(defaults, dict) or defaults.keys() - inputs:
                raise ValueError(f"{name}.input_defaults 须为实际输入端口到初始值的映射")
            cases = []
            for i, case in enumerate(item["model_cases"]):
                try:
                    cases.append(expand_case_inputs(case, f"{name}.model_cases[{i}]", defaults))
                except ValueError as error:
                    stimulus_errors.append(str(error))
            item = {**item, "model_cases": cases}
        diagrams = item.get("timing_diagrams")
        if check_contract and not stimulus_errors and isinstance(diagrams, list):
            item = {**item, "timing_diagrams": [
                case_diagram(d, item.get("model_cases", []), ports, f"{name}.timing_diagrams[{i}]")
                if isinstance(d, dict) and "signals" in d else d for i, d in enumerate(diagrams)]}
        if target:
            item = {**item, "implementation_target": target}
        if "modules" in document and "comment_language" in item:
            raise ValueError("多个模块共用工程顶层的 comment_language")
        result[name] = ({**item, "comment_language": language}, ports)
    if check_contract:
        if stimulus_errors:
            raise ValueError("\n".join(stimulus_errors))
        for _, ports in result.values():
            valid_when_rules(ports)
        modern = document.get("schema") == "readable-verilog-spec"
        issues = value_issues(document) if modern else parameter_name_issues(document)
        if issues:
            raise ValueError("\n".join(f"{issue['paths'][0]}: {issue['fact']}" for issue in issues))
        if modern:
            validate_contract(result)
        for name, (module, ports) in result.items():
            for i, case in enumerate(module.get("model_cases", [])):
                check_stimulus(case, module, ports, f"{name}.model_cases[{i}]")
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
        if len(diagram["samples"]) <= 6:
            wave["config"] = {"hscale": 2}
        wave["head"] = {"tick": diagram.get("start_cycle", 0)}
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


def center_tables(markdown):
    lines = markdown.splitlines()
    result, fence, i = [], False, 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            fence = not fence
        if not fence and line.startswith("|") and i + 1 < len(lines) and re.fullmatch(r"[|: -]+", lines[i + 1]):
            cells = line.count("|") - 1
            rule = "|" + ":---:|" * cells
            if line.startswith("| 信号名称 |"):
                rule = "|:---:|:---:|:---:|:---|"
            result.extend([line, rule])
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


def write_wave(root, name, scenario, wave, files, lines, caption=None):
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
    if caption:
        lines.extend(["", caption])
    lines.extend(["", f"[WaveJSON]({relative.as_posix()})", ""])


def readable_value(value):
    if isinstance(value, dict):
        return "；".join(f"{key}：{readable_value(item)}" for key, item in value.items())
    if isinstance(value, list):
        return "、".join(readable_value(item) for item in value)
    return str(value)


def write_case_wave(root, name, case, ports, files, lines, figure):
    """Illustrate one check and the stimulus around it; the full case stays available as data."""
    inputs = case["inputs"]
    checks = {}
    for check in case["checks"]:
        checks.setdefault(check["cycle"], {}).update(check["outputs"])
    if not inputs or not checks or any(type(i) is not int or not 0 <= i < len(inputs) for i in checks):
        raise ValueError(f"{case['id']}: 需要非空输入和范围内的独立检查拍")
    previous = {}
    anchor = min(checks)
    for cycle, outputs in sorted(checks.items()):
        changes = [k for k, value in outputs.items() if k in previous and value != previous[k]]
        if changes:
            anchor = cycle
            break
        previous.update(outputs)
    anchor = case.get("illustrate_cycle", anchor)
    if type(anchor) is not int or anchor not in checks:
        raise ValueError(f"{case['id']}: illustrate_cycle 必须是本例的一个检查拍")

    events = sorted({0, len(inputs) - 1, *checks,
                     *(i + 1 for i in checks if i + 1 < len(inputs)),
                     *(i for i in range(1, len(inputs)) if inputs[i] != inputs[i - 1])})
    at = events.index(anchor)
    start = max(0, min(at - 3, len(events) - 6))
    section = events[start:start + 6]
    # Prefer input changes nearest the observation, then show context for a steady stimulus.
    before = [i for i in reversed(section) if 0 < i <= anchor]
    changed = [(i, k) for i in before for k in inputs[i] if inputs[i].get(k) != inputs[i-1].get(k)]
    input_pins = list(dict.fromkeys([k for _, k in changed] + list(inputs[anchor])))[:3]
    expected = checks[anchor]
    previous = {k: v for i in sorted(checks) if i < anchor for k, v in checks[i].items()}
    output_pins = sorted(expected, key=lambda k: not (k in previous and previous[k] != expected[k]))[:3]
    widths = {p["name"]: p.get("width", 1) for p in ports}
    signals = [{"name": "拍号", "wave": "=" * len(section), "data": list(map(str, section))}]
    for direction, pins in (("输入", input_pins), ("预期", output_pins)):
        for pin in pins:
            label = direction + " " + pin
            samples = []
            for i in section:
                row = inputs[i] if direction == "输入" else checks.get(i, {})
                value = row.get(pin, "x")
                samples.append({label: value if type(value) in (int, str) else readable_value(value)})
            signals.extend(wave_from_samples(samples, [{"name": label, "width": widths.get(pin, 1)}])["signal"])
    title = "、".join(output_pins) + " 的输出检查"
    lines.extend(["", "### " + title, ""])
    if case.get("description"):
        lines.extend([str(case["description"]), ""])
    if case.get("parameters"):
        lines.extend(["- 配置：" + "、".join(f"`{k}={v}`" for k, v in case["parameters"].items()) + "。"])
    stimulus_cycle = changed[0][0] if changed else anchor
    pins = [k for i, k in changed if i == stimulus_cycle][:3] or input_pins
    stimulus = "、".join(f"`{k}={readable_value(inputs[stimulus_cycle][k])}`" for k in pins)
    prior = next((i for i in sorted(checks, reverse=True) if i < anchor and i in section
                  and any(k in checks[i] and checks[i][k] != expected[k] for k in output_pins)), None)
    outcome = "、".join(f"`{k}={readable_value(expected[k])}`" for k in output_pins)
    if stimulus:
        lines.extend([f"- 输入：第 {stimulus_cycle} 拍，{stimulus}。", ""])
    caption = f"**图 {figure}　{title}**\n\n第 {anchor} 拍应观察到 {outcome}。"
    if prior is not None:
        baseline = "、".join(f"`{k}={readable_value(checks[prior][k])}`" for k in output_pins
                            if k in checks[prior] and checks[prior][k] != expected[k])
        caption += f"对照第 {prior} 拍：{baseline}。"
    if case.get("effect"):
        caption += " " + str(case["effect"])
    write_wave(root, name, f"cases/{identifier(case['id'])}-1", {"signal": signals}, files, lines, caption)


def prose_points(text):
    """Separate explicit numbered steps or long Chinese prose while preserving its wording."""
    if not isinstance(text, str) or "\n" in text:
        return [str(text)]
    steps = re.split(r"(?<=[：:。；;])\s*(?=[(（]\d+[)）]\s*)", text)
    if len(steps) >= 3:
        return [steps[0], "", *["- " + step for step in steps[1:]]]
    sentences = re.split(r"(?<=。)(?=[^”’」』])", text)
    if len(text) > 160 and len(sentences) >= 3:
        return ["- " + sentence for sentence in sentences if sentence]
    return [text]


def reference_list(text, body):
    """Validate the local IEEE reference style without resolving or inventing metadata."""
    entries = []
    for line in text.splitlines():
        if not line.strip():
            continue
        item = re.fullmatch(r"\[(\d+)\]\s+(.+)", line.strip())
        index = len(entries) + 1
        if not item or item[1] != str(index):
            raise ValueError(f"参考资料须按首次引用顺序逐行编号，当前应为 [{index}]")
        entry = item[2].strip()
        year = re.search(r"(?<!\d)(?:19|20)\d\d(?!\d)", re.sub(r"https?://\S+|10\.\d{4,9}/\S+", "", entry))
        url = re.search(r"https?://[^\s<>]+", entry)
        paper = re.search(r"\b(?:vol\.|in Proc\.|doi:\s*10\.)|期刊论文|会议论文", entry, re.I)
        if re.search(r"github", entry, re.I) and not paper:
            repo = re.search(r"https://github\.com/[a-z0-9-]+/[a-z0-9_.-]+(?=[/#?\s>)]|$)", entry, re.I)
            if not repo or not year or "[Online]" not in entry or "Available:" not in entry:
                raise ValueError(f"参考资料 [{index}] 须含软件著录及完整 GitHub 仓库链接 https://github.com/owner/repo")
        if not year or entry.count(",") < 2 or re.search(r"\b(?:TODO|TBD)\b|待确认|待填写", entry, re.I):
            raise ValueError(f"参考资料 [{index}] 请补齐作者或机构、题名、出处和年份")
        if paper and not re.search(r'^.+?,\s*[“"][^”"]+[”"]\s*,?\s+(?!vol\.|no\.|pp\.|doi:)[^,]+,', entry, re.I):
            raise ValueError(f"参考资料 [{index}] 论文需作者、带引号的题名、期刊名或会议名及出版信息")
        if not paper and not url and not re.search(r"\*[^*]+\*|标准|内部文档|内部数据|手册|技术报告", entry):
            raise ValueError(f"参考资料 [{index}] 论文需完整著录，其他文档请写明题名、来源和文档类型")
        if "[Online]" in entry and (not url or "Available:" not in entry):
            raise ValueError(f"参考资料 [{index}] 在线资料需 Available: 和可定位的 URL")
        # Angle brackets make bare online locations clickable in both Markdown converters.
        entry = re.sub(r"(Available:\s+)(https?://\S+)$", r"\1<\2>", entry)
        entries.append(f"[{index}] {entry}")

    # Mask code, equations, indexed signals and Markdown links before reading citations.
    prose = re.sub(r"(?ms)^```.*?^```[ \t]*$|`[^`\n]*`|\$\$.*?\$\$|\$[^$\n]+\$", "", body)
    cited = [int(n) for n in re.findall(r"(?<![a-zA-Z0-9_$])\[(\d+)\](?!\()", prose)]
    if list(dict.fromkeys(cited)) != list(range(1, len(entries) + 1)):
        raise ValueError("正文与参考资料编号不一致。按首次出现依次标注 [1]、[2]，重复引用沿用原号")
    return "\n\n".join(entries)


def architecture(blocks):
    """One SVG row per declared functional block. Matching signal names link rows."""
    import textwrap
    from xml.sax.saxutils import escape

    elements = []
    y = 12
    for block in blocks:
        labels = [", ".join(block.get("inputs", [])) or "—", block["block"],
                  ", ".join(block.get("drives", [])) or "—"]
        rows = [textwrap.wrap(label, 13 if i == 1 else 22) for i, label in enumerate(labels)]
        height = max(58, 22 * max(map(len, rows)) + 20)
        middle = y + height / 2
        for i, texts in enumerate(rows):
            x = 12 + 300 * i
            bg = "#ededed" if i == 1 else "white"
            elements.append(f'<rect x="{x}" y="{y}" width="260" height="{height}" fill="{bg}" stroke="black"/>')
            for j, line in enumerate(texts):
                baseline = middle + (j - (len(texts) - 1) / 2) * 22 + 6
                elements.append(f'<text x="{x + 130}" y="{baseline}" text-anchor="middle" '
                                f'font-family="Microsoft YaHei" font-size="17">{escape(line)}</text>')
            if i < 2:
                elements.append(f'<path d="M{x+260} {middle}h37" stroke="black" stroke-width="2"/>'
                                f'<path d="M{x+299} {middle}l-10 -5v10z" fill="black"/>')
        y += height + 12
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="884" height="{y}" viewBox="0 0 884 {y}">'
            + "".join(elements) + "</svg>")


def write_specs(modules, root):
    files = []
    for name, (module, ports) in modules.items():
        def cell(value):
            return str(value).replace("|", "\\|").replace("\n", " ")
        description = str(module.get("description", ""))
        title = name
        if description.startswith("# ") and "\n" in description:
            heading, _, description = description.partition("\n")
            title = f"{heading[2:].strip()}　{name}"
        # Optional authored sections use Markdown in the existing description field.
        parts = re.split(r"(?m)^## (引言|模块概述|结论|参考资料|修订记录)[ \t]*\r?$", description)
        sections = dict(zip(parts[1::2], (part.strip() for part in parts[2::2])))
        description = sections.get("模块概述", parts[0])
        lines = ["# " + title, ""]
        if sections.get("修订记录"):
            lines.extend(["## 修订记录", "", sections["修订记录"], ""])
        opening = sections.get("引言") or f"本文规定 {name} 的接口、数据处理与验收条件，供 RTL 实现、仿真和模块集成使用。"
        lines.extend(["## 引言", "", opening, "", "## 模块概述", "", "### 功能描述", ""])
        intro, marker, metrics = description.partition("\n### 主要技术指标\n")
        lines.extend([*prose_points(intro.strip()), ""])
        if not marker:
            # Older specs have no authored metrics. Report only declared data widths.
            rows = []
            for direction, label in (("input", "输入"), ("output", "输出")):
                widths = dict.fromkeys(str(p["width"]) for p in ports
                                       if p.get("kind") == "data" and p.get("direction") == direction and "width" in p)
                if widths:
                    rows.append(f"| {label}数据位宽 | {cell('、'.join(widths))} bit |")
            if rows:
                metrics = "\n".join(["| 项目 | 技术指标 |", "|---|---|", *rows])
        table = 0
        if metrics.strip():
            table += 1
            lines.extend(["### 主要技术指标", "", f"**表 {table}　主要技术指标**", "", metrics.strip(), ""])
        if target := module.get("implementation_target"):
            labels = {"kind": "目标", "vendor": "厂商", "family": "器件族", "part": "料号", "tool": "综合软件",
                      "tool_path": "综合软件位置", "simulator": "仿真软件", "simulator_path": "仿真软件位置"}
            lines.extend(["### 实现目标", "", *[f"- {labels.get(k, k)}：{v}" for k, v in target.items() if v], ""])
        blocks = module.get("implementation", [])
        figure = 0
        if blocks:
            lines.extend(["### 总体架构", "", "图中从左至右依次为输入信号、功能块和更新对象。同名信号表示同一条连接。", ""])
            for start in range(0, len(blocks), 4):
                figure += 1
                image = root / name / f"architecture-{figure}.svg"
                image.parent.mkdir(parents=True, exist_ok=True)
                image.write_text(architecture(blocks[start:start + 4]), encoding="utf-8")
                files.append(image.relative_to(root).as_posix())
                lines.extend([f"![模块架构]({image.name})", "", f"**图 {figure}　{name} 功能块与信号连接**", ""])
        lines.extend(["## 接口定义", ""])
        if module.get("bus_interfaces"):
            table += 1
            lines.extend(["### 总线接口", "", f"**表 {table}　总线接口**", "", "| 接口 | 协议 | 角色 | 事务成立条件 | 配置及边界 |",
                          "|---|---|---|---|---|"])
            for interface in module["bus_interfaces"]:
                keys = ("name", "protocol", "role", "transfer")
                settings = {k:v for k,v in interface.items() if k not in keys}
                fields = [cell(interface[k]) for k in keys]
                fields.append(cell(readable_value(settings)) if settings else "—")
                lines.append("| " + " | ".join(fields) + " |")
        if module.get("parameters"):
            table += 1
            lines.extend(["", "### 配置参数", "", f"**表 {table}　配置参数**", "",
                          "| 参数 | 默认值与范围 | 功能与硬件影响 |", "|---|---|---|"])
            for p in module["parameters"]:
                bounds = f"{p.get('default', '')}（范围 {p.get('range', '')}）"
                meaning = "。".join(str(p[k]) for k in ("meaning", "affects") if p.get(k))
                lines.append(f"| {cell(p['name'])} | {cell(bounds)} | {cell(meaning)} |")
        defaults = {p["name"]: p["default"] for p in module.get("parameters", [])}
        if ports:
            table += 1
            lines.extend(["", "### 信号接口", "", f"**表 {table}　模块信号接口**", "",
                          "| 信号名称 | 方向 | 位宽（bit） | 功能说明与采样条件 |", "|---|---|---|---|"])
        clocks = {p["name"] for p in ports if p.get("kind") == "clock"}
        events = {"posedge": "上升沿", "negedge": "下降沿", "both_edges": "双边沿",
                  "level": "电平敏感", "async": "异步"}
        for row in ports:
            width = row.get("width", "")
            if isinstance(width, str) and width.strip():
                bits = port_width(width, defaults, f"{name}.{row['name']}")
                if width != str(bits):
                    width = f"{width}（默认 {bits} 位）"
            direction = str(row.get("direction", "")).capitalize()
            role = str(row.get("role", "")).rstrip("。")
            condition = str(row.get("condition", "")).rstrip("。")
            domain = row.get("domain", "")
            edge = events.get(row.get("event"), "")
            if domain == "comb":
                edge = "组合逻辑"
            elif domain in clocks and len(clocks) > 1 and row.get("kind") != "clock":
                edge = f"{domain} {edge}"
            elif domain in {"external", "async"}:
                source = "外部信号" if domain == "external" else "异步"
                edge = source if edge == source else source + edge
            polarity = {"high": "高电平有效", "low": "低电平有效"}.get(row.get("active"))
            attrs = [s for s in (edge, polarity) if s and s not in role + condition]
            if attrs:
                role += "（" + "，".join(attrs) + "）"
            detail = "。".join(s for s in (role, condition) if s)
            if "valid_when" in row:
                rule = row["valid_when"]
                detail += f"。仅在 {rule['port']} == {rule['equals']} 时比较载荷，显式检查点始终比较"
            lines.append(f"| {cell(row['name'])} | {direction} | {cell(width)} | {cell(detail + '。' if detail else '')} |")
        if module.get("clock_reset"):
            lines.extend(["", "### 时钟与复位", "", *prose_points(module["clock_reset"])])
        if blocks:
            lines.extend(["", "## 设计原理", ""])
            for block in blocks:
                behavior = block.get("behavior", "")
                if len(blocks) > 1 or not behavior.startswith("### "):
                    lines.extend(["", f"### {block.get('block', '')}", ""])
                # A single block mapping exactly the public ports is already covered by the signal table.
                inputs, drives = block.get("inputs", []), block.get("drives", [])
                if len(blocks) > 1 or set(inputs + drives) != {p["name"] for p in ports}:
                    lines.extend([f"输入：{'、'.join(inputs) or '无外部输入'}。更新：{'、'.join(drives)}。", ""])
                lines.extend(prose_points(behavior))
        lines.extend(["", "## 时序说明", ""])
        if module.get("cycle_behavior"):
            lines.extend([*prose_points(readable_value(module["cycle_behavior"])), ""])
        cases = {c["id"]: c for c in module.get("model_cases", [])}
        # The portable Markdown keeps every check and input even when the printed figure is an excerpt.
        case_paths = {}
        for label, case in cases.items():
            relative = Path("model_cases") / (identifier(label) + ".json")
            path = root / name / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(case, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            files.append(path.relative_to(root).as_posix())
            case_paths[label] = f"[完整激励与检查点 · {len(case['inputs'])} 拍]({relative.as_posix()})"
        linked = {d.get("model_case") for d in module.get("timing_diagrams", [])}
        if any(key not in linked for key in cases) or any("signals" in d for d in module.get("timing_diagrams", [])):
            lines.extend(["波形中的阴影表示该拍未指定数值或数值未知。", ""])
        for case in cases.values():
            if case["id"] not in linked:
                figure += 1
                write_case_wave(root, name, case, ports, files, lines, figure)
                lines.extend([case_paths[case["id"]], ""])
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
            figure += 1
            feature = diagram.get("feature", "")
            title = diagram.get("title") or feature or f"时序示例 {figure}"
            lines.extend(["", "### " + title, ""])
            if "start_cycle" in diagram:
                first = diagram["start_cycle"]
                last = first + len(diagram["samples"]) - 1
                case = cases.get(diagram.get("model_case"))
                if not case or first or last + 1 != len(case["inputs"]):
                    lines.extend([f"图 {figure} 选取第 {first} 至 {last} 拍。", ""])
            if feature:
                sentences = [diagram["initial_state"], diagram["input_condition"]]
                lines.extend(["".join(s if s.endswith(("。", "！", ".")) else s + "。" for s in sentences), ""])
            caption = f"**图 {figure}　{feature or title}**"
            if diagram.get("effect"):
                caption += f"\n\n如图 {figure} 所示，" + diagram["effect"]
            write_wave(root, name, scenario, wave, files, lines, caption)
            if diagram.get("model_case") in cases:
                lines.extend([case_paths[diagram["model_case"]], ""])
            if diagram.get("ascii_waveform"):
                lines.extend(["", "```text", diagram["ascii_waveform"], "```"])
        if module.get("verification_cases"):
            lines.extend(["", "### 验证场景", "", readable_value(module["verification_cases"])])
        if module.get("constraints") or module.get("corner_cases"):
            lines.extend(["", "## 边界条件与约束", ""])
            for key in ("corner_cases", "constraints"):
                values = module.get(key, [])
                lines.extend("- " + readable_value(item) for item in (values if isinstance(values, list) else [values]))
        conclusion = sections.get("结论") or module.get("cycle_behavior") or intro.strip()
        if conclusion:
            lines.extend(["", "## 结论", "", readable_value(conclusion)])
        if sections.get("参考资料"):
            refs = reference_list(sections["参考资料"], "\n".join(lines))
            lines.extend(["", "## 参考资料", "", refs])
        path = root / name / (name + "_spec.md")
        path.write_text(center_tables("\n".join(lines)), encoding="utf-8")
        files.append(path.relative_to(root).as_posix())
    return files


if __name__ == "__main__":
    import sys
    from verilog_generator.__main__ import main
    sys.exit(main(["write-spec", *sys.argv[1:]]))
