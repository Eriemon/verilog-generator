"""用模块语法和已展开的驱动范围检查可确定的结构问题。"""
from graphlib import CycleError, TopologicalSorter

from pyslang import ast, syntax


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
    if specialized:
        yield from fsm_findings(processes)
    for process in processes:
        timing = process.statement
        if timing.kind.name != "TimingControlStatement":
            continue
        if timing.timingControl.kind.name == "ImplicitEventControl":
            definite, possible = coverage(timing.statement)
            for name in sorted(possible - definite):
                yield "warning", "comb.incomplete", f"{name} 在部分组合路径保留原值，请核对锁存意图", timing.sourceRange.start


def fsm_findings(processes):
    """用时钟写入及状态译码识别候选 FSM，并检查三个独立过程。"""
    facts = []
    for process in processes:
        writes = {}
        for expr in nodes(process, {"AssignmentExpression", "NonblockingAssignmentExpression"}):
            if expr.left.kind.name == "IdentifierName":
                writes.setdefault(expr.left.identifier.valueText, set()).update(
                    n.identifier.valueText for n in nodes(expr.right, {"IdentifierName"}))
        cases = {n.expr.identifier.valueText for n in nodes(process, {"CaseStatement"})
                 if n.expr.kind.name == "IdentifierName"}
        edges = any(n.edge.rawText in {"posedge", "negedge"} for n in nodes(process, {"SignalEventExpression"}))
        facts.append((edges, writes, cases, process))
    for index, (clocked, writes, _, process) in enumerate(facts):
        if not clocked:
            continue
        for state, sources in writes.items():
            decoders = [i for i, (_, _, cases, _) in enumerate(facts) if state in cases]
            if not decoders:
                continue
            next_process = {i for i in decoders if not facts[i][0] and sources & facts[i][1].keys()}
            outputs = {i for i in decoders if i != index and facts[i][1].keys() - {state} - sources}
            if not any(n != out for n in next_process for out in outputs):
                yield ("review", "architecture.fsm", f"状态候选 {state} 的寄存、转移和输出尚未确认由三个独立过程承担",
                       process.sourceRange.start)


def drivers(compilation, analyzer):
    results = []
    def inspect(symbol):
        if isinstance(symbol, ast.PortSymbol) and symbol.direction.name == "Out":
            target = symbol.internalSymbol
            if isinstance(target, ast.ValueSymbol) and not analyzer.getDrivers(target):
                results.append(("error", "port.undriven", f"输出 {symbol.hierarchicalPath} 无驱动", symbol.location))
        if not isinstance(symbol, ast.VariableSymbol):
            return
        ranges = []
        for driver in analyzer.getDrivers(symbol):
            owner = driver.containingSymbol
            if owner is None or owner.kind.name != "ProceduralBlock" or owner.procedureKind.name == "Initial":
                continue
            a, b = sorted(driver.bounds)
            if any(other != owner and max(a, low) <= min(b, high) for other, low, high in ranges):
                results.append(("error", "reg.multiple_drivers", f"{symbol.hierarchicalPath} 存在重叠的过程驱动",
                                driver.sourceRange.start))
                break
            ranges.append((owner, a, b))
    compilation.getRoot().visit(inspect)
    return results
