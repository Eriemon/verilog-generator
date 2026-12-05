"""Find dependent operations in an elaborated always process, before technology mapping."""
from collections import ChainMap

from pyslang import SVInt
from pyslang import ast

ARITHMETIC = {"Multiply", "Divide", "Mod", "Power", "Add", "Subtract", "indexed-read", "indexed-write"}


def integer(expr):
    """Resolve literal and elaborated parameter bounds without evaluating runtime signals."""
    while isinstance(expr, ast.ConversionExpression):
        expr = expr.operand
    if isinstance(expr, ast.IntegerLiteral):
        value = expr.value
    elif isinstance(expr, ast.NamedValueExpression) and expr.symbol.kind.name in {"Parameter", "EnumValue", "Genvar"}:
        value = expr.symbol.value.value
    else:
        return None
    return int(value) if isinstance(value, SVInt) and not value.hasUnknown else None


def counted_loop(stmt):
    """Recognize ascending unit-stride loops; other loops are inspected once."""
    if len(stmt.initializers) != 1 or len(stmt.steps) != 1:
        return None
    init, stop, step = stmt.initializers[0], stmt.stopExpr, stmt.steps[0]
    if not isinstance(init, ast.AssignmentExpression) or not isinstance(init.left, ast.NamedValueExpression):
        return None
    index = init.left.symbol
    if not isinstance(stop, ast.BinaryExpression) or stop.op.name not in {"LessThan", "LessThanEqual"}:
        return None
    if getattr(stop.left, "symbol", None) != index:
        return None
    if isinstance(step, ast.AssignmentExpression):
        rhs = step.right
        if (getattr(step.left, "symbol", None) != index or not isinstance(rhs, ast.BinaryExpression)
                or rhs.op.name != "Add" or getattr(rhs.left, "symbol", None) != index or integer(rhs.right) != 1):
            return None
    elif not (isinstance(step, ast.UnaryExpression) and step.op.name in {"Postincrement", "Preincrement"}
              and getattr(step.operand, "symbol", None) == index):
        return None
    start, end = integer(init.right), integer(stop.right)
    if start is None or end is None:
        return None
    return index, max(0, end - start + (stop.op.name == "LessThanEqual"))


def process_path(process, continuous):
    """Keep the longest source dependency at each scalar write, respecting NBA boundaries."""
    body = process.body
    if isinstance(body, ast.TimedStatement):
        if not isinstance(body.timing, (ast.SignalEventControl, ast.EventListControl, ast.ImplicitEventControl)):
            return
        body = body.stmt
    elif process.procedureKind.name == "Always":
        return
    # A wait inside an event-driven process can separate two statements in time.
    waits = []
    body.visit(lambda n: waits.append(n) if isinstance(n, (ast.TimedStatement, ast.WaitStatement)) else None)
    if waits:
        return
    paths = {}
    calls = []
    indices = set()
    loop_bounds = {}
    loop_stack = []
    products = {}
    net_paths = {}
    visiting = set()

    def extend(path, op):
        if not path:
            return ()
        prefix = calls[-1].name + "." if calls else ""
        return path + (prefix + op,)

    def record(path, target, loc):
        if calls or visiting or target in indices or len(path) <= 4:
            return
        if target in paths and len(path) <= len(paths[target][0]):
            return
        if len(path) > 8 or any(op.partition("[")[0].split(".")[-1] in ARITHMETIC for op in path[1:]):
            paths[target] = path, loc

    def value(expr, env):
        if isinstance(expr, ast.NamedValueExpression):
            if expr.symbol.kind.name in {"Parameter", "EnumValue", "Genvar"}:
                return ()
            sym = expr.symbol
            if sym in env:
                return env[sym]
            if sym not in continuous or sym in visiting:
                return (sym.name,)
            if sym not in net_paths:
                visiting.add(sym)
                driver = continuous[sym]
                if isinstance(driver, ast.Statement):
                    upstream = ChainMap()
                    walk(driver, upstream, 8)
                    net_paths[sym] = upstream.get(sym, (sym.name,))
                else:
                    net_paths[sym] = value(driver, ChainMap())
                visiting.remove(sym)
                path = net_paths[sym]
                if path:
                    net_paths[sym] = (*path[:-1], f"{path[-1]}[{sym.name}]")
            return net_paths[sym]
        if isinstance(expr, ast.ConversionExpression):
            return value(expr.operand, env)
        if isinstance(expr, ast.BinaryExpression):
            a, b = value(expr.left, env), value(expr.right, env)
            if loop_stack and expr.op.name == "Multiply" and a and b:
                products.setdefault(loop_stack[-1], set()).add(expr.sourceRange.start)
            if "Shift" in expr.op.name and not b:
                return a  # fixed shifts are wiring
            return extend(max((a, b), key=len), expr.op.name)
        if isinstance(expr, ast.UnaryExpression):
            return extend(value(expr.operand, env), expr.op.name)
        if isinstance(expr, (ast.ElementSelectExpression, ast.RangeSelectExpression)):
            base = value(expr.value, env)
            index = value(expr.selector if isinstance(expr, ast.ElementSelectExpression) else expr.left, env)
            return extend(max((base, index), key=len), "indexed-read") if index else base
        if isinstance(expr, ast.ReplicationExpression):
            return value(expr.concat, env)
        if isinstance(expr, ast.ConcatenationExpression):
            return max((value(p, env) for p in expr.operands), key=len, default=())
        if isinstance(expr, ast.ConditionalExpression):
            if len(expr.conditions) == 1:
                known = integer(expr.conditions[0].expr)
                if known is not None:
                    return value(expr.left if known else expr.right, env)
            arms = [value(expr.left, env), value(expr.right, env)]
            controls = [value(c.expr, env) for c in expr.conditions]
            return extend(max(arms + controls, key=len), "mux") if any(controls) else max(arms, key=len)
        if isinstance(expr, ast.CallExpression):
            args = [value(arg, env) for arg in expr.arguments]
            if expr.isSystemCall or expr.subroutine in calls:
                return max(args, key=len, default=())
            fn = expr.subroutine
            local = env.new_child(dict(zip(fn.arguments, args)))
            calls.append(fn)
            walk(fn.body, local, 8)
            calls.pop()
            return local.get(fn.returnValVar, ())
        return ()

    def branches(env, control, arms, budget, stmt):
        alternatives = []
        for arm in arms:
            state = env.new_child()
            if arm is not None:
                walk(arm, state, budget)
            alternatives.append(state)
        for sym in dict.fromkeys(sym for alt in alternatives for sym in alt.maps[0]):
            paths = [alt.get(sym, env.get(sym, (sym.name,))) for alt in alternatives]
            merged = max(paths, key=len)
            if control:
                merged = extend(max((merged, control), key=len), "mux")
            env[sym] = merged
            record(merged, sym, stmt.sourceRange.start)

    def walk(stmt, env, budget):
        if isinstance(stmt, ast.BlockStatement):
            walk(stmt.body, env, budget)
        elif isinstance(stmt, ast.StatementList):
            for item in stmt.list:
                walk(item, env, budget)
        elif isinstance(stmt, ast.ConditionalStatement):
            if len(stmt.conditions) == 1:
                known = integer(stmt.conditions[0].expr)
                if known is not None:
                    walk(stmt.ifTrue if known else stmt.ifFalse, env, budget)
                    return
            control = max((value(c.expr, env) for c in stmt.conditions), key=len, default=())
            branches(env, control, [stmt.ifTrue, stmt.ifFalse], budget, stmt)
        elif isinstance(stmt, ast.CaseStatement):
            branches(env, value(stmt.expr, env), [i.stmt for i in stmt.items] + [stmt.defaultCase], budget, stmt)
        elif isinstance(stmt, ast.ForLoopStatement):
            loop = counted_loop(stmt)
            if loop is None:
                walk(stmt.body, env, budget)
            else:
                index, count = loop
                indices.add(index)
                iterations = min(budget, count)
                loop_bounds[(index.name, str(stmt.stopExpr.syntax).strip(), count)] = iterations
                env[index] = ()
                loop_stack.append((stmt.sourceRange.start, str(stmt.stopExpr.syntax).strip(), count))
                for _ in range(iterations):
                    walk(stmt.body, env, budget // iterations)
                loop_stack.pop()
        elif isinstance(stmt, ast.ExpressionStatement) and isinstance(stmt.expr, ast.AssignmentExpression):
            expr = stmt.expr
            left = expr.left
            path = value(expr.right, env)
            if isinstance(left, (ast.ElementSelectExpression, ast.RangeSelectExpression)):
                index = value(left.selector if isinstance(left, ast.ElementSelectExpression) else left.left, env)
                if index:
                    path = extend(max((index, path), key=len), "indexed-write")
                target = left.value.getSymbolReference()
                if target is not None:
                    record(path, target, expr.sourceRange.start)
            elif isinstance(left, ast.NamedValueExpression):
                record(path, left.symbol, expr.sourceRange.start)
                if not expr.isNonBlocking:
                    env[left.symbol] = path

    walk(body, ChainMap(), 8)
    return paths, loop_bounds, products


def procedural_findings(compilation):
    reports = {}
    repeated = {}
    continuous = {}
    ambiguous = set()
    processes = []
    def add_driver(target, rhs):
        if target in continuous:
            ambiguous.add(target)
        continuous[target] = rhs

    def definite_writes(stmt):
        if isinstance(stmt, ast.BlockStatement):
            return definite_writes(stmt.body)
        if isinstance(stmt, ast.StatementList):
            return set().union(*(definite_writes(s) for s in stmt.list))
        if isinstance(stmt, ast.ConditionalStatement):
            return definite_writes(stmt.ifTrue) & definite_writes(stmt.ifFalse)
        if isinstance(stmt, ast.CaseStatement) and stmt.defaultCase is not None:
            written = definite_writes(stmt.defaultCase)
            for item in stmt.items:
                written &= definite_writes(item.stmt)
            return written
        if isinstance(stmt, ast.ExpressionStatement) and isinstance(stmt.expr, ast.AssignmentExpression):
            if not stmt.expr.isNonBlocking and isinstance(stmt.expr.left, ast.NamedValueExpression):
                return {stmt.expr.left.symbol}
        return set()

    def collect(symbol):
        if isinstance(symbol, ast.ProceduralBlockSymbol) and symbol.procedureKind.name in {"Always", "AlwaysComb", "AlwaysFF"}:
            processes.append(symbol)
            body = symbol.body
            combinational = symbol.procedureKind.name == "AlwaysComb"
            if isinstance(body, ast.TimedStatement):
                events = body.timing.events if isinstance(body.timing, ast.EventListControl) else [body.timing]
                combinational = isinstance(body.timing, ast.ImplicitEventControl) or all(
                    isinstance(e, ast.SignalEventControl) and e.edge.name == "None_" for e in events)
            if combinational:
                stmt = body.stmt if isinstance(body, ast.TimedStatement) else body
                waits = []
                stmt.visit(lambda n: waits.append(n) if isinstance(n, (ast.TimedStatement, ast.WaitStatement)) else None)
                if not waits:
                    for target in definite_writes(stmt):
                        add_driver(target, stmt)
        elif isinstance(symbol, ast.NetSymbol) and symbol.initializer is not None:
            add_driver(symbol, symbol.initializer)
        elif isinstance(symbol, ast.ContinuousAssignSymbol):
            expr = symbol.assignment
            if isinstance(expr, ast.AssignmentExpression):
                if isinstance(expr.left, ast.NamedValueExpression):
                    add_driver(expr.left.symbol, expr.right)
                else:
                    # A slice or concatenation is not a full-width single driver.
                    parts = list(expr.left.operands) if isinstance(expr.left, ast.ConcatenationExpression) else [expr.left]
                    for part in parts:
                        while isinstance(part, (ast.ElementSelectExpression, ast.RangeSelectExpression)):
                            part = part.value
                        if isinstance(part, ast.NamedValueExpression):
                            ambiguous.add(part.symbol)
    compilation.getRoot().visit(collect)
    for target in ambiguous:
        continuous.pop(target, None)
    for symbol in processes:
        result = process_path(symbol, continuous)
        if result:
            paths, bounds, products = result
            for target, (path, loc) in paths.items():
                key = symbol.location, target.location
                if key not in reports or len(path) > len(reports[key][0]):
                    reports[key] = path, target.name, loc, symbol.hierarchicalPath, bounds
            for (start, condition, count), sites in products.items():
                if count >= 4 and (start not in repeated or count > repeated[start][1]):
                    repeated[start] = condition, count, len(sites), symbol.hierarchicalPath
    for path, sink, loc, instance, bounds in reports.values():
        preview = path if len(path) <= 16 else (*path[:8], f"…省略 {len(path)-12} 项…", *path[-4:])
        loops = "；".join(f"{condition}：{count} 次，追踪 {iterations} 次"
                         for (_, condition, count), iterations in bounds.items())
        yield ("finding", "architecture.procedural_path",
               f"{instance}: always 内的组合依赖候选（{len(path)-1} 个源级操作）："
               + " → ".join((*preview, sink)) + ("。本过程循环：" + loops if loops else "")
               + "。核对周期预算、流水边界与实际时序报告。", loc)
    for loc, (condition, count, sites, instance) in repeated.items():
        yield ("review", "architecture.loop_parallelism",
               f"{instance}: {condition} 共 {count} 次迭代，循环体涉及 {sites} 处运行时乘法。"
               "核对单拍并行资源、条件互斥与共享机会；实际 DSP 数量以综合报告为准。", loc)
