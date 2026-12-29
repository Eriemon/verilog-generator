"""关联原始诊断、展开实例的实际驱动以及跨层端口连接。"""
from collections import defaultdict, deque
from pathlib import Path
import re

import pyslang
from pyslang import ast
from verilog_generator.rtl.parse import parse_files


def read_text(path):
    raw = Path(path).read_bytes()
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16")
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("gb18030", errors="replace")


def first_event(log, files):
    lines = log.splitlines()
    severity = re.compile(r"\b(?:error|fatal|UVM_ERROR|UVM_FATAL)\b|\b\w*_FAIL\b|syntax error", re.I)
    warning = re.compile(r"\bwarning\b", re.I)
    symptom = re.compile(r"\bmismatch\b|\btimeout\b|latch inferred|timing violation|\.(?:svh?|vh?)[(:]\d+", re.I)
    for pattern in (severity, warning, symptom):
        hits = [i for i, line in enumerate(lines) if pattern.search(line) and
                not re.search(r"\b0\s+(?:errors?|warnings?)\b|^\s*(?:UVM_ERROR|UVM_FATAL)\s*:\s*0\s*$", line, re.I)]
        if hits:
            actionable = [h for h in hits if not re.search(r"failed synthesizing module|command failed|"
                          r"\b\d+\s+errors?\b|^\s*UVM_(?:ERROR|FATAL)\s*:\s*\d+\s*$", lines[h], re.I)]
            i = (actionable or hits)[0]
            break
    else:
        return {"message": "\n".join(lines[:4]).strip(), "log_line": None, "location": None}
    block = [lines[i]]
    for line in lines[i + 1:i + 4]:
        if severity.search(line) or warning.search(line):
            break
        block.append(line)
    text = "\n".join(block)
    event = {"message": text, "log_line": i + 1, "location": None}
    match = re.search(r'(?P<ext>\.(?:svh?|vh?))["\x27]?\s*[:(,]\s*(?P<line>\d+)', text, re.I)
    if match:
        prefix = text[:match.end("ext")].replace("\\", "/").lower()
        ranked = []
        for path in files:
            parts = path.as_posix().lower().split("/")
            for n in range(len(parts), 0, -1):
                suffix = "/".join(parts[-n:])
                head = prefix.removesuffix(suffix)
                if head != prefix and (not head or head[-1] in "/ \"'[:\n\t"):
                    ranked.append((n, path))
                    break
        if ranked:
            best = max(score for score, _ in ranked)
            candidates = [path for score, path in ranked if score == best]
            if len(candidates) == 1:
                event["location"] = {"file": str(candidates[0]), "line": int(match["line"])}
            else:
                event["ambiguous_files"] = [str(p) for p in candidates]
    return event


def names(expr):
    found = set()
    if expr is not None:
        def collect(n):
            if isinstance(n, (ast.NamedValueExpression, ast.HierarchicalValueExpression)):
                found.add(n.symbol.hierarchicalPath)
        expr.visit(collect)
    return sorted(found)


def targets(expr):
    if isinstance(expr, ast.ConcatenationExpression):
        return [name for part in expr.operands for name in targets(part)]
    sym = expr.getSymbolReference()
    return [sym.hierarchicalPath] if isinstance(sym, ast.ValueSymbol) else []


def index_design(files, includes, top, *, trace_reads=None):
    manager, tree = parse_files(files, includes)
    options = ast.CompilationOptions()
    if top:
        options.topModules = {top}
    comp = ast.Compilation(pyslang.Bag([options]))
    comp.addSyntaxTree(tree)
    drivers, symbols, sources, instances = defaultdict(list), {}, {}, {}
    monitors = defaultdict(set)
    def site(loc):
        if loc == pyslang.SourceLocation.NoLocation:
            return None
        path = manager.getFullPath(loc.buffer)
        if not path.is_file():
            return None
        if path not in sources:
            sources[path] = read_text(path).splitlines()
        line = manager.getLineNumber(loc)
        return {"file": str(path), "line": line, "code": sources[path][line-1].strip() if 0 < line <= len(sources[path]) else ""}
    def record(signal, kind, owner, location, data, controls=(), **extra):
        here = site(location)
        if here:
            drivers[signal].append({"target": signal, "kind": kind, "instance": owner, **here,
                                    "data": list(data), "controls": sorted(set(controls)), **extra})
    def assignments(node, owner, controls=(), anchors=()):
        def inspect(n):
            if isinstance(n, ast.TimedStatement):
                assignments(n.stmt, owner, [*controls, *names(n.timing)], [*anchors, site(n.timing.sourceRange.start)])
                return ast.VisitAction.Skip
            if isinstance(n, ast.ConditionalStatement):
                guards = [*controls, *(s for c in n.conditions for s in names(c.expr))]
                at = [*anchors, site(n.sourceRange.start)]
                assignments(n.ifTrue, owner, guards, at)
                if n.ifFalse is not None:
                    assignments(n.ifFalse, owner, guards, at)
                return ast.VisitAction.Skip
            if isinstance(n, ast.CaseStatement):
                guards = [*controls, *names(n.expr)]
                at = [*anchors, site(n.sourceRange.start)]
                for item in n.items:
                    assignments(item.stmt, owner, [*guards, *(s for e in item.expressions for s in names(e))], at)
                if n.defaultCase is not None:
                    assignments(n.defaultCase, owner, guards, at)
                return ast.VisitAction.Skip
            if isinstance(n, (ast.ForLoopStatement, ast.WhileLoopStatement)):
                condition = n.stopExpr if isinstance(n, ast.ForLoopStatement) else n.cond
                assignments(n.body, owner, [*controls, *names(condition)], [*anchors, site(n.sourceRange.start)])
                return ast.VisitAction.Skip
            if isinstance(n, ast.CallExpression) and n.subroutineName in ("$fatal", "$error", "$warning", "$display"):
                point = site(n.sourceRange.start)
                if point:
                    monitors[point["file"], point["line"]].update([*controls, *names(n)])
            if isinstance(n, ast.AssignmentExpression) and not n.isLValueArg:
                written = targets(n.left)
                selectors = set(names(n.left)) - set(written)
                for dest in written:
                    record(dest, "assignment", owner, n.sourceRange.start, names(n.right),
                           [*controls, *selectors], conditions=[p for p in anchors if p])
                return ast.VisitAction.Skip
        node.visit(inspect)

    def visit(n):
        if isinstance(n, ast.InstanceSymbol):
            containing = n.parentScope.containingInstance
            parent = containing.hierarchicalPath if containing else None
            definition = n.definition.syntax.sourceRange
            instances[n.hierarchicalPath] = (parent, site(n.location), site(definition.start),
                                             site(definition.end), n.definition.name)
            if parent is None:
                return
            for binding in n.portConnections:
                pin, expr = binding.port, binding.expression
                if not isinstance(pin.internalSymbol, ast.ValueSymbol):
                    continue
                formal = pin.internalSymbol.hierarchicalPath
                if expr is None:
                    record(formal, "open_port", parent, n.location, [], formal=formal)
                    continue
                actual = expr.left if isinstance(expr, ast.AssignmentExpression) and expr.isLValueArg else expr
                while isinstance(actual, ast.ConversionExpression) and actual.isImplicit:
                    actual = actual.operand
                args = names(actual)
                loc = actual.sourceRange.start
                if not site(loc):
                    loc = n.location
                details = {"formal": formal, "actual": str(actual.syntax).strip() if actual.syntax else str(actual.constant or ""),
                           "direction": pin.direction.name, "formal_width": pin.type.bitWidth,
                           "actual_width": actual.type.bitWidth, "formal_signed": pin.type.isSigned,
                           "actual_signed": actual.type.isSigned}
                if pin.direction.name in ("In", "InOut"):
                    record(formal, "parent_connection", parent, loc, args, **details)
                if pin.direction.name in ("Out", "InOut"):
                    for dest in targets(actual):
                        record(dest, "child_output", parent, loc, [formal], **details)
        elif isinstance(n, (ast.ProceduralBlockSymbol, ast.ContinuousAssignSymbol)):
            body = n.parentScope.containingInstance
            if body:
                assignments(n.body if isinstance(n, ast.ProceduralBlockSymbol) else n.assignment, body.hierarchicalPath)
            return ast.VisitAction.Skip
        elif isinstance(n, ast.ValueSymbol):
            body = n.parentScope.containingInstance
            if body:
                path = n.hierarchicalPath
                symbols[path] = {"instance": body.hierarchicalPath, "declaration": site(n.location)}
                init = getattr(n, "initializer", None)
                if init is not None:
                    owner = body.hierarchicalPath
                    if isinstance(n, ast.ParameterSymbol) and n.isOverridden and body.parentInstance.parentScope.containingInstance:
                        owner = body.parentInstance.parentScope.containingInstance.hierarchicalPath
                    record(path, "parameter" if isinstance(n, ast.ParameterSymbol) else "initializer", owner,
                           init.sourceRange.start, names(init), value=str(n.value) if isinstance(n, ast.ParameterSymbol) else None)
    root = comp.getRoot()
    root.visit(visit)
    if trace_reads is not None:
        # Trace arguments only. A DUT mentioned by a diagnostic or an if guard is not a sample.
        def trace_call(node):
            if not isinstance(node, ast.CallExpression):
                return
            if node.subroutineName in ("$display", "$write", "$strobe") and node.arguments:
                text = node.arguments[0]
                if isinstance(text, ast.StringLiteral) and text.value.startswith("RVG_TRACE "):
                    trace_reads.update(names(node))
            elif not node.isSystemCall and isinstance(node.subroutine, ast.SubroutineSymbol):
                for arg, value in zip(node.subroutine.arguments, node.arguments):
                    if arg.direction == ast.ArgumentDirection.In:
                        record(arg.hierarchicalPath, "argument", node.subroutine.hierarchicalPath,
                               node.sourceRange.start, names(value))
        root.visit(trace_call)
    engine = pyslang.DiagnosticEngine(manager)
    errors = [{"message": engine.formatMessage(d), "location": site(d.location)} for d in comp.getAllDiagnostics() if d.isError()]
    return symbols, drivers, errors, sources, instances, monitors


def diagnose(files, stage, log, signal=None, top=None, includes=(), max_depth=8, module=None):
    files = [Path(f).resolve(strict=True) for f in files]
    if not files or not (log.strip() or signal) or max_depth < 0:
        raise ValueError("提供源清单及日志/信号，追踪深度须非负")
    symbols, drivers, errors, sources, instances, monitors = index_design(files, includes, top)
    event = first_event(log, list(dict.fromkeys([*files, *sources])))
    location = event["location"]
    if location:
        lines = sources.get(Path(location["file"]))
        if lines is None:
            lines = read_text(location["file"]).splitlines()
        if 0 < location["line"] <= len(lines):
            location["code"] = lines[location["line"]-1].strip()
    seeds = set()
    if signal:
        seeds = {p for p in symbols if p == signal} or {p for p in symbols if p.endswith("." + signal)}
        if not seeds:
            base = re.sub(r"\[\d+(?::\d+)?\]$", "", signal)
            seeds = {p for p in symbols if p == base or p.endswith("." + base)}
    else:
        # 优先采用日志明确写出的层次信号。否则按工具行号找涉及的赋值、控制和声明。
        tokens = re.findall(r"[A-Za-z_$][\w$]*(?:\[\d+\])?(?:\.[\w$]+(?:\[\d+\])?)+", event["message"])
        seeds = set(tokens) & symbols.keys()
        if not seeds and location and "code" in location:
            def same(pos):
                return pos and pos["file"] == location["file"] and pos["line"] == location["line"]
            seeds = set(monitors.get((location["file"], location["line"]), ())) & symbols.keys()
            if not seeds:
                seeds = {p for p, rows in drivers.items() if any(same(r) or any(same(c) for c in r.get("conditions", [])) for r in rows)}
            if not seeds:
                seeds = {p for p, s in symbols.items() if same(s["declaration"])}
        scope = re.search(r"\bScope:\s*([\w.$\[\]]+)", event["message"])
        if scope and scope[1] in instances and len(seeds) > 1:
            local = {p for p in seeds if symbols[p]["instance"] == scope[1]}
            if local:
                seeds = local
    if module:
        seeds = {p for p in seeds if instances[symbols[p]["instance"]][4] == module}
    report = {"passed": True, "stage": stage, "problem": event, "elaboration_errors": errors, "hierarchy_complete": not errors,
              "candidate_signals": sorted(seeds), "direct": [], "parents": [], "upstream": [], "depth_limit": []}
    if signal:
        report["requested_signal"] = signal
    if len(seeds) != 1:
        report["status"] = "ambiguous" if seeds else "location_only" if not signal and location and "code" in location else "unresolved"
        report["passed"] = report["status"] == "location_only"
        if location and "code" in location:
            report["direct"].append({"kind": "reported_site", **location})
            # 没有唯一信号时只列实例调用位置，不把层次关系当成驱动关系。
            for path, (_, _, start, end, _) in instances.items():
                if start and end and start["file"] == location["file"] and start["line"] <= location["line"] <= end["line"]:
                    child = path
                    for depth in range(1, max_depth + 1):
                        parent, call = instances[child][:2]
                        if not parent or not call:
                            break
                        report["parents"].append({"kind": "caller_context", "child": child, "instance": parent,
                                                  "depth": depth, **call})
                        child = parent
        return report
    seed = seeds.pop()
    owner = symbols[seed]["instance"]
    report.update(status="traced" if drivers.get(seed) else "declaration_only",
                  signal=seed, declaration=symbols[seed]["declaration"], boundaries=[])
    queue, seen = deque([(seed, 0, owner, True)]), set()
    while queue:
        name, depth, origin, direct_path = queue.popleft()
        if name in seen:
            continue
        seen.add(name)
        if not drivers.get(name) and name in symbols:
            report["boundaries"].append({"signal": name, **symbols[name]})
        for row in drivers.get(name, []):
            is_parent = row["kind"] == "parent_connection" or origin.startswith(row["instance"] + ".")
            bucket = "parents" if is_parent else "direct" if direct_path else "upstream"
            report[bucket].append({"depth": depth, **row})
            for parent in [*row["data"], *row["controls"]]:
                if depth < max_depth:
                    child = row["kind"] == "child_output" and parent in symbols
                    queue.append((parent, depth+1, symbols[parent]["instance"] if child else origin,
                                  direct_path and child))
                elif parent not in seen:
                    report["depth_limit"].append(parent)
    if not report["direct"] and report["declaration"]:
        report["direct"].append({"kind": "signal_declaration", "target": seed, **report["declaration"]})
    return report


if __name__ == "__main__":
    import sys
    from verilog_generator.__main__ import main
    sys.exit(main(["diagnose", *sys.argv[1:]]))
