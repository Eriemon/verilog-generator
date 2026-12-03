"""Route work on existing RTL and capture the implementation before handing it to the owning skill."""
import re
from pathlib import Path

import pyslang

from .checks.structure import nodes
from .models.golden import digest
from .rtl.parse import parse_files


def task_type(requested, goal, previous):
    if requested is not None:
        if requested not in {"design", "debug", "optimize"}:
            raise ValueError("任务类型应为 design、debug 或 optimize")
        return requested
    if not goal or goal.strip() == previous.get("objective"):
        return previous.get("task_type", "design")
    # The host supplies its semantic choice explicitly. Recognize common direct CLI requests too.
    intent = re.search(r"新建|新写|编写|设计一个|实现一个|\bdesign (?:an? |the )|排查|排错|调试|修复|修正|定位|优化|化简|压缩|打拍|流水化|"
                       r"\b(?:implement|create|write|debug|debugging|diagnose|fix|troubleshoot|optimi[sz](?:e|ation)|simplify|pipeline(?=\s+(?:the|this|an?|my|our|existing)\b))\b",
                       goal, re.IGNORECASE | re.ASCII)
    verb = intent.group().lower() if intent else ""
    if verb in {"排查", "排错", "定位", "调试", "修复", "修正", "debug", "debugging", "diagnose", "fix", "troubleshoot"}:
        return "debug"
    if verb in {"优化", "化简", "压缩", "打拍", "流水化", "optimize", "optimise", "optimization", "optimisation", "simplify", "pipeline"}:
        return "optimize"
    if not verb and re.search(r"报错|失配|错一拍|不符合预期|仿真失败|mismatch|failing test", goal, re.I):
        return "debug"
    if not verb and re.search(r"降低功耗|减少面积|缩短关键路径|提高吞吐|reduce (area|latency|power)", goal, re.I):
        return "optimize"
    return "design"


def source_spec(files, includes):
    """Record source-level behavior even when a faulty design cannot elaborate."""
    hashes = {str(path): digest(Path(path)) for path in files}
    manager, tree = parse_files(files, includes, systemverilog=any(Path(p).suffix.lower() == ".sv" for p in files))
    modules = []
    for module in nodes(tree.root, {"ModuleDeclaration"}):
        location = module.sourceRange.start
        facts = []
        for n in nodes(module, {"PortDeclaration", "ParameterDeclarationStatement", "AlwaysBlock",
                                "AlwaysFFBlock", "AlwaysCombBlock", "AlwaysLatchBlock", "InitialBlock",
                                "ContinuousAssign", "HierarchyInstantiation"}):
            loc = n.sourceRange.start
            fact = {"kind": n.kind.name, "file": str(manager.getFileName(loc)),
                    "line": manager.getLineNumber(loc), "source": str(n).strip()}
            if n.kind.name in {"AlwaysBlock", "AlwaysFFBlock", "AlwaysCombBlock", "AlwaysLatchBlock", "InitialBlock", "ContinuousAssign"}:
                control = getattr(getattr(n, "statement", None), "timingControl", None)
                if control:
                    fact["event"] = str(control).strip()
                fact["writes"] = sorted({str(expr.left).strip() for expr in
                                         nodes(n, {"AssignmentExpression", "NonblockingAssignmentExpression"})})
            facts.append(fact)
        modules.append({"module": module.header.name.valueText, "file": str(manager.getFileName(location)),
                        "line": manager.getLineNumber(location), "interface": str(module.header).strip(),
                        "implementation": facts})
    for buffer in manager.getAllBuffers():
        path = manager.getFullPath(buffer)
        if path.is_file() and str(path.resolve()) not in hashes:
            hashes[str(path.resolve())] = digest(path)
    if any(digest(Path(p)) != sha for p, sha in hashes.items()):
        raise ValueError("读取期间 RTL 已改变，请重新调度")
    return {"scope": "从指定的 RTL 和 include 上下文提取的现状；预期行为由需求、协议或独立测试确定。",
            "sources_sha256": hashes, "includes": includes, "modules": modules,
            "parse_diagnostics": pyslang.DiagnosticEngine.reportAll(manager, tree.diagnostics)}


FLOWS = {
    "debug": [
        ("spec", "对照现状规格与已有需求，区分源码行为、独立期望及待核实项。解析失败时以原始诊断为首条证据。"),
        ("debug", "用原日志、波形或可重放激励复现首个异常，记录条件、期望、实际和直接驱动。仅请求定位时交付根因及证据。"),
        ("edit", "请求包含修复且已定位 RTL 根因时做最小修改；TB、规格或环境问题转对应主责。"),
        ("verify", "修复后重放原失败用例及相邻正常情况，记录工具、源码版本和结果。"),
    ],
    "optimize": [
        ("review", "从原版源码和现有 TB 确定接口、逐拍行为、约束及优化指标；在改动前保存原版和同口径基线。"),
        ("edit", "在候选副本中优化。按目标选用代码压缩、分支化简、比较优化或组合路径流水化；插入寄存器前核对允许的延迟和吞吐。"),
        ("verify", "对原版与候选做等价检查。流水化按批准的拍差或握手事务比对；用相同参数、工具和约束复测目标指标。"),
    ],
}
