"""用模块语法和已展开的驱动范围检查可确定的结构问题。"""
from graphlib import CycleError, TopologicalSorter
import re

from pyslang import ast, syntax
from verilog_generator.formatting.regions import BANNER, banner, display_width, member_regions


def nodes(root, kinds):
    matches = []
    def collect(item):
        if isinstance(item, syntax.SyntaxNode) and item.kind.name in kinds:
            matches.append(item)
    root.visit(collect)
    return matches


def coverage(stmt):
    """返回简单整信号赋值的必写和可能写集合；未知语法交给工具诊断。"""
    kind = stmt.kind.name
    if kind == "ExpressionStatement":
        expr = stmt.expr
        left = getattr(expr, "left", None)
        if left is not None and left.kind.name == "IdentifierName" and "Assignment" in expr.kind.name:
            target = {left.identifier.valueText}
            return target, target
    if kind == "ConditionalStatement":
        yes, possible_yes = coverage(stmt.statement)
        no, possible_no = coverage(stmt.elseClause.clause) if stmt.elseClause else (set(), set())
        return yes & no, possible_yes | possible_no
    if kind == "SequentialBlockStatement":
        definite, possible = set(), set()
        for item in stmt.items:
            assigned, seen = coverage(item)
            definite.update(assigned)
            possible.update(seen)
        return definite, possible
    if kind == "CaseStatement":
        branches = [coverage(item.clause) for item in stmt.items]
        definite = set.intersection(*(a for a, _ in branches)) if branches else set()
        if not any(item.kind.name == "DefaultCaseItem" for item in stmt.items):
            definite.clear()
        return definite, set().union(*(p for _, p in branches))
    return set(), set()


def has_purpose(body):
    text = body.strip().rstrip(".。").strip().casefold()
    return (any(c.isalnum() for c in text)
            and text not in {"todo", "tbd", "fixme", "待补充", "待填写", "待确认"}
            and not re.match(r"(synopsys|synthesis|verilator|pragma)\b", text))


def has_process_comment(token, *, line_only=False):
    """A purpose comment must occupy its own line directly above its owner."""
    trivia = [t for t in token.trivia if t.kind.name != "Whitespace"]
    if len(trivia) < 3 or trivia[-1].kind.name != "EndOfLine" or trivia[-3].kind.name != "EndOfLine":
        return False
    comment = trivia[-2]
    if comment.kind.name != "LineComment" and (line_only or comment.kind.name != "BlockComment"):
        return False
    raw = comment.getRawText().strip()
    body = raw[2:-2] if comment.kind.name == "BlockComment" else raw[2:]
    return not BANNER.fullmatch(raw) and has_purpose(body)


def _group_columns(data):
    """Return the minimum common tail column of consecutive, column-formatted declarations."""
    groups = []
    for row, line in enumerate(data.splitlines(keepends=True), 1):
        match = re.match(rb"^([ \t]*)(?:(input|output|inout)  +|(reg|wire)  +|(parameter|localparam) )", line)
        if not match:
            continue
        key = (match[1], match.lastindex)
        if not groups or groups[-1][0] != key or groups[-1][1][-1][0] != row - 1:
            groups.append((key, []))
        width = display_width(line.partition(b"//")[0].rstrip().decode("utf8"))
        groups[-1][1].append((row, width))
    columns = {}
    for _, group in groups:
        col = max(w for _, w in group) + 1
        columns.update((row, col) for row, _ in group)
    return columns


def signal_comments(module, manager, sources, edits):
    """Check port documentation and locate whitespace edits at real declaration tails."""
    findings = {}
    def groups():
        ports = getattr(module.header.ports, "ports", ())
        for port in ports:
            decl = getattr(port, "declarator", None) or getattr(port, "expr", None)
            if decl is not None and hasattr(decl, "name"):
                yield "ports", port, [decl], True
        for node, _, scope in member_regions(module):
            kind = node.kind.name
            is_port = kind == "PortDeclaration" and node.parent.kind.name == "ModuleDeclaration"
            if is_port or kind in {"NetDeclaration", "DataDeclaration", "GenvarDeclaration",
                                   "ParameterDeclarationStatement", "ContinuousAssign"}:
                items = [d for d in getattr(node, "declarators", ()) if hasattr(d, "name")] if is_port else [node]
                yield scope, node, items, is_port
            else:
                yield scope, node, (), False

    anchors, columns = {}, {}
    for scope, node, names, is_port in groups():
        token = node.getFirstToken()
        loc = token.location
        if not manager.isFileLoc(loc):
            continue
        if loc.buffer not in sources:
            sources[loc.buffer] = manager.getSourceText(loc.buffer).removesuffix("\0").encode("utf8")
        data = sources[loc.buffer]
        gap = "".join(t.getRawText() for t in token.trivia)
        anchor = anchors.get((scope, loc.buffer))
        if is_port and re.search(r"\n[ \t\r]*\n", gap):
            anchor = None
        pos = loc.offset - len(gap.encode("utf8"))
        for trivia in token.trivia:
            raw = trivia.getRawText().encode("utf8")
            heading = trivia.getRawText().rstrip()
            match = BANNER.fullmatch(heading) if trivia.kind.name == "LineComment" else None
            if match and pos >= 0 and data[pos:pos+len(raw)] == raw:
                start = data.rfind(b"\n", 0, pos) + 1
                padding = data[start:pos]
                if not padding.strip():
                    indent = data[data.rfind(b"\n", 0, loc.offset)+1:loc.offset]
                    if indent.strip():
                        indent = padding
                    corrected = indent + banner(match["title"]).encode("utf8")
                    finish = pos + len(heading.encode("utf8"))
                    if data[start:finish] != corrected:
                        edits.setdefault(loc.buffer, {})[start, finish] = corrected
                        yield "review", "region.banner_alignment", "区域标题应与所属声明同缩进并按显示列居中", loc
                    anchor = display_width(corrected.decode("utf8")[:-2])
            pos += len(raw)
        anchors[scope, loc.buffer] = anchor
        for decl in names:
            end = decl.sourceRange.end
            if end.buffer != loc.buffer or not manager.isFileLoc(end):
                continue
            stop = data.find(b"\n", end.offset)
            tail = data[end.offset:stop if stop >= 0 else len(data)]
            match = re.match(rb"[ \t]*(?:[,;]|\)[ \t]*;)?[ \t]*(//[^\r\n]*)", tail)
            issues = []
            if is_port and anchor is None:
                issues.append(("review", "port.missing_region", "端口声明缺少所属区域标题", decl.name.location))
            comment = match[1].decode("utf8") if match else ""
            if not has_purpose(comment[2:]) or BANNER.fullmatch(comment.strip()):
                if is_port:
                    issues.append(("review", "port.missing_comment", f"端口 {decl.name.valueText} 缺少同一行的用途尾注", decl.name.location))
            elif anchor is not None:
                slash = end.offset + match.start(1)
                line = data[data.rfind(b"\n", 0, slash)+1:slash]
                code = line.rstrip(b" \t")
                width = display_width(code.decode("utf8"))
                wanted = max(anchor, width + 1)
                actual = display_width(line.decode("utf8"))
                if actual > wanted:
                    if loc.buffer not in columns:
                        columns[loc.buffer] = _group_columns(data)
                    wanted = max(wanted, columns[loc.buffer].get(manager.getLineNumber(end), 0))
                if actual != wanted:
                    rule = "port.comment_alignment" if is_port else "signal.comment_alignment"
                    issues.append(("review", rule, f"尾注应对齐区域右端（第 {wanted+1} 显示列）", end))
                    start = slash - (len(line) - len(code))
                    edits.setdefault(loc.buffer, {})[start, slash] = b" " * (wanted - width)
            if is_port:
                name = decl.name.valueText
                # Traditional ports may carry their documentation at either declaration.
                if name not in findings or len(issues) <= len(findings[name]):
                    findings[name] = issues
            else:
                yield from issues
    reported_region = False
    for issues in findings.values():
        for issue in issues:
            if issue[1] == "port.missing_region":
                if reported_region:
                    continue
                reported_region = True
            yield issue


def process_comments(module, *, testbench=False):
    constructs = {"LoopGenerate": "generate", "IfGenerate": "generate", "CaseGenerate": "generate",
                  "FunctionDeclaration": "function", "TaskDeclaration": "task"}
    for node in nodes(module, constructs):
        token = node.prototype.keyword if hasattr(node, "prototype") else node.keyword
        annotated = has_process_comment(node.getFirstToken()) or has_process_comment(token)
        parent = node.parent
        if parent.kind.name == "GenerateRegion" and len(parent.members) == 1:
            annotated = annotated or has_process_comment(parent.getFirstToken())
        if not annotated:
            kind = constructs[node.kind.name]
            yield "review", f"{kind}.missing_comment", f"请在 {kind} 声明或展开条件前说明本块职责", token.location
    previous_assign = None
    for assign in nodes(module, {"ContinuousAssign"}):
        token = assign.getFirstToken()
        gap = "".join(t.getRawText() for t in token.trivia)
        # Adjacent assignments share a group until a blank line, banner or another RTL item.
        previous_end = previous_assign.sourceRange.end if previous_assign is not None else None
        contiguous = (previous_end is not None and previous_assign.parent == assign.parent
                      and previous_end.buffer == token.location.buffer
                      and previous_end.offset + len(gap.encode("utf-8")) == token.location.offset)
        boundary = (not contiguous or re.search(r"\n[ \t\r]*\n", gap)
                    or any(BANNER.fullmatch(line.strip()) for line in gap.splitlines()))
        if boundary and not has_process_comment(token, line_only=True):
            yield "review", "assign.missing_comment", "请在连续赋值组首条 assign 正上方用 // 说明共同职责", token.location
        previous_assign = assign
    kinds = {"AlwaysBlock", "InitialBlock"} if testbench else {"AlwaysBlock"}
    for process in nodes(module, kinds):
        if not (has_process_comment(process.getFirstToken()) or
                (process.attributes and has_process_comment(process.keyword))):
            kind = process.keyword.valueText
            yield "warning", f"{kind}.missing_comment", f"请在此 {kind} 正上方说明本块的用途及触发条件", process.keyword.location


def module_findings(module, specialized):
    constants = set()
    for declaration in nodes(module, {"ParameterDeclaration", "LocalParameterDeclaration"}):
        header_parameter = (declaration.parent.kind.name == "ParameterPortList" and
                            declaration.keyword.valueText != "localparam")
        for item in declaration.declarators:
            if not isinstance(item, syntax.SyntaxNode):
                continue
            name = item.name.valueText
            constants.add(name)
            if header_parameter and not re.fullmatch(r"C_[A-Z0-9][A-Z0-9_]*", name):
                yield "review", "parameter.prefix", f"模块头参数 {name} 应采用 C_<大写功能名>", item.name.location
            elif not header_parameter and name.startswith("C_"):
                yield "review", "parameter.prefix", f"内部参数 {name} 应去掉 C_ 前缀，并同步核对引用", item.name.location
    processes = nodes(module, {"AlwaysBlock"})
    yield from fsm_findings(processes, constants, specialized)
    for process in processes:
        timing = process.statement
        if timing.kind.name != "TimingControlStatement":
            continue
        if timing.timingControl.kind.name == "ImplicitEventControl":
            definite, possible = coverage(timing.statement)
            for name in sorted(possible - definite):
                yield "warning", "comb.incomplete", f"{name} 在部分组合路径保留原值，请核对锁存意图", timing.sourceRange.start


def continuous_findings(compilation, specialized):
    """Use bound symbols from the selected generate branches, including net initializers."""
    graph, work, locations = {}, {}, {}
    def collect(symbol):
        if isinstance(symbol, ast.GenerateBlockSymbol) and symbol.isUninstantiated:
            return ast.VisitAction.Skip
        if isinstance(symbol, ast.NetSymbol) and symbol.initializer is not None:
            target, rhs = symbol, symbol.initializer
        elif isinstance(symbol, ast.ContinuousAssignSymbol):
            expr = symbol.assignment
            if not isinstance(expr, ast.AssignmentExpression) or not isinstance(expr.left, ast.NamedValueExpression):
                return
            target, rhs = expr.left.symbol, expr.right
        else:
            return
        name = target.hierarchicalPath
        reads = graph.setdefault(name, set())
        locations[name] = rhs.sourceRange.start
        work.setdefault(name, 0)
        def inspect(node):
            if isinstance(node, (ast.NamedValueExpression, ast.HierarchicalValueExpression)):
                if not isinstance(node.symbol, ast.ParameterSymbol):
                    reads.add(node.symbol.hierarchicalPath)
            if specialized and isinstance(node, (ast.UnaryExpression, ast.BinaryExpression, ast.ConditionalExpression)):
                work[name] += 1
        rhs.visit(inspect)
    compilation.getRoot().visit(collect)
    try:
        order = list(TopologicalSorter(graph).static_order())
    except CycleError as error:
        cycle = error.args[1]
        yield "error", "comb.feedback", "组合赋值环路 " + " → ".join(cycle), locations[cycle[0]]
        order = []
    if specialized:
        inputs, cone = {}, {}
        for target in order:
            if target not in graph:
                inputs[target], cone[target] = {target}, set()
                continue
            inputs[target] = set().union(*(inputs[x] for x in graph[target]))
            cone[target] = {target}.union(*(cone[x] for x in graph[target]))
            count = sum(work[x] for x in cone[target])
            if len(inputs[target]) > 3 or count > 3:
                yield ("finding", "architecture.comb", f"{target} 的模块内组合锥有 {len(inputs[target])} 个来源和 {count} 个运算",
                       locations[target])


def fsm_findings(processes, constants, specialized):
    """默认核对带 ST_* 分支的状态译码，专项审查也报告无命名线索的候选。"""
    facts = []
    state_labels = {name for name in constants if name.startswith("ST_")}
    if not specialized and not state_labels:
        return
    labeled_states = set()
    for process in processes:
        writes = {}
        for expr in nodes(process, {"AssignmentExpression", "NonblockingAssignmentExpression"}):
            if expr.left.kind.name == "IdentifierName":
                writes.setdefault(expr.left.identifier.valueText, set()).update(
                    n.identifier.valueText for n in nodes(expr.right, {"IdentifierName"}))
        cases = set()
        transition_decoder = False
        for case in nodes(process, {"CaseStatement"}):
            if case.expr.kind.name != "IdentifierName":
                continue
            state = case.expr.identifier.valueText
            cases.add(state)
            labels = {expr.identifier.valueText for item in case.items if item.kind.name == "StandardCaseItem"
                      for expr in item.expressions if isinstance(expr, syntax.SyntaxNode) and expr.kind.name == "IdentifierName"}
            if not labels & state_labels:
                continue
            labeled_states.add(state)
            if "state_next" not in writes:
                continue
            transition_decoder = True
            defaults = [item for item in case.items if item.kind.name == "DefaultCaseItem"]
            # 复杂恢复条件交人工核对；只把直接赋给已声明状态视为可确认的恢复。
            if not any(expr.left.kind.name == expr.right.kind.name == "IdentifierName"
                       and expr.left.identifier.valueText == "state_next" and expr.right.identifier.valueText in state_labels
                       for item in defaults for expr in nodes(item.clause, {"AssignmentExpression"})):
                yield ("review", "fsm.default_recovery", "请核实 default 是否将非法状态恢复到确定的 ST_* 状态",
                       case.sourceRange.start)
        if transition_decoder:
            for expr in nodes(process, {"NonblockingAssignmentExpression"}):
                if expr.left.kind.name == "IdentifierName" and expr.left.identifier.valueText == "state_next":
                    yield "review", "fsm.next_assignment", "组合次态 state_next 应使用阻塞赋值", expr.sourceRange.start
        edges = any(n.edge.rawText in {"posedge", "negedge"} for n in nodes(process, {"SignalEventExpression"}))
        references = {n.identifier.valueText for n in nodes(process, {"IdentifierName"})}
        facts.append((edges, writes, cases, references, process))
    for index, (clocked, writes, _, _, process) in enumerate(facts):
        if not clocked:
            continue
        for state, sources in writes.items():
            if not specialized and state not in labeled_states:
                continue
            decoders = [i for i, (_, _, cases, _, _) in enumerate(facts) if state in cases]
            if not decoders:
                continue
            next_process = {i for i in decoders if not facts[i][0] and len(facts[i][1]) == 1 and sources & facts[i][1].keys()}
            outputs = {i for i, (_, targets, _, refs, _) in enumerate(facts)
                       if targets and not targets.keys() & ({state} | sources) and state in refs}
            if len(writes) != 1 or not any(n != out for n in next_process for out in outputs):
                yield ("review", "architecture.fsm", f"状态候选 {state} 的寄存、转移和输出尚未确认由三个独立过程承担",
                       process.sourceRange.start)


def output_has_driver(target, analyzer, within=None):
    if isinstance(target, ast.NetSymbol) and target.initializer is not None:
        return True
    spans = []
    for driver in analyzer.getDrivers(target):
        owner = driver.containingSymbol
        if within is None or (owner is not None and
                              (owner.hierarchicalPath == within or owner.hierarchicalPath.startswith(within + "."))):
            spans.append(sorted(driver.bounds))
    covered = 0
    for low, high in sorted(spans):
        if low > covered:
            break
        covered = max(covered, high + 1)
    if covered >= target.type.bitWidth:
        return True
    # An identical hierarchy can have analysis records only on its canonical body.
    body = target.parentScope.containingInstance
    while body is not None:
        instance = body.parentInstance
        canonical = instance.canonicalBody
        if canonical is not None:
            prefix = body.hierarchicalPath + "."
            relative = target.hierarchicalPath.removeprefix(prefix)
            shared = canonical.lookupName(relative)
            matching_path = canonical.hierarchicalPath + "." + relative
            if (isinstance(shared, ast.ValueSymbol) and shared.hierarchicalPath == matching_path
                    and shared != target and output_has_driver(shared, analyzer, canonical.hierarchicalPath)):
                return True
        if body.hierarchicalPath == within:
            break
        body = instance.parentScope.containingInstance
    return False


def drivers(compilation, analyzer):
    results = []
    process_targets = {}
    def inspect(symbol):
        if isinstance(symbol, ast.GenerateBlockSymbol) and symbol.isUninstantiated:
            return ast.VisitAction.Skip
        if isinstance(symbol, ast.PortSymbol) and symbol.direction.name == "Out":
            target = symbol.internalSymbol
            if isinstance(target, ast.ValueSymbol) and not output_has_driver(target, analyzer):
                results.append(("error", "port.undriven", f"输出 {symbol.hierarchicalPath} 存在未驱动位", symbol.location))
        if isinstance(symbol, ast.NetSymbol) and symbol.netType.name == "wire":
            # Check ordinary wire drivers. Explicit high-impedance branches need bus ownership review.
            spans = []
            if symbol.initializer is not None:
                spans.append((0, symbol.type.bitWidth - 1))
            for driver in analyzer.getDrivers(symbol):
                owner = driver.containingSymbol
                if not isinstance(owner, ast.ContinuousAssignSymbol):
                    continue
                rhs = owner.assignment.right
                if re.search(r"'s?[bodh][0-9a-fx_]*[z?]", str(rhs.syntax), re.I):
                    continue
                a, b = sorted(driver.bounds)
                if any(max(a, low) <= min(b, high) for low, high in spans):
                    results.append(("error", "net.multiple_drivers", f"{symbol.hierarchicalPath} 存在重叠连续驱动",
                                    driver.sourceRange.start))
                    break
                spans.append((a, b))
        if not isinstance(symbol, ast.VariableSymbol):
            return
        ranges = []
        reported_overlap = False
        for driver in analyzer.getDrivers(symbol):
            owner = driver.containingSymbol
            if owner is None or owner.kind.name != "ProceduralBlock" or owner.procedureKind.name == "Initial":
                continue
            process_targets.setdefault(owner, set()).add(symbol.hierarchicalPath)
            a, b = sorted(driver.bounds)
            if not reported_overlap and any(other != owner and max(a, low) <= min(b, high) for other, low, high in ranges):
                results.append(("error", "reg.multiple_drivers", f"{symbol.hierarchicalPath} 存在重叠的过程驱动",
                                driver.sourceRange.start))
                reported_overlap = True
            ranges.append((owner, a, b))
    compilation.getRoot().visit(inspect)
    for owner, targets in process_targets.items():
        if len(targets) < 2 or owner.syntax is None or owner.syntax.kind.name != "AlwaysBlock":
            continue
        event = getattr(owner.syntax.statement, "timingControl", None)
        if event and any(n.edge.rawText in {"posedge", "negedge"} for n in nodes(event, {"SignalEventExpression"})):
            results.append(("review", "always.multiple_registers",
                            "同一时序 always 写入多个寄存器，职责可独立时建议拆分；共享更新依赖或推断模板时可保留。写入目标：" + "、".join(sorted(targets)),
                            owner.location))
    return results
