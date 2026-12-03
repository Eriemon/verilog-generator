"""用模块语法和已展开的驱动范围检查可确定的结构问题。"""
from graphlib import CycleError, TopologicalSorter
import re

from pyslang import ast, syntax
from verilog_generator.formatting.regions import BANNER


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


def has_process_comment(token):
    """Only an immediately preceding standalone comment belongs to this process."""
    trivia = [t for t in token.trivia if t.kind.name != "Whitespace"]
    if len(trivia) < 3 or trivia[-1].kind.name != "EndOfLine" or trivia[-3].kind.name != "EndOfLine":
        return False
    comment = trivia[-2]
    if comment.kind.name not in {"LineComment", "BlockComment"}:
        return False
    raw = comment.getRawText().strip()
    body = raw[2:-2] if comment.kind.name == "BlockComment" else raw[2:]
    return (not BANNER.fullmatch(raw) and any(c.isalnum() for c in body)
            and not re.match(r"\s*(synopsys|synthesis|verilator|pragma)\b", body, re.I))


def module_findings(module, specialized):
    constants = {n.name.valueText for p in nodes(module, {"ParameterDeclaration", "LocalParameterDeclaration"})
                 for n in p.declarators if isinstance(n, syntax.SyntaxNode)}
    graph, work, locations = {}, {}, {}
    for assign in nodes(module, {"ContinuousAssign"}):
        for expr in assign.assignments:
            if not isinstance(expr, syntax.SyntaxNode) or expr.left.kind.name != "IdentifierName":
                continue
            name = expr.left.identifier.valueText
            names = {n.identifier.valueText for n in nodes(expr.right, {"IdentifierName"})} - constants
            graph.setdefault(name, set()).update(names)
            operations = []
            expr.right.visit(lambda n: operations.append(n) if isinstance(n, syntax.SyntaxNode) and
                             (hasattr(n, "operatorToken") or n.kind.name == "ConditionalExpression") else None)
            work[name] = work.get(name, 0) + len(operations)
            locations[name] = expr
    try:
        order = list(TopologicalSorter(graph).static_order())
    except CycleError as error:
        cycle = error.args[1]
        yield "error", "comb.feedback", "组合赋值环路 " + " → ".join(cycle), locations[cycle[0]].sourceRange.start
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
                       locations[target].sourceRange.start)
    processes = nodes(module, {"AlwaysBlock"})
    yield from fsm_findings(processes, constants, specialized)
    for process in processes:
        if not (has_process_comment(process.getFirstToken()) or
                (process.attributes and has_process_comment(process.keyword))):
            yield ("warning", "always.missing_comment", "请在此 always 正上方单独说明本块的用途及关键更新条件",
                   process.keyword.location)
        timing = process.statement
        if timing.kind.name != "TimingControlStatement":
            continue
        if timing.timingControl.kind.name == "ImplicitEventControl":
            definite, possible = coverage(timing.statement)
            for name in sorted(possible - definite):
                yield "warning", "comb.incomplete", f"{name} 在部分组合路径保留原值，请核对锁存意图", timing.sourceRange.start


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
    for driver in analyzer.getDrivers(target):
        owner = driver.containingSymbol
        if within is None or (owner is not None and
                              (owner.hierarchicalPath == within or owner.hierarchicalPath.startswith(within + "."))):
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
        if isinstance(symbol, ast.PortSymbol) and symbol.direction.name == "Out":
            target = symbol.internalSymbol
            if isinstance(target, ast.ValueSymbol) and not output_has_driver(target, analyzer):
                results.append(("error", "port.undriven", f"输出 {symbol.hierarchicalPath} 无驱动", symbol.location))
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
                            "同一时序 always 写入多个寄存器，请核对拆分后的复位、使能和采样：" + "、".join(sorted(targets)),
                            owner.location))
    return results
