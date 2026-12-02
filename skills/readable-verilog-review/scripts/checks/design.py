"""只读静态检查。一次编译共用语法树、展开信息与数据流诊断。"""
import pyslang
from pyslang import analysis, ast, syntax

from verilog_generator.rtl.parse import parse_files
from verilog_generator.checks.structure import drivers, module_findings, nodes


def architecture(tree):
    """输出可证实的源级下界，无法展开的组合锥以待审方式标记。"""
    results = []
    def inspect(node):
        if not isinstance(node, syntax.SyntaxNode):
            return
        if node.kind.name not in {"AssignmentExpression", "NonblockingAssignmentExpression"}:
            return
        if node.parent is not None and node.parent.kind.name == "ContinuousAssign":
            return
        reads, operations = set(), []
        def expression(part):
            if not isinstance(part, syntax.SyntaxNode):
                return
            if part.kind.name == "IdentifierName":
                reads.add(part.identifier.valueText)
            if hasattr(part, "operatorToken") or part.kind.name == "ConditionalExpression":
                operations.append(part.kind.name)
        node.right.visit(expression)
        if len(operations) > 3:
            results.append(("finding", f"单个赋值右侧已有 {len(operations)} 个运算", node))
        elif len(reads) > 3:
            results.append(("review", f"右侧引用 {len(reads)} 个名称，需区分常量与运行时来源", node))
    tree.root.visit(inspect)
    return results


def review(files, includes, architecture_checks=False):
    manager, tree = parse_files(files, includes)
    compilation = ast.Compilation()
    compilation.addSyntaxTree(tree)
    diagnostics = list(compilation.getAllDiagnostics())
    structural = []
    if not any(d.isError() for d in diagnostics):
        analyzer = analysis.AnalysisManager()
        analyzer.analyze(compilation)
        diagnostics.extend(analyzer.getDiagnostics())
        structural.extend(drivers(compilation, analyzer))
        for module in nodes(tree.root, {"ModuleDeclaration"}):
            structural.extend(module_findings(module, architecture_checks))
    engine = pyslang.DiagnosticEngine(manager)
    findings = []
    for level, rule, message, location in structural:
        findings.append({"level": level, "rule": rule, "message": message,
                         "file": str(manager.getFileName(location)), "line": manager.getLineNumber(location)})
    for diag in diagnostics:
        findings.append({"level": "error" if diag.isError() else "warning",
                         "file": str(manager.getFileName(diag.location)),
                         "line": manager.getLineNumber(diag.location),
                         "rule": str(diag.code), "message": engine.formatMessage(diag)})
    if architecture_checks:
        for level, message, node in architecture(tree):
            loc = node.sourceRange.start
            findings.append({"level": level, "file": str(manager.getFileName(loc)),
                             "line": manager.getLineNumber(loc), "rule": "architecture", "message": message})
    return {"passed": not any(f["level"] in {"error", "finding"} for f in findings),
            "findings": findings, "architecture": "source_lower_bound" if architecture_checks else "not_run"}


if __name__ == "__main__":
    import sys
    from verilog_generator.__main__ import main
    sys.exit(main(["review", *sys.argv[1:]]))
