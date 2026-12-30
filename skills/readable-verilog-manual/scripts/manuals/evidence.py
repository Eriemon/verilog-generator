"""Inventory existing design reports for the manual. Never invoke an EDA tool."""
import hashlib
import json
import os
from pathlib import Path
import re

from verilog_generator.workspaces.layout import protected
from .metrics import coverage_review, read_metrics


def report_files(root):
    """Look for report artifacts, excluding generated manuals and dispatch caches."""
    for parent, dirs, files in os.walk(root, followlinks=False):
        folder = Path(parent)
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in {
            "workflow", "release", "publication-pending", "node_modules", "__pycache__", "golden"
        } and (folder != root or d.lower() in {"prj", "sim", "reports", "coverage", "synth", "impl",
                                                "synthesis", "implementation"} or d.endswith(".runs"))
                         and not protected(folder / d))
        for name in sorted(files):
            path = folder / name
            if (path.suffix.lower() in {".json", ".rpt", ".txt", ".log", ".xml", ".csv", ".html", ".htm",
                                         ".ucdb", ".ucis", ".dat", ".sta", ".syr", ".pdf"}
                    and not protected(path) and path.is_file() and path.stat().st_size
                    and name not in {"delivery.json", "spec.json"}):
                yield path


def topics(name, summary):
    """Use stage and report labels for routing only, never infer metrics from file names."""
    text = re.sub(r"[_./\\-]+", " ", name.lower())
    labels = set()
    if re.search(r"coverage|覆盖率|\b(?:ucdb|ucis|cov)\b", text):
        if re.search(r"functional|covergroup|coverpoint|功能|交叉|\b(?:func|cross)\b", text):
            labels.add("功能覆盖率")
        if re.search(r"\b(?:code|line|branch|toggle|statement|condition|fsm|state)\b|代码", text):
            labels.add("代码覆盖率")
        if re.search(r"\bassertions?\b|断言", text):
            labels.add("断言覆盖率")
        if re.search(r"\brequirements?\b|需求", text):
            labels.add("需求覆盖率")
        if not labels or "verification" in text or "验证覆盖" in text:
            labels.add("验证覆盖率")
    if re.search(r"\b(?:simulation|simulate|xsim|vsim|vcs|simulator|sim (?:results?|log))\b|仿真结果", text) and not labels:
        labels.add("仿真结果")
    synth = re.search(r"\b(?:synth|synthesis|synthesized|map)\d*\b|综合", text)
    impl = re.search(r"\b(?:impl|implementation|implemented|routed|route|placed|fit)\d*\b|实现|布局布线", text)
    stage = "实现" if impl else "综合" if synth else ""
    if re.search(r"\b(?:utilization|utilisation|resources?|area|fit|resourceusage|lut|ff|dsp|bram|alm|cells)\b|资源利用|资源使用", text):
        labels.add(stage + "资源" if stage else "资源使用")
    if re.search(r"\b(?:timing|wns|tns|whs|ths|sta|slack)\b|时序报告|时序摘要", text):
        labels.add(stage + "时序分析")
    # One JSON report may contain several stage-specific summaries.
    for key, value in summary.items():
        if isinstance(value, dict) and key.lower() in {
            "synthesis", "implementation", "utilization", "resources", "coverage", "timing", "simulation"
        }:
            labels.update(topics(key + " " + " ".join(value), {}))
            if key == "simulation" and "coverage" in value:
                labels.update(topics("coverage", {"coverage": value["coverage"]}))
            if key == "coverage" and "verification" in value:
                labels.add("验证覆盖率")
    if labels & {"综合时序分析", "实现时序分析"}:
        labels.discard("时序分析")
    if (labels & {"代码覆盖率", "功能覆盖率", "断言覆盖率", "需求覆盖率"} and "verification coverage" not in text and "验证覆盖" not in text
            and not (isinstance(summary.get("coverage"), dict) and "verification" in summary["coverage"])):
        labels.discard("验证覆盖率")
    if labels & {"综合资源", "实现资源"}:
        labels.discard("资源使用")
    return labels


def inventory_reports(root, sources):
    """Return compact report facts and their binding to the current source inventory."""
    reports, issues = [], []
    tb = {p for p in sources if p.lower().endswith((".v", ".sv", ".vhd", ".vhdl", ".py"))
          and (p.startswith("tb/") or Path(p).stem.lower().startswith(("tb_", "testbench"))
               or Path(p).stem.lower().endswith("_tb"))}
    summary = {}
    spec = next((root / p for p in ("docs/spec/spec.json", "spec.json") if (root / p).is_file()), None)
    revision = hashlib.sha256(spec.read_bytes()).hexdigest() if spec else None
    for path in report_files(root):
        rel = path.relative_to(root).as_posix()
        primary = rel == "reports/verification.json"
        data = {}
        if path.suffix.lower() == ".json" and (primary or path.stat().st_size <= 8_000_000):
            try:
                parsed = json.loads(path.read_bytes())
                if isinstance(parsed, dict):
                    data = parsed
            except (ValueError, UnicodeError):
                if primary:
                    issues.append(f"{rel} 无法读取，请核对验证回执")
        fields = " ".join(k for k in data if k.lower() in {"functional", "code", "lut", "ff", "dsp", "bram", "alm",
                          "wns", "tns", "whs", "ths", "timing", "resources"} or
                          "coverage" in k.lower() or "utilization" in k.lower())
        labels = topics(rel + " " + str(data.get("stage", "")) + " " + fields, data)
        if path.suffix.lower() in {".rpt", ".txt", ".xml", ".csv", ".html", ".htm", ".sta"}:
            with path.open("rb") as stream:
                header = stream.read(16384).decode("utf-8", errors="replace").lower()
            hints = re.findall(r"design timing summary|worst negative slack|resource utilization|report_utilization|"
                               r"functional coverage|code coverage|verification coverage|covergroup|"
                               r"post[- ](?:synthesis|route|implementation)|逻辑资源使用|功能覆盖率|代码覆盖率|时序摘要", header)
            if hints:
                labels = topics(rel + " " + " ".join(hints), data)
        if primary:
            # Keep any embedded coverage and implementation results in the review binding.
            metrics = {k: v for k, v in data.items() if k in
                       {"synthesis", "implementation", "resources", "coverage", "timing", "utilization"}
                       or k.endswith("_coverage")}
            if isinstance(data.get("simulation"), dict):
                metrics.update({"simulation." + k: v for k, v in data["simulation"].items() if "coverage" in k})
            if metrics:
                summary["metrics_sha256"] = hashlib.sha256(json.dumps(metrics, sort_keys=True).encode()).hexdigest()
            labels.add("仿真结果")
        extracted = read_metrics(path)
        if extracted:
            if extracted["kind"] in ("code", "functional"):
                labels = {"代码覆盖率" if extracted["kind"] == "code" else "功能覆盖率"}
            else:
                stage = "综合" if extracted["stage"] == "综合后" else "实现"
                labels = {stage + ("资源" if extracted["kind"] == "resources" else "时序分析")}
        review = coverage_review(extracted, data)
        if review and not any("覆盖率" in label for label in labels):
            labels.add("验证覆盖率")
        if not labels:
            continue
        conflict = []
        if data.get("kind") == "teaching-example":
            continue
        stated = data.get("spec_sha256") or data.get("revision")
        if stated and revision and stated != revision and (
                primary or data.get("spec_sha256") or re.fullmatch("[0-9a-f]{64}", str(stated))):
            conflict.append("规格摘要不一致")
        verified = data.get("verified_sources", {})
        if not isinstance(verified, dict):
            conflict.append("源码摘要格式无效")
            verified = {}
        # Match relocated projects by their project-relative suffix and actual digest.
        for filename, digest in verified.items():
            normalized = filename.replace("\\", "/")
            matches = [p for p in sources if normalized == p or normalized.endswith("/" + p)]
            if len(matches) != 1 or sources[matches[0]] != digest:
                conflict.append("源码不匹配 " + normalized.split("/")[-1])
        if primary:
            invocation = data.get("invocation") or {}
            sim = data.get("simulation") or {}
            if not isinstance(invocation, dict) or not isinstance(sim, dict):
                issues.append(f"{rel} 仿真或调用记录格式错误")
                continue
            if not isinstance(sim.get("self_check") or {}, dict) or not isinstance(invocation.get("testbench", []), list):
                issues.append(f"{rel} 自检或测试台记录格式错误")
                continue
            if not verified or not data.get("functional_verdict"):
                conflict.append("缺少源码绑定或功能判定")
            if data.get("revision") and not revision:
                conflict.append("缺少对应的规格文件")
            state = root / (".readable-verilog/state.json" if (root / "spec.json").is_file() else "reports/workflow/state.json")
            if state.is_file() and not protected(state) and not protected(state.parent):
                try:
                    receipt = json.loads(state.read_bytes())
                    if not isinstance(receipt, dict) or (receipt.get("verification_sha256") and
                            receipt["verification_sha256"] != hashlib.sha256(path.read_bytes()).hexdigest()):
                        conflict.append("验证文件与调度回执不一致")
                except ValueError:
                    conflict.append("调度回执格式无效")
            for filename in invocation.get("testbench", []):
                if not isinstance(filename, str):
                    conflict.append("测试台文件名无效")
                    continue
                normalized = filename.replace("\\", "/")
                if filename not in verified and not any(normalized.endswith("/" + k) for k in verified):
                    conflict.append("测试台缺少对应源码摘要")
                tb.update(p for p in sources if normalized == p or normalized.endswith("/" + p))
            if data.get("golden_sha256"):
                basename = str(data.get("golden", "")).replace("\\", "/").split("/")[-1]
                golden = next((root / folder / basename for folder in ("model/golden", ".readable-verilog")
                               if (root / folder / basename).is_file()), None)
                if (not golden or protected(golden) or not golden.resolve().is_relative_to(root.resolve())
                        or hashlib.sha256(golden.read_bytes()).hexdigest() != data["golden_sha256"]):
                    conflict.append("golden 缺失或摘要不一致")
                else:
                    try:
                        bound = json.loads(golden.read_bytes())
                        if not isinstance(bound, dict) or bound.get("spec_sha256") != data.get("revision"):
                            conflict.append("golden 与规格不一致")
                        elif bound.get("model_sha256") and bound["model_sha256"] not in {
                                sources.get("model/model.py"), sources.get("model.py")}:
                            conflict.append("golden 与参考模型版本不一致")
                    except ValueError:
                        conflict.append("golden 格式无效")
            summary.update({k: data[k] for k in ("revision", "golden_sha256", "cycles", "functional_verdict",
                                            "trace_matches", "dut_samples_checked") if k in data})
            stages = sim.get("stages", [])
            if not isinstance(stages, list) or any(not isinstance(s, dict) for s in stages):
                issues.append(f"{rel} 仿真阶段记录格式错误")
                continue
            exits = [s["returncode"] for s in stages if "returncode" in s]
            if exits:
                summary["exit_codes"] = exits
            summary.update(top=invocation.get("top"), markers=invocation.get("markers"),
                           self_check=sim.get("self_check"), trace_rows=sim.get("trace_rows"))
            if data.get("functional_verdict") == "pass" and (
                    sim.get("passed") is False or data.get("trace_matches") is False or any(exits)
                    or sim.get("functional_verdict") == "fail" or (sim.get("self_check") or {}).get("fail_seen")
                    or (sim.get("self_check") or {}).get("pass_seen") is False
                    or (sim.get("trace_rows") is not None and data.get("cycles") != sim["trace_rows"])):
                conflict.append("仿真结论、轨迹拍数或自检标记冲突")
        record = {"path": rel, "topics": sorted(labels), "conflicts": conflict}
        if extracted:
            record["metrics"] = extracted
        if review and not conflict:
            record["coverage_review"] = review
        if not primary:
            digest = hashlib.sha256()
            with path.open("rb") as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(chunk)
            record["sha256"] = digest.hexdigest()
        record["source_check"] = "conflict" if conflict else "matched" if verified else "review"
        if conflict:
            issues.append(f"{rel}：{'，'.join(conflict)}")
        reports.append(record)
    return {"testbenches": sorted(tb), "simulation": summary, "reports": reports, "issues": issues}


def evidence_issues(evidence, visible, raw, generated=()):
    """Require actual results and their sources only for work found in this project."""
    issues = list(evidence["issues"])
    subsections = re.findall(r"(?ms)^#{2,4} ([^\n]+)\n(.*?)(?=^#{2,4} |\Z)", visible)
    if evidence["testbenches"]:
        tb = "\n".join(body for title, body in subsections if re.search(r"Testbench|测试台|自检台", title, re.I))
        top = evidence["simulation"].get("top")
        if (not tb.strip() or (top and top not in tb) or not re.search(r"驱动|激励|stimulus", tb, re.I)
                or not re.search(r"采样|检查|比较|断言|sample|check", tb, re.I)):
            issues.append("已发现测试台，请在 Testbench 小节说明顶层、激励驱动和采样检查方法")
    for record in evidence["reports"]:
        path = record["path"]
        if record["conflicts"] or path in generated:
            continue
        # A tool directory can hold runs for other tops. Require a reviewable reason to omit them.
        if record["source_check"] == "review" and re.search(
                r"(?m)^<!-- report-excluded: " + re.escape(path) + r" \| [^>\n]*\S[ \t]*-->[ \t]*$", raw):
            continue
        for topic in record["topics"]:
            content = "\n".join(body for title, body in subsections
                                if topic in re.sub(r"阶段|后的?|逻辑|静态", "", title))
            appendix = any(title.startswith("附录") and path in body for title, body in subsections)
            if path not in content and not (content and appendix):
                issues.append(f"请在“{topic}”小节写明结果和来源 {path}")
                continue
            values = content.replace(path, "")
            if topic == "仿真结果":
                verdict = evidence["simulation"].get("functional_verdict") if path == "reports/verification.json" else None
                terms = {"pass": r"(?<!未)(?<!不)通过|\bpass\b", "fail": r"失败|未通过|\bfail\b"}
                if not re.search(terms.get(verdict, r"通过|失败|超时|未完成|pass|fail"), values, re.I):
                    issues.append(f"{path} 请核对并写明实际仿真结果")
            elif "覆盖率" in topic:
                unavailable = re.search(r"未采集|未报告|无可统计项|不适用", values)
                if not unavailable and not re.search(r"\d\s*(?:%|％|/|项|个)", values):
                    issues.append(f"{path} 需列出{topic}的实测比例或命中数与总数")
            elif "时序" in topic and not re.search(r"WNS|TNS|WHS|THS|slack|裕量|违例|未约束", values, re.I):
                issues.append(f"{path} 需写出实际时序裕量、违例或未约束情况")
            elif not re.search(r"\d", values):
                issues.append(f"{path} 请写明{topic}的实际数值")
    return issues


def verification_note(evidence):
    """Render only fields present in the suite's verified simulation receipt."""
    sim = evidence["simulation"]
    if not sim or evidence["issues"]:
        return ""
    facts = []
    if sim.get("top"):
        facts.append(f"仿真顶层为 `{sim['top']}`")
    if type(sim.get("cycles")) is int:
        facts.append(f"共运行 {sim['cycles']:,} 拍")
    if sim.get("trace_matches") is True:
        facts.append("输出轨迹与 golden 逐拍一致")
    elif sim.get("trace_matches") is False:
        facts.append("输出轨迹与 golden 不一致")
    if sim.get("functional_verdict") in ("pass", "fail"):
        facts.append("功能仿真" + ("通过" if sim["functional_verdict"] == "pass" else "失败"))
    return "，".join(facts) + "。" if facts else ""
