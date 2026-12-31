"""Read-only, source-level RTL hierarchy and signal dependencies for the schematic viewer."""
from collections import defaultdict
from pathlib import Path
import hashlib
import json
import re

import pyslang
from pyslang import ast

from verilog_generator.rtl.parse import parse_files
from verilog_generator.workspaces.layout import protected


def project_files(root, sources=(), includes=()):
    """Select only HDL owned by this project. The simulator top is often a testbench."""
    root = Path(root).resolve(strict=True)

    def local(name):
        path = Path(name)
        path = path if path.is_absolute() else root / path
        if (not path.is_relative_to(root) or ".." in path.parts or
                any(protected(d) for d in (path, *path.parents) if d.is_relative_to(root))):
            raise ValueError(f"路径越界或链接不受支持 {name}")
        return path

    def read_json(name):
        path = local(name)
        return json.loads(path.read_bytes()) if path.is_file() else {}

    legacy = local("spec.json").is_file() or local("model.py").is_file()
    task = read_json(".readable-verilog/task.json" if legacy else "reports/workflow/task.json")
    inputs = task.get("inputs", {})
    spec = read_json("spec.json" if legacy else "docs/spec/spec.json")
    candidates = sources or inputs.get("sources")
    if not candidates:
        folder = local("rtl")
        if folder.is_dir():
            candidates = sorted(f for f in folder.rglob("*") if f.suffix.lower() in (".v", ".sv"))
        else:
            candidates = sorted(f for f in root.iterdir() if f.suffix.lower() in (".v", ".sv")
                                and not f.stem.lower().startswith("tb_") and not f.stem.lower().endswith("_tb"))
    files = list(dict.fromkeys(local(name) for name in candidates))
    if not files or any(not p.is_file() or p.suffix.lower() not in (".v", ".sv") for p in files):
        raise ValueError("未找到有效的 Verilog 源清单。请指定 --source 或检查 rtl 目录。")
    inc = [local(d) for d in (includes or inputs.get("includes", []))]
    if not all(p.is_dir() for p in inc):
        raise ValueError("include 目录不存在")
    return files, inc, spec.get("model_top") or spec.get("name")


def text_of(obj):
    syntax = getattr(obj, "syntax", None)
    return str(syntax).strip() if syntax is not None else ""


def bindings(instance):
    """Map named and ordered overrides to their formal parameters and AST sites."""
    bound = {}
    parent = getattr(instance.syntax, "parent", None)
    args = getattr(parent, "parameters", None)
    if args:
        public = iter(p.name for p in instance.body.parameters if not p.isLocalParam)
        for arg in args.parameters:
            if not hasattr(arg, "expr"):
                continue
            name = arg.name.valueText if hasattr(arg, "name") else next(public, None)
            bound[name] = arg
    return bound


def signature(instance):
    """Keep the declared default, the parent binding and the elaborated value separate."""
    bound = bindings(instance)
    params = []
    for p in instance.body.parameters:
        init = getattr(p.syntax, "initializer", None)
        value = str(p.value)
        default = str(init.expr).strip() if init else ""
        expr = getattr(bound.get(p.name), "expr", None)
        binding = str(expr).strip() if expr is not None else ""
        string_value = (binding or default).startswith('"')
        if string_value:
            value = binding or default
        elif p.type.isIntegral and not p.value.value.hasUnknown:
            value = str(int(p.value.value))
        params.append({"name":p.name, "value":value, "local":p.isLocalParam,
                       "binding":binding, "overridden":p.isOverridden,
                       "default":default,
                       "previewable":not p.isLocalParam and p.type.isIntegral and bool(re.fullmatch(r"-?\d+", value))})
    return params


def ports_of(instance):
    return [{"label":p.name, "dir":p.direction.name, "width":p.type.bitWidth,
             "range":str(p.type.fixedRange) if p.type.hasFixedRange else ""}
            for p in instance.body.portList]


def elaborate(tree, top=None, params=None):
    opts = ast.CompilationOptions()
    if top:
        opts.topModules = {top}
    if params:
        opts.paramOverrides = [f"{k}={v}" for k,v in params.items()]
    comp = ast.Compilation(pyslang.Bag([opts]))
    comp.addSyntaxTree(tree)
    instances = list(comp.getRoot().topInstances)
    return comp, instances


def contents(scope):
    """Flatten active generate scopes within this level but stop at child instances."""
    for obj in scope:
        if getattr(obj, "isUninstantiated", False):
            continue
        if obj.kind.name == "GenerateBlockArray":
            for entry in obj.entries:
                if not entry.isUninstantiated:
                    yield from contents(entry)
        elif obj.kind.name == "GenerateBlock":
            yield from contents(obj)
        elif obj.kind.name == "InstanceArray":
            for entry in obj.elements:
                if entry.kind.name == "InstanceArray":
                    yield from contents([entry])
                else:
                    yield entry
        else:
            yield obj


def graph_for(instance, location, sites=None):
    path = instance.hierarchicalPath
    prefix = instance.body.hierarchicalPath + "."
    nodes, children, unresolved = [], [], []
    drivers, loads = defaultdict(list), defaultdict(list)
    seen = defaultdict(int)
    ranges = {}

    def signal_type(symbol):
        dtype = symbol.type
        while dtype.isUnpackedArray:
            dtype = dtype.arrayElementType
        ranges[local(symbol)] = str(dtype.fixedRange) if dtype.hasFixedRange else ""
        return dtype.bitWidth

    def local(symbol):
        return symbol.hierarchicalPath.removeprefix(prefix)

    def node(kind, name, title, symbol, **fields):
        key = f"{'module' if kind == 'missing' else kind}:{name}"
        seen[key] += 1
        item = dict(id=key if seen[key]==1 else f"{key}#{seen[key]}", kind=kind, name=name,
                    title=title, pins=[], src=location(symbol), **fields)
        if sites is not None:
            sites.setdefault("nodes",{})[path,item["id"]] = symbol
        nodes.append(item)
        return item

    def pin(item, label, direction, width, refs, expression="", packed=""):
        index = len(item["pins"])
        item["pins"].append(dict(label=label, dir=direction, width=width, expr=expression, range=packed))
        for signal, bits in refs:
            end = (item["id"], index, bits)
            if direction in ("Out", "InOut"):
                drivers[signal].append(end)
            if direction in ("In", "InOut"):
                loads[signal].append(end)

    def references(expr):
        """Bounds are used only when statically known. Dynamic indices are reads."""
        refs = {}
        def visit(e):
            bits = None
            if isinstance(e, (ast.ElementSelectExpression, ast.RangeSelectExpression)):
                base = e.value
                if not isinstance(base, ast.NamedValueExpression):
                    return
                if isinstance(e, ast.ElementSelectExpression):
                    e.selector.visit(visit)
                    if e.selector.constant and not e.selector.constant.value.hasUnknown and not base.type.isUnpackedArray:
                        idx = int(e.selector.constant.value)
                        bits = (idx,idx)
                elif (e.left.constant and e.right.constant and not e.left.constant.value.hasUnknown
                      and not e.right.constant.value.hasUnknown):
                    left, right = int(e.left.constant.value), int(e.right.constant.value)
                    if e.selectionKind.name != "Simple":
                        right = left + (right-1) * (1 if e.selectionKind.name=="IndexedUp" else -1)
                    bits = tuple(sorted((left,right)))
                else:
                    e.left.visit(visit)
                    e.right.visit(visit)
                symbol = base.symbol
            elif isinstance(e, ast.NamedValueExpression):
                symbol = e.symbol
            else:
                return
            if isinstance(symbol, (ast.NetSymbol, ast.VariableSymbol)):
                refs[local(symbol),bits] = signal_type(symbol)
            return ast.VisitAction.Skip
        if expr is not None:
            expr.visit(visit)
        return refs

    def targets(expr):
        if isinstance(expr, ast.ConcatenationExpression):
            for part in expr.operands:
                yield from targets(part)
        elif isinstance(expr, (ast.ElementSelectExpression, ast.RangeSelectExpression)):
            base = expr.value
            while isinstance(base, (ast.ElementSelectExpression, ast.RangeSelectExpression)):
                base = base.value
            if isinstance(base, ast.NamedValueExpression):
                for ref,width in references(expr).items():
                    if ref[0] == local(base.symbol):
                        yield ref, width
        elif isinstance(expr, ast.NamedValueExpression):
            yield (local(expr.symbol),None), signal_type(expr.symbol)

    ports = {p.internalSymbol for p in instance.body.portList if p.internalSymbol}
    signals = {}
    for port in instance.body.portList:
        direction = port.direction.name
        wire = local(port.internalSymbol) if port.internalSymbol else port.name
        item = node("port", port.name, direction, port, width=port.type.bitWidth,
                    range=str(port.type.fixedRange) if port.type.hasFixedRange else "")
        pin(item, port.name, {"In":"Out","Out":"In"}.get(direction,"InOut"),
            port.type.bitWidth, [(wire,None)], packed=item['range'])
    for obj in contents(instance.body):
        if isinstance(obj,(ast.NetSymbol,ast.VariableSymbol)) and obj not in ports and obj.syntax:
            signals[local(obj)] = obj
            if sites is not None:
                sites.setdefault("signals",{})[path,local(obj)] = obj
        if isinstance(obj, ast.InstanceSymbol):
            child = obj.hierarchicalPath
            children.append(obj)
            item = node("module", local(obj), obj.definition.name, obj, path=child)
            for conn in obj.portConnections:
                e = conn.expression
                if isinstance(e,ast.AssignmentExpression):
                    e = e.left
                direction = conn.port.direction.name
                while isinstance(e, ast.ConversionExpression) and e.isImplicit:
                    e = e.operand
                refs = references(e) if direction == "In" else dict(targets(e))
                expression = text_of(e)
                if (direction == "In" and expression and not isinstance(e, (
                        ast.NamedValueExpression, ast.ElementSelectExpression, ast.RangeSelectExpression))):
                    # Keep multi-operand connections distinct from a direct wire.
                    value = local(obj)+"."+conn.port.name
                    term = node("expression", value, expression, obj, statements=[expression])
                    for ref, width in refs.items():
                        pin(term,ref[0],"In",width,[ref],packed=ranges.get(ref[0],""))
                    refs = [("expr:"+value,None)]
                    pin(term, "result","Out",e.type.bitWidth,refs)
                packed = str(conn.port.type.fixedRange) if conn.port.type.hasFixedRange else ""
                pin(item,conn.port.name,direction,conn.port.type.bitWidth,refs,expression,packed)
        elif obj.kind.name == "UninstantiatedDef":
            unresolved.append(local(obj))
            item = node("missing",local(obj),obj.definitionName,obj)
            for i,e in enumerate(obj.portConnections):
                label = obj.portNames[i] if i<len(obj.portNames) else f"#{i+1}"
                pin(item,label,"Unknown",0,[],text_of(e))
        elif isinstance(obj, (ast.ContinuousAssignSymbol, ast.ProceduralBlockSymbol)) or (
                isinstance(obj,ast.NetSymbol) and obj.initializer is not None):
            reads, writes, statements = {}, {}, []
            def scan(e):
                if isinstance(e,ast.AssignmentExpression):
                    dest = dict(targets(e.left))
                    writes.update(dest)
                    reads.update({r:w for r,w in references(e.left).items() if r not in dest})
                    reads.update(references(e.right))
                    statements.append(text_of(e))
                    return ast.VisitAction.Skip
                if isinstance(e,(ast.NamedValueExpression,ast.ElementSelectExpression,ast.RangeSelectExpression)):
                    reads.update(references(e))
                    return ast.VisitAction.Skip
            if isinstance(obj,ast.ProceduralBlockSymbol):
                if not obj.procedureKind.name.startswith("Always"):
                    continue
                obj.body.visit(scan)
                timing = getattr(obj.body,"timing",None)
                title = "always " + (text_of(timing) or obj.procedureKind.name)
                kind = "always"
            elif isinstance(obj,ast.ContinuousAssignSymbol):
                obj.assignment.visit(scan)
                kind, title = "assign", "assign"
            else:
                reads.update(references(obj.initializer))
                writes[(local(obj),None)] = signal_type(obj)
                statements.append(text_of(obj))
                kind,title = "assign","wire"
            label = ", ".join(dict.fromkeys(r[0] for r in writes)) or title
            if kind == "assign" and len(writes)==1 and obj.kind.name=="ContinuousAssign":
                label = text_of(obj.assignment.left) or label
            if local(obj) and local(obj) != path:
                label = local(obj) + "." + label if kind=="always" or obj.kind.name=="ContinuousAssign" else label
            item = node(kind,label,title,obj,statements=statements)
            for direction, group in (("In",reads),("Out",writes)):
                for signal in dict.fromkeys(r[0] for r in group):
                    refs = [r for r in group if r[0] == signal]
                    pin(item,signal,direction,group[refs[0]],refs,packed=ranges.get(signal,""))
    edges = []
    for signal, sinks in loads.items():
        for start,si,a in drivers[signal]:
            for end,ei,b in sinks:
                if start == end and si == ei or (a and b and (a[1]<b[0] or b[1]<a[0])):
                    continue
                edges.append({"signal":signal, "source":start,"out":si,"target":end,"in":ei})
    return dict(path=path, module=instance.definition.name, params=signature(instance),
                ports=ports_of(instance), src=location(instance.body), nodes=nodes,
                edges=edges, unresolved=unresolved, signals=list(signals)), children

def extract(root, sources=(), includes=(), top=None, overrides=None, *, sites=None, strict=False):
    """Build an immutable, JSON-compatible snapshot. Keep source positions project-relative."""
    root = Path(root).resolve(strict=True)
    files, inc, configured = project_files(root,sources,includes)
    mgr, tree = parse_files(files, inc, systemverilog=any(p.suffix.lower()==".sv" for p in files))
    texts, paths = {}, {}
    for buf in mgr.getAllBuffers():
        path = Path(mgr.getFullPath(buf))
        if not path.is_absolute():
            continue
        if not path.resolve().is_relative_to(root) or protected(path):
            raise ValueError("引用文件超出当前工程，未生成快照")
        paths[buf] = path.relative_to(root).as_posix()
        texts[paths[buf]] = mgr.getSourceText(buf).removesuffix("\0")
    digest = hashlib.sha256(json.dumps([top or configured, texts],sort_keys=True).encode()).hexdigest()
    comp, roots = elaborate(tree, top or configured, overrides)
    # Normal viewing can show unfinished modules. A write needs the whole hierarchy.
    unsafe = {pyslang.Diags.PortWidthExpand, pyslang.Diags.PortWidthTruncate,
              pyslang.Diags.VectorLiteralOverflow, pyslang.Diags.RangeOOB, pyslang.Diags.IndexOOB}
    errors = [d for d in comp.getAllDiagnostics() if
              (d.isError() and (strict or str(d.code) != "DiagCode(UnknownModule)")) or
              (strict and d.code in unsafe)]
    if errors:
        raise ValueError(pyslang.DiagnosticEngine.reportAll(mgr, errors[:10]))
    if len(roots)!=1:
        names = ", ".join(s.name for s in roots)
        raise ValueError(f"请用 --top 指定唯一设计顶层。候选模块 {names or '无'}")

    def location(obj):
        loc = mgr.getFullyOriginalLoc(obj.location)
        file = paths.get(loc.buffer)
        if not file:
            return None
        end = obj.syntax.sourceRange.end if obj.syntax else loc
        return {"file": file, "line":mgr.getLineNumber(loc),
                "end":mgr.getLineNumber(end) if end.buffer==loc.buffer else mgr.getLineNumber(loc)}

    graphs = {}
    instances = {}
    pending = list(roots)
    while pending:
        obj = pending.pop()
        graph, children = graph_for(obj, location, sites)
        graphs[graph["path"]] = graph
        instances[graph["path"]] = obj
        pending.extend(reversed(children))
    from .parameters import describe
    describe(mgr, instances, graphs, files)
    if sites is not None:
        sites.update(manager=mgr, compilation=comp, instances=instances, files=files, includes=inc)
    return {"project":root.name, "top":roots[0].name, "revision":digest,
            "graphs":graphs, "files":texts, "rtlFiles":[f.relative_to(root).as_posix() for f in files]}


def integer_values(values):
    if not isinstance(values,dict) or not values:
        raise ValueError("请选择可修改的整数参数")
    result = {}
    for name,value in values.items():
        if not re.fullmatch(r"-?[0-9]{1,10}",str(value)) or not -(2**31)<=int(value)<2**31:
            raise ValueError("请输入 32 位范围内的十进制整数")
        result[name] = str(int(value))
    return result


def preview(snapshot, root, sources, includes, path, values):
    """Re-elaborate just the selected definition. Never modify any source or run project tools."""
    if path not in snapshot["graphs"] or not isinstance(values,dict):
        raise ValueError("实例或参数无效")
    target = snapshot["graphs"][path]
    allowed = {p["name"] for p in target["params"] if p["previewable"]}
    if not values or not set(values).issubset(allowed):
        raise ValueError("请选择可修改的整数参数")
    params = {p["name"]:p["value"] for p in target["params"] if p["previewable"] and p["overridden"]}
    params.update(integer_values(values))
    new = extract(root,sources,includes,target["module"],params)
    if new["files"] != snapshot["files"]:
        raise ValueError("源文件已改变，请刷新后再预览")
    graph = new["graphs"][new["top"]]
    return {"params": graph["params"], "ports":graph["ports"], "instances":len(new["graphs"])-1}
