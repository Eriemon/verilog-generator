"""从用户确认与当前文件证据确定下一项任务，执行可自动完成的阶段。"""
import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path
import tempfile

from .orchestration import attach_plan, host_handoff, task_contract
from .models.golden import cases_for, dependency_hashes, digest, run_model
from .workspaces.layout import workspace, protected, source_issues


def assign_skills(result):
    """给同一阶段列出可并行的不同职责，next_skill 继续表示主责。"""
    lead = result["next_skill"]
    if not lead:
        result["active_skills"] = []
        return result
    lead = lead.removeprefix("readable-verilog-")
    teams = {
        "generator": ("核对本次交付目标和宿主 Goal 状态", []),
        "workspace": ("核对工程布局、文件归属与本次源清单", []),
        "spec": ("讨论输入组合、可见效果和采样边沿，展示波形并取得确认", [
            ("workspace", "", "定位规格版本、端口来源和波形目录"),
            ("model", "草稿中已有可推演场景，或确认前检查采样与判据时", "只读评估场景能否逐拍驱动和独立判定"),
        ]),
        "model": ("执行独立场景，定位反例并建立 golden", [
            ("workspace", "", "核对模型、激励和 golden 的版本归属"),
            ("spec", "同一组激励的期望或采样语义需核对时", "核对检查点与已确认功能"),
        ]),
        "generate": ("根据确认版接口与 golden 编写 RTL", [
            ("workspace", "", "分配 rtl/ip 路径并登记源顺序"),
            ("verify", "接口、场景和 golden 已确认，RTL 与独立 TB 可分别编写时", "按相同场景准备独立 TB 激励"),
        ]),
        "edit": ("按已定位的接口或行为问题修改 RTL", [
            ("workspace", "", "定位受影响源码及对应手册"),
            ("verify", "复现条件已知，准备修复前后的同一组回归时", "准备能区分修复前后的回归激励"),
        ]),
        "format": ("预览排版差异并处理代码位置", [
            ("workspace", "", "核对待排版文件范围"),
            ("review", "预览涉及区域归属、声明位置或依赖时；写回后复核", "只读检查已有分区与依赖；写回后复核"),
        ]),
        "verify": ("编写 TB 或核对自检判据与采样口径", [
            ("workspace", "", "核对 rtl/tb/sim 清单和报告位置"),
            ("model", "TB 已具备可比较的采样点，需核对同版期望时", "提供同版 golden 与采样约定"),
        ]),
        "debug": ("从首个异常追到直接驱动和父实例", [
            ("workspace", "", "绑定故障日志、顶层与实际源版本"),
            ("review", "需要追踪直接驱动和父实例连接时", "复核控制依赖、位宽和跨层连接"),
            ("verify", "需从原始日志或失败波形区分 DUT 与 TB 责任时", "独立核实 TB 驱动时刻和首次失配"),
        ]),
        "manual": ("撰写逐文件说明，检查版式并出版规格册和实现册", [
            ("workspace", "", "核对源码与 docs 镜像覆盖及发布目录"),
            ("spec", "引用批准的接口、波形与功能示例时", "复核功能示例、波形与确认版本"),
            ("verify", "写入通过、失败、覆盖范围等结论时", "核对手册引用的实际验证结果"),
        ]),
    }
    primary, support = teams[lead]
    workspace_task = {
        "await_confirmation": "绑定交给用户的规格版本、示例表和波形文件",
        "revise": "保留旧版本与反例，隔离待重新确认的规格和 golden",
        "render_waveform": "检查本地渲染入口、原始 WaveJSON 与缺失 SVG 的路径",
        "export_manuals": "核对本版媒体资源、目标目录、出版回执与历史版本",
        "diagnose_mismatch": "对齐出现失配的 RTL/TB 源清单、golden 与采样日志版本",
    }.get(result["status"])
    owner = result["next_skill"]
    result["active_skills"] = [{"skill": owner, "entry": "SKILL.md" if lead == "generator" else f"../{owner}/SKILL.md",
                                "role": "lead", "task": primary}]
    for name, when, task in support:
        if lead == "spec" and name == "model" and result["status"] == "draft" and not result.get("interface_review"):
            continue
        if name == "workspace":
            when = "本阶段定位、创建或核对工程产物时"
            task = workspace_task or task
        result["active_skills"].append({"skill": "readable-verilog-" + name, "role": "support",
                                        "when": when, "task": task, "handoff_to": owner})
    if result.get("implementation_target", {}).get("kind") == "fpga":
        duties = {
            "spec": "确认器件及资源类别，记录推断、原语或 IP 的选择依据",
            "model": "对照器件文档核对读写冲突、复位和流水延迟等可观察行为",
            "workspace": "核对器件型号、原语库和 IP 生成物来源",
            "generate": "核对目标族原语的正式参数、端口和约束",
            "edit": "核对修改对资源映射、原语控制和延迟的影响",
            "format": "保护厂商生成物及原语绑定",
            "verify": "核对仿真库、配置参数和功能模型的覆盖范围",
            "debug": "区分原语绑定、仿真库、资源推断和实现约束问题",
            "manual": "记录器件配置、资源映射与已取得的验证证据",
        }
        result["active_skills"].append({"skill": "readable-verilog-fpga", "role": "support",
                                        "when": "已选 FPGA，当前阶段涉及器件资源、IP 或厂商模型时",
                                        "task": duties[lead], "handoff_to": owner})
    if result.get("bus_contracts"):
        duties = {"spec": "确认协议版本、角色、边沿、传输成立条件和板级边界",
                  "model": "核对模型逐事务计数及等待、错误、恢复的周期约定",
                  "generate": "核对通道分工、缓冲、CDC 和反压策略",
                  "edit": "核对变更影响的接口时序和对端兼容性",
                  "format": "核对协议通道分组与端口绑定顺序",
                  "verify": "按协议角色设计独立对端激励和边界检查",
                  "debug": "从首个违规事务追查两端信号的采样时刻",
                  "manual": "核对已实现模式、接线边界、波形及实测范围"}
        result["active_skills"].append({"skill": "readable-verilog-bus", "role": "support",
                                        "when": "本阶段需要确认、实现或验证已选协议端点时",
                                        "task": duties.get(lead, "核对接口两端的源文件与依赖"), "handoff_to": owner})
    for row in result["active_skills"][1:]:
        row["entry"] = f"../{row['skill']}/SKILL.md"
    return result


def save(path, value):
    with tempfile.NamedTemporaryFile(dir=path.parent, mode="w", encoding="utf-8", delete=False) as f:
        temporary = Path(f.name)
        json.dump(value, f, ensure_ascii=False, indent=2)
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def dispatch(work, confirm=None, reopen=None, sources=(), bench=(), top=None, includes=(),
             keep_layout=None, pass_marker=None, fail_marker=None, protocols=(), design_only=None, goal=None,
             host_observation=None):
    work = Path(work).resolve()
    layout = workspace(work, initialize=True)
    if not layout["passed"]:
        folder = work / (".readable-verilog" if layout["legacy"] else "reports/workflow")
        snapshot = folder / "task.json"
        previous = {}
        if snapshot.resolve().is_relative_to(work) and not protected(folder) and not protected(snapshot) and snapshot.is_file():
            previous = json.loads(snapshot.read_bytes())
        result = assign_skills({"passed": False, "status": "organize_workspace",
                                "next_skill": "readable-verilog-workspace", "layout": layout})
        return attach_plan(result, task_contract(previous, None, goal, design_only, protocols), host_observation)
    artifacts = work / (".readable-verilog" if layout["legacy"] else "reports/workflow")
    if protected(artifacts):
        raise ValueError("调度产物目录不能为链接")
    artifacts.mkdir(parents=True, exist_ok=True)
    lock = artifacts / ".dispatch-lock"
    lock.mkdir()
    try:
        task_file = artifacts / "task.json"
        if protected(task_file):
            raise ValueError("任务目标文件不能为链接")
        previous = json.loads(task_file.read_bytes()) if task_file.exists() else {}
        task = task_contract(previous, work / layout["spec"], goal, design_only, protocols)
        handoff = host_handoff(task["objective"], host_observation)
        if sources or bench or top or includes or keep_layout or pass_marker or fail_marker:
            task["inputs"] = {"sources": [str(Path(p).resolve()) for p in sources],
                              "bench": [str(Path(p).resolve()) for p in bench],
                              "includes": [str(Path(p).resolve()) for p in includes],
                              "top": top, "keep_layout": keep_layout, "pass_marker": pass_marker, "fail_marker": fail_marker}
        elif task["objective"] == previous.get("objective") and previous.get("inputs"):
            inputs = task["inputs"] = previous["inputs"]
            sources, bench, includes = inputs["sources"], inputs["bench"], inputs["includes"]
            top, keep_layout = inputs["top"], inputs["keep_layout"]
            pass_marker, fail_marker = inputs["pass_marker"], inputs["fail_marker"]
        issues = source_issues(work, layout["legacy"], set(layout["sources"]),
                               [*((p, ("rtl", "ip")) for p in sources), *((p, ("tb",)) for p in bench)])
        if handoff["action"] in ("resolve_goal_conflict", "await_user_resume"):
            result = {"passed": False, "status": handoff["action"], "next_skill": "readable-verilog-generator"}
        elif issues:
            layout.update(passed=False, issues=issues)
            result = {"passed": False, "status": "organize_workspace", "next_skill": "readable-verilog-workspace",
                      "layout": layout}
        else:
            if previous != task:
                save(task_file, task)
            result = advance(work, artifacts, layout, confirm, reopen, sources, bench, top, includes,
                             keep_layout, pass_marker, fail_marker, task["design_only"], task["objective"])
        result["workspace_check"] = {"passed": layout["passed"], "root": layout["root"],
                                     "spec": layout["spec"], "model": layout["model"],
                                     "source_count": len(layout["sources"])}
        if result["next_skill"] not in (None, "readable-verilog-generator"):
            selected = list(task["protocols"])
            if selected:
                from .interfaces.catalog import profiles
                catalog = profiles(selected)
                result["bus_contracts"] = {"selected": [p["protocol"] for p in catalog["profiles"]],
                                           "port_prefixes": {p["protocol"]:p["port_prefix"] for p in catalog["profiles"]},
                                           "references": {p["protocol"]:p["reference"] for p in catalog["profiles"]},
                                           "needs_specification": catalog["needs_specification"]}
        assign_skills(result)
        attach_plan(result, task, host_observation)
        result["plan"]["changed"] = any(previous.get(k) != task[k] for k in ("objective", "design_only")) or not previous
        save(artifacts / "last-run.json", result)
        return result
    finally:
        lock.rmdir()


def advance(work, artifacts, layout, confirm, reopen, sources, bench, top, includes, keep_layout, pass_marker, fail_marker, design_only, objective):
    from .workflows.full import check_ports, deliver, first_mismatch
    from .specs import specification as spec_renderer
    from .specs.specification import interface_summary, load_spec
    spec, model = work / layout["spec"], work / layout["model"]
    receipt = artifacts / "state.json"
    state = json.loads(receipt.read_text(encoding="utf-8")) if receipt.exists() else {}

    if state.get("objective") != objective:
        state = {}

    def save_state(value):
        save(receipt, {**value, "objective": objective})

    target = {}
    language = "Chinese"
    document = None

    def step(skill, status, **evidence):
        if status == "draft":
            evidence.setdefault("path", str(spec))
            if isinstance(document, dict):
                evidence["draft_issues"] = spec_renderer.draft_issues(document)
        return {"passed": status in ("complete", "design_verified"), "status": status,
                "next_skill": "readable-verilog-" + skill if skill else None, "implementation_target": target,
                "comment_language": language, **evidence}

    target_question = "本次 RTL 面向 FPGA、ASIC（IC）还是纯仿真？代码注释使用中文（Chinese，默认）、English，还是自定义语言？"
    if not spec.is_file():
        if not objective:
            target_question = "请确定要交付的功能和验收结果（--goal）。" + target_question
        return step("spec", "draft", path=str(spec), question=target_question, choices=spec_renderer.TARGET_KINDS)
    revision = digest(spec)
    try:
        document = json.loads(spec.read_text(encoding="utf-8-sig"))
        target = spec_renderer.implementation_target(document)
        language = spec_renderer.comment_language(document)
    except ValueError as error:
        return step("spec", "draft", path=str(spec), problem=str(error), question=target_question)
    if not objective:
        return step("spec", "draft", path=str(spec), question="请从需求确定具体交付目标和验收结果（--goal）。", choices=spec_renderer.TARGET_KINDS)
    if not target.get("kind"):
        return step("spec", "draft", path=str(spec), question=target_question, choices=spec_renderer.TARGET_KINDS)
    drafts = artifacts if layout["legacy"] else work / "docs/spec/revisions"
    if protected(drafts):
        raise ValueError("规格版本目录不能为链接")
    if reopen is not None:
        if not reopen.strip():
            raise ValueError("退回规格需要记录具体问题")
        save_state({"rejected": revision, "question": reopen})
        return step("spec", "revise", question=reopen)
    if state.get("rejected") == revision:
        return step("spec", "revise", question=state["question"])
    if state.get("confirmed") == revision:
        try:
            cases_for(spec)
        except (ValueError, KeyError, TypeError) as error:
            save_state({"rejected": revision, "question": str(error)})
            return step("spec", "revise", question=str(error))
    layout_hash = digest(Path(spec_renderer.__file__))[:12]
    confirmed = drafts / f"spec-{revision}-{layout_hash}-svg"
    if state.get("confirmed") != revision or not confirmed.is_dir():
        preview = "svg" if shutil.which("wavedrom") else "wavejson"
        draft = drafts / f"spec-{revision}-{layout_hash}-{preview}"
        try:
            if not draft.exists():
                deliver(spec, draft)
            cases_for(spec)
        except (ValueError, KeyError, TypeError) as error:
            try:
                proposed = interface_summary(load_spec(spec, check_contract=False))
            except (ValueError, KeyError, TypeError):
                proposed = []
            return step("spec", "draft", problem=str(error), interface_review=proposed,
                        documents=str(draft) if draft.exists() else None)
        if digest(spec) != revision:
            raise ValueError("讨论稿生成期间规格已变更")
        missing = json.loads((draft / "report.json").read_text(encoding="utf-8"))["wavejson_without_svg"]
        if missing:
            return step("spec", "render_waveform", documents=str(draft), pending_waveforms=missing,
                        problem="请使用已有 WaveDrom CLI 渲染必需时序图后重新调度")
        if confirm is None and state.get("confirmed") != revision:
            state = {"presented": revision}
            save_state(state)
            return step("spec", "await_confirmation", revision=revision, documents=str(draft),
                        interface_review=interface_summary(load_spec(spec, check_contract=False)),
                        question=f"请确认本版代码注释语言（{language}）、实现目标、模块接口（角色、方向、位宽表达式与默认展开、参数范围、时钟复位）及相应波形和周期行为。")
        if state.get("confirmed") != revision:
            if state.get("presented") != revision or confirm != revision:
                raise ValueError("请先展示并确认当前版本的规格和波形")
            state = {"confirmed": revision}
            save_state(state)
    if confirm is not None and confirm != revision:
        raise ValueError("确认版本与当前规格不一致")
    if not model.exists():
        return step("model", "write_model", path=str(model))
    model_hash = digest(model)
    golden_dir = artifacts if layout["legacy"] else work / "model/golden"
    if protected(golden_dir):
        raise ValueError("golden 目录不能为链接")
    golden_dir.mkdir(exist_ok=True)
    try:
        dependencies = dependency_hashes(document, model)
    except (ValueError, OSError) as error:
        return step("model", "repair_model", problem=str(error))
    inputs = [revision, model_hash, dependencies]
    key = hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest()
    golden = golden_dir / f"golden-{key}.json"
    if dependencies is None or not golden.is_file() or state.get("golden_sha256") != digest(golden):
        try:
            result = run_model(spec, model)
        except (ValueError, KeyError, TypeError, OSError, subprocess.TimeoutExpired) as error:
            return step("model", "repair_model", problem=str(error))
        if (revision, model_hash, dependencies) != (digest(spec), digest(model), dependency_hashes(document, model)):
            raise ValueError("建模期间输入已变更，请重新调度当前版本")
        if "spec_question" in result:
            save_state({"rejected": revision, "question": result["spec_question"]})
            return step("spec", "revise", evidence=result)
        if not result["passed"]:
            return step("model", "repair_model", evidence=result)
        if dependencies is None:
            # Preserve prior traces even when opaque inputs change without a source edit.
            key = hashlib.sha256(json.dumps(result, sort_keys=True).encode()).hexdigest()
            golden = golden_dir / f"golden-{key}.json"
        save(golden, result)
        state["golden_sha256"] = digest(golden)
        save_state(state)
    evidence = {"revision": revision, "golden": str(golden)}
    if not sources:
        candidates = [p for p in layout["sources"] if Path(p).parts[0] in ("rtl", "ip")
                      and Path(p).suffix.lower() in (".v", ".sv")]
        if candidates:
            return step("workspace", "select_sources", candidates=candidates, **evidence)
        return step("generate", "write_rtl", **evidence)
    from .formatting.render import format_file, region_text
    from .checks.design import review
    from .verification.simulate import verify
    from .debugging.locate import diagnose
    def finish(verified):
        if design_only:
            return step(None, "design_verified", **verified)
        from .manuals.delivery import publish
        specification = [confirmed / name / (name + "_spec.md") for name in load_spec(spec)]
        try:
            manuals = publish(work, specification, layout["sources"])
        except (ValueError, OSError, SyntaxError, subprocess.SubprocessError) as error:
            return step("manual", "export_manuals", problem=str(error), **verified)
        if not manuals["passed"]:
            return step("manual", "write_manuals", manuals=manuals, **verified)
        if any(digest(Path(p)) != sha for p, sha in verified["verified_sources"].items()) or (digest(spec), digest(model), dependency_hashes(document, model)) != (revision, model_hash, dependencies):
            raise ValueError("出版期间设计输入已更新，请重新验收")
        save(work/"reports/delivery.json", {"spec_revision": revision, "model_sha256": model_hash, **manuals})
        return step(None, "complete", manuals=manuals, **verified)

    report_path = work / "reports/verification.json"
    verified_sources = {str(Path(p).resolve()):digest(p) for p in [*sources, *bench]}
    invocation = {"sources": [str(Path(p).resolve()) for p in sources],
                  "testbench": [str(Path(p).resolve()) for p in bench], "top": top,
                  "includes": [str(Path(p).resolve()) for p in includes],
                  "markers": [pass_marker, fail_marker], "keep_layout": keep_layout}
    # Includes and external simulation inputs are not covered by source hashes.
    # Reuse a recorded pass only for a self-contained simulation.
    reusable = bool(bench and top and not includes)
    safe_tasks = {"display", "write", "finish", "stop", "time", "realtime", "clog2",
                  "signed", "unsigned", "sformatf", "bits"}
    for source in verified_sources if reusable else ():
        code = Path(source).read_text(encoding="utf-8-sig", errors="replace")
        if re.search(r"`(?!timescale\b|default_nettype\b|resetall\b)\w+|\bDPI(?:-C)?\b", code) or (
                set(re.findall(r"\$(\w+)", code)) - safe_tasks):
            reusable = False
            break
    if reusable and not design_only and report_path.is_file() and state.get("verification_sha256") == digest(report_path):
        prior = json.loads(report_path.read_text(encoding="utf-8"))
        if (prior.get("design_verified") and prior.get("invocation") == invocation
                and prior.get("verified_sources") == verified_sources
                and prior.get("revision") == revision and prior.get("golden") == str(golden)
                and prior.get("golden_sha256") == state["golden_sha256"]):
            return finish(prior)
    from .formatting.regions import MissingRegionTitle, region_labels
    try:
        labels = region_labels(language, document.get("region_titles", {}))
    except ValueError as error:
        return step("spec", "revise", question=str(error))
    differences = []
    region_findings = []
    for path in sources:
        try:
            before, after = format_file(path, labels=labels)
        except MissingRegionTitle as error:
            return step("spec", "revise", path=str(spec), question=str(error))
        except (ValueError, UnicodeError) as error:
            from .rtl.parse import parse_files
            manager, tree = parse_files(sources, includes)
            if any(d.isError() for d in tree.diagnostics):
                import pyslang
                raw = pyslang.DiagnosticEngine.reportAll(manager, tree.diagnostics)
                detail = diagnose(sources, "elaboration", raw, includes=includes)
                return step("debug", "diagnose_structure", problem=raw, diagnosis=detail, **evidence)
            return step("format", "inspect_format", path=str(path), problem=str(error), **evidence)
        if before != after:
            differences.append(str(path))
        _, findings = region_text(before, path, labels)
        region_findings.extend({"file": str(path), **f} for f in findings
                               if f["rule"] in ("region.owner", "region.order", "region.empty", "region.skipped"))
    if region_findings:
        evidence["region_findings"] = region_findings
    if differences:
        if not keep_layout or not keep_layout.strip():
            return step("format", "inspect_format", files=differences, **evidence)
        evidence["retained_layout"] = {"files": differences, "reason": keep_layout}
    review_report = review(sources, includes)
    if not review_report["passed"]:
        issue = next(f for f in review_report["findings"] if f["level"] in ("error", "finding"))
        raw = f"{issue['file']}:{issue['line']}: error: {issue['rule']} {issue['message']}"
        detail = diagnose(sources, "elaboration", raw, includes=includes)
        return step("debug", "diagnose_structure", review=review_report, diagnosis=detail, **evidence)
    try:
        check_ports(load_spec(spec), sources, includes)
    except ValueError as error:
        return step("edit", "repair_interface", problem=str(error), **evidence)
    if not bench or not top:
        return step("verify", "write_testbench", review=review_report, **evidence)
    sim = verify([*sources, *bench], top, includes, True, 120, pass_marker, fail_marker)
    if not sim["passed"]:
        failed = sim["stages"][-1]
        log = (failed["stderr"] + "\n" + failed["stdout"]).strip() or "未观察到自检通过标记"
        # verify records Icarus compilation first, then vvp only if compilation succeeded.
        compile_failed = sim["stages"][0]["returncode"] != 0
        stage = "elaboration" if compile_failed else "simulation"
        detail = diagnose([*sources, *bench], stage, log, top=top, includes=includes)
        status = "diagnose_structure" if compile_failed else "diagnose_simulation"
        return step("debug", status, simulation=sim, functional_verdict=sim["functional_verdict"], diagnosis=detail, **evidence)
    reference = json.loads(golden.read_text(encoding="utf-8"))["trace"]
    mismatch = first_mismatch(sim, reference)
    if (digest(spec), digest(model), dependency_hashes(document, model)) != (revision, model_hash, dependencies):
        raise ValueError("验收期间规格或模型已变更，请重新调度")
    if mismatch:
        expected, actual = mismatch["expected"], mismatch["actual"]
        pin = None
        if isinstance(expected, dict) and isinstance(actual, dict) and isinstance(actual.get("outputs"), dict):
            if (expected["case"], expected["cycle"]) == (actual.get("case"), actual.get("cycle")):
                pin = next((p for p,v in expected["outputs"].items() if v != actual["outputs"].get(p)), None)
        contract = json.loads(spec.read_text(encoding="utf-8-sig"))
        dut = contract.get("model_top") or next(iter(load_spec(spec)))
        detail = diagnose([*sources, *bench], "simulation", f"Golden mismatch at trace index {mismatch['index']}",
                          signal=pin, top=top, includes=includes, module=dut)
        return step("debug", "diagnose_mismatch", functional_verdict="fail", first_mismatch=mismatch, diagnosis=detail, **evidence)
    if any(digest(Path(p)) != sha for p,sha in verified_sources.items()):
        raise ValueError("对拍期间 RTL 或 TB 已更新，请重跑")
    verified = dict(cycles=len(reference), review=review_report, simulation=sim, design_verified=True, functional_verdict="pass",
                    verified_sources=verified_sources, **evidence)
    verified.update(invocation=invocation, golden_sha256=state["golden_sha256"])
    save(report_path, verified)
    state["verification_sha256"] = digest(report_path)
    save_state(state)
    return finish(verified)
