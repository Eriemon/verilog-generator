"""基于同一语法树检查 RTL；按需写回注释对齐并从磁盘复核。"""
import hashlib
from pathlib import Path

import pyslang
from pyslang import analysis, ast, syntax

from verilog_generator.rtl.parse import parse_files
from verilog_generator.formatting.render import replace_source
from verilog_generator.checks.structure import continuous_findings, drivers, module_findings, nodes, process_comments, signal_comments
from verilog_generator.checks.procedural_paths import procedural_findings
from verilog_generator.checks.comments import body_comments, header_findings, is_comment_rule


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


def review(files, includes, architecture_checks=False, *, hardware=True, comment_files=None, labels=None, fix_alignment=False, testbench_comments_only=False):
    manager, tree = parse_files(files, includes)
    if testbench_comments_only:
        diagnostics = list(tree.diagnostics)
    else:
        compilation = ast.Compilation()
        compilation.addSyntaxTree(tree)
        diagnostics = list(compilation.getAllDiagnostics())
    structural = []
    sources, edits = {}, {}
    owned = {Path(p).resolve() for p in (files if comment_files is None else comment_files)}
    elaborated = not any(d.isError() for d in diagnostics)
    if elaborated:
        if not testbench_comments_only:
            analyzer = analysis.AnalysisManager()
            analyzer.analyze(compilation)
            diagnostics.extend(analyzer.getDiagnostics())
            structural.extend(drivers(compilation, analyzer))
            structural.extend(continuous_findings(compilation, architecture_checks))
            if hardware:
                structural.extend(procedural_findings(compilation))
        for module in nodes(tree.root, {"ModuleDeclaration"}):
            if testbench_comments_only and Path(manager.getFileName(module.header.name.location)).resolve() not in owned:
                continue
            structural.extend(header_findings(module))
            structural.extend(body_comments(module, labels))
            structural.extend(signal_comments(module, manager, sources, edits))
            structural.extend(process_comments(module, testbench=testbench_comments_only))
            if not testbench_comments_only:
                structural.extend(module_findings(module, architecture_checks))
    if fix_alignment and edits:
        editable = {Path(p).resolve() for p in files if not Path(p).is_symlink()} & owned
        aligned = {}
        for buffer, changes in edits.items():
            path = Path(manager.getFullPath(buffer))
            if path.resolve() not in editable:
                continue
            original = sources[buffer]
            updated = bytearray(original)
            for (start, end), spaces in sorted(changes.items(), reverse=True):
                updated[start:end] = spaces
            replace_source(path, original, updated)
            aligned[str(path.resolve())] = hashlib.sha256(updated).hexdigest()
        if aligned:
            report = review(files, includes, architecture_checks, hardware=hardware, comment_files=owned, labels=labels,
                            testbench_comments_only=testbench_comments_only)
            report["aligned_files"] = aligned
            return report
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
    checked = hardware and not testbench_comments_only and not any(d.isError() for d in diagnostics)
    structural_passed = not any(f["level"] in {"error", "finding"} for f in findings)
    comments_passed = None
    if elaborated:
        comments_passed = not any(is_comment_rule(f["rule"]) and Path(f["file"]).resolve() in owned for f in findings)
    return {"passed": structural_passed and comments_passed, "structural_passed": structural_passed,
            "comments_passed": comments_passed, "aligned_files": {},
            "findings": findings, "procedural_paths_checked": checked, "continuous_drivers_checked": checked,
            "architecture": "source_lower_bound" if architecture_checks else ("procedural_paths" if checked else "not_run")}


if __name__ == "__main__":
    import sys
    from verilog_generator.__main__ import main
    sys.exit(main(["review", *sys.argv[1:]]))
