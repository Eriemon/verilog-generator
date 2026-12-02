"""从真实 wrapper 或 stub 取得正式端口，另行核对 Vivado 的命名连接模板。"""
from pathlib import Path

import pyslang
from pyslang import ast, syntax
from verilog_generator.rtl.parse import parse_files


def inspect_ports(files, top, instance=None, includes=(), veo=None):
    systemverilog = any(Path(path).suffix.lower() == ".sv" for path in files)
    manager, tree = parse_files(files, includes, systemverilog=systemverilog)
    options = ast.CompilationOptions()
    options.topModules = {top}
    options.flags = ast.CompilationFlags.IgnoreUnknownModules
    compilation = ast.Compilation(pyslang.Bag([options]))
    compilation.addSyntaxTree(tree)
    root = compilation.getRoot()
    errors = [d for d in compilation.getAllDiagnostics() if d.isError()]
    if errors:
        raise ValueError(pyslang.DiagnosticEngine.reportAll(manager, errors))
    selected = []

    def visit(symbol):
        if isinstance(symbol, ast.InstanceSymbol) and symbol.hierarchicalPath == (instance or top):
            selected.append(symbol)

    root.visit(visit)
    if len(selected) != 1:
        raise ValueError(f"未找到指定实例: {instance or top}")
    symbol = selected[0]
    directions = {"In": "input", "Out": "output", "InOut": "inout"}
    rows = []
    for port in symbol.body.portList:
        rows.append({
            "name": port.name,
            "direction": directions.get(port.direction.name, port.direction.name),
            "bits": port.type.bitWidth,
            "type": str(port.type),
            "file": str(manager.getFullPath(port.location.buffer)),
            "line": manager.getLineNumber(port.location),
        })
    result = {"passed": True, "module": symbol.definition.name, "instance": symbol.hierarchicalPath,
              "scope": "formal_ports_only", "ports": rows}
    if veo:
        text = Path(veo).read_text(encoding="utf-8-sig")
        template = syntax.SyntaxTree.fromText("module port_check;\n" + text + "\nendmodule")
        if any(d.isError() for d in template.diagnostics):
            raise ValueError("无法解析 .veo 实例化模板")
        instances = []
        for member in template.root.members:
            if isinstance(member, syntax.HierarchyInstantiationSyntax) and member.type.valueText == symbol.definition.name:
                instances.extend(item for item in member.instances if isinstance(item, syntax.SyntaxNode))
        if len(instances) != 1:
            raise ValueError("模板须包含一个与所选模块定义同名的实例化类型")
        mapped, unconnected = set(), []
        for pin in instances[0].connections:
            if not isinstance(pin, syntax.SyntaxNode):
                continue
            if pin.kind.name != "NamedPortConnection" or pin.name.valueText in mapped:
                raise ValueError("模板存在非具名或重复的端口连接")
            mapped.add(pin.name.valueText)
            if not pin.expr and pin.openParen.rawText:
                unconnected.append(pin.name.valueText)
        declared = {p["name"] for p in rows}
        result["template"] = {"count": len(mapped), "only_in_wrapper": sorted(declared - mapped),
                              "only_in_template": sorted(mapped - declared), "explicitly_open": unconnected}
        result["passed"] = mapped <= declared
    return result


if __name__ == "__main__":
    import sys
    from verilog_generator.__main__ import main
    sys.exit(main(["bus-ports", *sys.argv[1:]]))
