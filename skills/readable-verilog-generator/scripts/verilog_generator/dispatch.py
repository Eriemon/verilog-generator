"""从用户确认与当前文件证据确定下一项任务，执行可自动完成的阶段。"""
import hashlib
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
import tempfile
import uuid
from urllib.parse import quote

from .orchestration import STYLE_QUESTION, WORKSPACE_ENTRY, attach_plan, host_handoff, attach_progress, task_contract, workspace_handoff
from .existing_rtl import FLOWS, source_spec, task_type as select_task_type
from .models.golden import cases_for, dependency_hashes, digest, run_model
from .workspaces.layout import workspace, protected, source_issues

BLOCK_SKILLS = (
    ("generate-block", "涉及展开期的生成循环或条件分支时", "核对 genvar、命名层次、展开条件与内层分组"),
    ("function", "声明、调用或审查 Verilog 函数时", "核对返回覆盖、局部变量及调用路径"),
    ("task", "声明、调用或审查 Verilog 任务时", "核对参数写回、时序、局部声明和调用依赖"),
)
FPGA_WHEN = "本步涉及 FPGA 目标厂商、厂商 EDA 操作或器件资源时"

def assign_skills(result):
    """给同一阶段列出可并行的不同职责，next_skill 继续表示主责。"""
    lead = result["next_skill"]
    if not lead:
        result["active_skills"] = []
        return result
    lead = lead.removeprefix("readable-verilog-")
    if result["status"] == "await_confirmation":
        result["active_skills"] = [{"skill": result["next_skill"], "entry": "../readable-verilog-spec/SKILL.md",
                                    "role": "lead", "task": "展示本版规格正文，等待用户审阅"}]
        return result
    teams = {
        "review": ("核对原版行为、目标指标、约束和可复用基线", [
            ("workspace", "", "确定基线、工具工程与交付报告的位置"),
        ]),
        "generator": ("核对本次交付目标和宿主 Goal 状态", []),
        "precision": ("按确认的范围和误差限搜索定点格式，逐信号复核后交用户选择", []),
        "workspace": ("核对工程布局、文件归属与本次源清单", []),
        "spec": ("按模块选取规格确认事项，展示本次约定、验收示例和波形，取得用户明确确认", [
            ("workspace", "", "定位规格版本、端口来源和波形目录"),
            ("model", "草稿中已有可推演场景，或确认前检查采样与判据时", "只读评估场景能否逐拍驱动和独立判定"),
        ]),
        "model": ("执行独立场景，定位反例并建立 golden", [
            ("workspace", "", "核对模型、激励和 golden 的版本归属"),
            ("spec", "同一组激励的期望或采样语义需核对时", "核对检查点与已确认功能"),
        ]),
        "rtl-implement": ("根据确认版接口与 golden 编写 RTL", [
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
        "manual": ("从最终设计独立编写使用与详细设计手册，另交逐文件说明，核对两册后出版", [
            ("workspace", "", "核对源码与 docs 镜像覆盖及发布目录"),
            ("spec", "引用批准的接口、波形与功能示例时", "复核功能示例、波形与确认版本"),
            ("verify", "写入测试台、仿真及覆盖率时", "逐项核对实际报告、版本、覆盖口径及未覆盖项"),
        ]),
    }
    primary, support = teams[lead]
    if result.get("implementation_target", {}).get("kind") != "simulation" and (
            lead == "rtl-implement" or result["status"] == "repair_comb_path"):
        support.append(("pipeline", "编写硬件 RTL 或修订组合长路径时", "动笔前列寄存边界、循环携带依赖、动态选路与算术级数，按已确认延迟设计数据通路"))
    if result.get("task_type") == "debug" and lead == "debug":
        support.append(("spec", "首次读取已有代码现状或期望有歧义时", "对照 source_spec、已有需求及失败用例，区分实现事实与期望"))
    if lead in {"rtl-implement", "edit"} or (lead == "verify" and result["status"] in {"write_testbench", "document_testbench", "repair_self_check", "repair_trace"}):
        support.append(("compact", "进入本次 Verilog 撰写或修改阶段时", "动笔前与主责同轮读取，逐分支选择紧凑写法并保留作用域和执行顺序"))
    if lead in {"rtl-implement", "edit", "format", "review"} or result["status"] in {"write_testbench", "document_testbench"}:
        support.append(("classify", "编写、整理或核对 RTL 的功能分组与过程注释时", "将 reg、wire、assign 和 always 分区再按职责归组，逐块核对用途说明"))
    if lead in {"rtl-implement", "edit", "format", "review", "verify"}:
        support.extend(BLOCK_SKILLS)
    if lead in {"spec", "model", "rtl-implement", "edit", "format", "verify", "debug", "manual"}:
        support.extend([
            ("fsm", "本阶段涉及状态机时", "按转移表核对三段分工、非法恢复及输出采样拍"),
            ("always", "本阶段涉及过程触发、寄存器更新或组合译码时", "判断时序块中的各目标是否适合拆分，核对复位使能优先级与组合覆盖"),
        ])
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
        if lead == "spec" and name == "model" and result["status"] in {"draft", "select_spec_questions", "await_scope_confirmation"} and not result.get("interface_review"):
            continue
        if name == "workspace":
            when = "定位或核对工程产物时；在指定工作目录创建或移动文件前必须同轮装载"
            task = workspace_task or task
        result["active_skills"].append({"skill": "readable-verilog-" + name, "role": "support",
                                        "when": when, "task": task, "handoff_to": owner})
    if result.get("implementation_target", {}).get("kind") == "fpga":
        from .devices.catalog import lookup
        target = result["implementation_target"]
        if any(target.get(k) for k in ("vendor", "family", "part")):
            result["fpga_reference"] = lookup(*(target.get(k, "") for k in ("vendor", "family", "part")), detail=False)
        duties = {
            "generator": "沿用已确认的厂商，按本步操作查 FPGA 技能目录",
            "precision": "核对目标器件的运算单元位宽，不把寄存字位数等同于实测资源",
            "spec": "记录已确认的厂商、目标器件与工具流程，核对推断、原语或 IP 的选择依据",
            "model": "对照器件文档核对读写冲突、复位和流水延迟等可观察行为",
            "workspace": "核对目标工程、器件型号、工具版本和 IP 生成物来源",
            "rtl-implement": "按操作选用厂商 EDA 技能，核对 IP、原语端口和约束",
            "edit": "按修改内容选用厂商 EDA 技能，核对资源映射和延迟",
            "format": "保护厂商生成物及原语绑定",
            "review": "按厂商目录选用展开、lint 或时序检查技能，核对报告",
            "verify": "按厂商目录选择仿真或板上验证技能，交回日志、波形与覆盖范围",
            "debug": "按故障选择厂商仿真、时序或板上调试技能，交回首个失败证据",
            "manual": "记录器件配置、资源映射与已取得的验证证据",
        }
        result["active_skills"].append({"skill": "readable-verilog-fpga", "role": "support",
                                        "when": FPGA_WHEN,
                                        "task": duties[lead], "handoff_to": owner})
    if result.get("bus_contracts"):
        duties = {"spec": "先读协议设计页，按 port_prefix 确定端口全名、方向、角色与采样边沿；落实到端口表、波形和检查点",
                  "precision": "保持已确认的总线和载荷位宽",
                  "model": "核对模型逐事务计数及等待、错误、恢复的周期约定",
                  "rtl-implement": "按同版 spec 的协议端口全名实现并绑定，核对通道分工、缓冲、CDC 和反压策略",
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


def require_dsh_answer(folder, session, challenge, revision):
    if not isinstance(challenge, str) or not re.fullmatch("[0-9a-f]{32}", challenge):
        raise ValueError("缺少有效的 DSH 提问记录")
    approval = folder / f"spec-approval-{challenge}.json"
    if protected(approval) or not approval.is_file():
        raise ValueError("缺少本次用户确认，请调用 verilog_confirm_spec 等待真实用户答复")
    answer = json.loads(approval.read_bytes())
    if (answer.get("session") != session or answer.get("revision") != revision
            or answer.get("challenge") != challenge or answer.get("approved") is not True or not answer.get("call_id")):
        raise ValueError("用户答复与本会话、本轮问题或本次规格版本不匹配")
    return answer["call_id"] if revision is not None else answer.get("answers", [])


def approve_revision(revision, documents, case_diff):
    """Request a desktop decision outside the agent-controlled shell input stream."""
    message = f"请审阅并确认当前规格版本：\n{revision}\n\n" + "\n".join(map(str, documents))
    if case_diff:
        message += f"\n\n已确认的 model_cases 将发生变化。请先审阅逐项差异：\n{case_diff}"
    if os.name == "nt":
        import ctypes
        # MB_YESNO | MB_ICONQUESTION | MB_DEFBUTTON2 | MB_SETFOREGROUND
        accepted = ctypes.windll.user32.MessageBoxW(None, message, "Verilog 规格确认", 0x10124) == 6
    else:
        try:
            import tkinter
            from tkinter import messagebox
        except ImportError as error:
            raise ValueError("缺少本机图形确认界面，当前版本待确认") from error
        try:
            window = tkinter.Tk()
            window.withdraw()
            try:
                accepted = messagebox.askyesno("Verilog 规格确认", message, default="no", parent=window)
            finally:
                window.destroy()
        except tkinter.TclError as error:
            raise ValueError("无法打开用户确认窗口，当前版本待确认") from error
    if not accepted:
        raise ValueError("未收到用户对当前规格的确认，已停止建模和 RTL 推进")


def approval_folder(spec):
    spec = spec.resolve()
    if spec.parts[-3:] == ("docs", "spec", "spec.json"):
        return spec.parents[2] / "reports/workflow"
    return spec.parent / ".readable-verilog"


def check_review_files(work, state):
    """Check the same reviewed files before accepting or reusing a decision."""
    if not state.get("review_hashes") or not state.get("asset_hashes"):
        raise ValueError("缺少本版送审文件摘要，请重新调度并确认")
    for name, sha in {**state["review_hashes"], **state["asset_hashes"]}.items():
        path = work / name
        if (not path.is_relative_to(work) or path.resolve() != path
                or not path.is_file() or digest(path) != sha):
            raise ValueError(f"规格正文与上次展示的文件不一致或附件已变更：{path}。请恢复文件或移走该版目录后重新送审")


def require_model_approval(spec):
    path = approval_folder(spec) / "state.json"
    state = json.loads(path.read_bytes()) if path.is_file() else {}
    if state.get("confirmed") != digest(spec) or not (state.get("approval_call_id") or state.get("human_approved")):
        raise ValueError("需要当前规格的用户确认；请从本工程 dispatch 展示并确认该版")
    check_review_files(path.parents[1] if path.parent.name == ".readable-verilog" else path.parents[2], state)
    return state["confirmed"]


def acceptance_examples(document):
    """Keep raw examples and their defaults, including module-local examples."""
    result = {k: document[k] for k in ("model_cases", "input_defaults") if k in document}
    for module in document.get("modules", []):
        fields = {k: module[k] for k in ("model_cases", "input_defaults") if k in module}
        if fields:
            result.setdefault("modules", {})[module["name"]] = fields
    return result


def dispatch(work, confirm=None, reopen=None, sources=(), bench=(), top=None, includes=(),
             keep_layout=None, pass_marker=None, fail_marker=None, protocols=(), design_only=None, goal=None,
             host_observation=None, task_type=None, spec_questions=None, spec_answered=False, dsh_session=None,
             precision_search=None, style=None, check_edits=False, ack_edits=None, opinions=None, start_review=None):
    work = Path(work).resolve()
    if opinions is not None and not ack_edits:
        raise ValueError("--review-file 须与 --ack-edits 同用")
    if check_edits or ack_edits is not None or start_review is not None:
        from .schematic.revisions import locked, review
        if not work.is_dir() or ack_edits=="" or start_review=="" or sum(map(bool,(check_edits,ack_edits,start_review)))!=1:
            raise ValueError("请指定已有工程和唯一的修订检查动作")
        with locked(work):
            pending = review(work,ack_edits or start_review,opinions,bool(start_review))
            if pending:
                return pending
        return {"passed":True,"status":"reviewing_edits" if start_review else "edits_reviewed" if ack_edits else "no_pending_edits",
                "next_skill":None,"active_skills":[],"next_action":{"kind":"resume_dispatch"}}
    if (spec_questions is not None or spec_answered) and (confirm is not None or reopen is not None):
        raise ValueError("规格问答与正式规格确认或退回须分别执行")
    legacy = (work / "spec.json").is_file() or (work / "model.py").is_file()
    folder = work / (".readable-verilog" if legacy else "reports/workflow")
    snapshot = folder / "task.json"
    safe_snapshot = not any(protected(p) for p in (folder.parent, folder, snapshot))
    previous = json.loads(snapshot.read_bytes()) if safe_snapshot and snapshot.is_file() else {}
    kind = select_task_type(task_type, goal, previous)
    if style is not None and (kind != "design" or style not in ("compact", "relaxed")):
        raise ValueError("设计风格须为 compact 或 relaxed，已有 RTL 请使用 format --style")
    if precision_search is not None and (kind != "design" or confirm or reopen or spec_questions or spec_answered):
        raise ValueError("精度选择只用于新设计模型阶段，须与规格问答分开")
    if kind in FLOWS:
        if spec_questions or spec_answered:
            raise ValueError("规格问题用于 design 路线")
        if not safe_snapshot:
            raise ValueError("调度产物目录及任务记录不能为链接")
        return dispatch_existing(work, folder, kind, goal, sources, bench, includes, top,
                                 pass_marker, fail_marker, host_observation, dsh_session)
    if legacy:
        modern = work / "reports/workflow/task.json"
        if (modern.is_file() and not any(protected(p) for p in (modern.parent.parent, modern.parent, modern))
                and json.loads(modern.read_bytes()).get("scope_questions_pending")):
            raise ValueError("新建工程正在等待范围答复，请将草稿放在 docs/spec/spec.json，模型放在 model/model.py，再继续选题。")
    layout = workspace(work, initialize=True)
    if not layout["passed"]:
        from .schematic.revisions import history_file, locked, review
        if history_file(work).is_file():
            with locked(work):
                pending=review(work)
                if pending:
                    return pending
        folder = work / (".readable-verilog" if layout["legacy"] else "reports/workflow")
        snapshot = folder / "task.json"
        previous = {}
        if snapshot.resolve().is_relative_to(work) and not protected(folder) and not protected(snapshot) and snapshot.is_file():
            previous = json.loads(snapshot.read_bytes())
        result = assign_skills({"passed": False, "status": "organize_workspace",
                                "next_skill": "readable-verilog-workspace", "layout": layout})
        task = task_contract(previous, None, goal, design_only, protocols)
        if dsh_session or previous.get("dsh_session"):
            task["dsh_session"] = dsh_session or previous["dsh_session"]
        return attach_plan(result, task, host_observation)
    artifacts = work / (".readable-verilog" if layout["legacy"] else "reports/workflow")
    if protected(artifacts):
        raise ValueError("调度产物目录不能为链接")
    artifacts.mkdir(parents=True, exist_ok=True)
    lock = artifacts / ".dispatch-lock"
    lock.mkdir()
    try:
        from .schematic.revisions import review as pending_edits, verified as mark_verified
        pending = pending_edits(work)
        if pending:
            return pending
        task_file = artifacts / "task.json"
        if protected(task_file):
            raise ValueError("任务目标文件不能为链接")
        previous = json.loads(task_file.read_bytes()) if task_file.exists() else {}
        task = task_contract(previous, work / layout["spec"], goal, design_only, protocols)
        session = dsh_session or previous.get("dsh_session")
        if session:
            task["dsh_session"] = session
        elif (Path(__file__).resolve().parents[4] / "cordis.patch.yml").is_file():
            raise ValueError("DSH 安装包需要 verilog_runtime 返回的 --dsh-session 参数")
        spec_path = work / layout["spec"]
        prior = previous.get("spec_questions") if previous.get("objective") == task["objective"] else None
        if style is not None:
            task["code_style"] = style
        elif previous.get("objective") == task["objective"] and "code_style" in previous:
            task["code_style"] = previous["code_style"]
        # Once an empty project enters selection, creating a draft cannot stand in for its answers.
        scope_pending = previous.get("scope_questions_pending")
        if scope_pending is None and previous and spec_path.is_file():
            # Earlier versions recorded the selected stage only in the last dispatch report.
            last_run = artifacts / "last-run.json"
            if not protected(last_run) and last_run.is_file() and not (artifacts / "state.json").exists():
                scope_pending = json.loads(last_run.read_bytes()).get("status") == "select_spec_questions"
        scope_pending = scope_pending or (task["objective"] and not spec_path.is_file())
        task["scope_questions_pending"] = bool(scope_pending and not spec_answered)
        if scope_pending and spec_answered and not prior:
            raise ValueError("本次新设计尚未登记范围问题。请执行 select_spec_questions 返回的命令，取得答复后再传 --spec-answered。")
        if spec_questions is not None or prior or spec_answered:
            if protected(spec_path) or not spec_path.resolve().is_relative_to(work):
                raise ValueError("规格路径不能指向工程外部或链接")
            if spec_questions is not None:
                by_prompt = {}
                for entry in spec_questions:
                    if isinstance(entry, str):  # previously stored/API text questions and explicit --spec-input
                        prompt = entry.strip()
                        item = prompt
                    elif isinstance(entry, (list, tuple)) and entry and all(isinstance(v, str) for v in entry):
                        prompt, *options = (v.strip() for v in entry)
                        if not options or not all(options) or len(set(options)) != len(options):
                            raise ValueError("--spec-question 须在题干后传入可点击的不同答案；真正的填空题用 --spec-input")
                        item = {"question": prompt, "options": options}
                    else:
                        raise ValueError("规格题目须为文本或由题干和答案组成的列表")
                    if prompt in by_prompt and by_prompt[prompt] != item:
                        raise ValueError(f"同一题干的选项不一致：{prompt}")
                    by_prompt[prompt] = item
                questions = list(by_prompt.values())
                if not questions or "" in by_prompt or "<本设计的具体规格问题>" in by_prompt or spec_answered:
                    raise ValueError("请传入非空的具体规格问题")
                if scope_pending and "code_style" not in task:
                    if STYLE_QUESTION["question"] in by_prompt:
                        raise ValueError("排版风格由调度器自动提问，无需重复传入")
                    questions.append(STYLE_QUESTION.copy())
                task["spec_questions"] = questions
            elif prior and not spec_answered:
                task["spec_questions"] = prior
            elif spec_answered and (not spec_path.is_file() or confirm is not None):
                raise ValueError("请先取得用户答复并将结论写入规格草稿")
            if session and task.get("spec_questions"):
                same_batch = prior == task["spec_questions"] and previous.get("dsh_session") == session
                task["question_challenge"] = (previous.get("question_challenge") if same_batch else None) or uuid.uuid4().hex
            elif session and spec_answered and prior:
                answers = require_dsh_answer(artifacts, session, previous.get("question_challenge"), None)
                if STYLE_QUESTION in prior:
                    key = f"spec_{prior.index(STYLE_QUESTION)+1}"
                    for answer in answers:
                        if answer.get("id") == key:
                            label = (answer.get("selected") or [answer.get("custom", "")])[0]
                            if label in STYLE_QUESTION["options"] or label in ("compact", "relaxed", "宽松版", "紧凑版"):
                                task["code_style"] = "relaxed" if label in (STYLE_QUESTION["options"][1], "relaxed", "宽松版") else "compact"
            if spec_answered:
                task.setdefault("code_style", "compact")
        handoff = host_handoff(task["objective"], host_observation)
        same = previous.get("task_type", "design") == "design" and task["objective"] == previous.get("objective")
        # Explicit --source starts a complete source selection. Modifiers alone amend the current one.
        prior_inputs = previous.get("inputs", {}) if same and not sources else {}
        if prior_inputs or sources or bench or top or includes or keep_layout or pass_marker or fail_marker:
            if top and prior_inputs.get("top") not in (None, top):
                prior_inputs = {**prior_inputs, "pass_marker": None, "fail_marker": None}
            inputs = {}
            for key, paths in (("sources", sources), ("bench", bench), ("includes", includes)):
                inputs[key] = [str(Path(p).resolve()) for p in paths] if paths else prior_inputs.get(key, [])
            for key, value in (("top", top), ("keep_layout", keep_layout),
                               ("pass_marker", pass_marker), ("fail_marker", fail_marker)):
                inputs[key] = prior_inputs.get(key) if value is None else value
            task["inputs"] = inputs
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
                             keep_layout, pass_marker, fail_marker, task["design_only"], task["objective"],
                             task.get("spec_questions", []), session, scope_pending=task.get("scope_questions_pending", False),
                             precision_search=precision_search, style=task.get("code_style", "compact"))
        result["workspace_check"] = {"passed": layout["passed"], "root": layout["root"],
                                     "spec": layout["spec"], "model": layout["model"],
                                     "source_count": len(layout["sources"])}
        if result["status"] != "await_confirmation" and result["next_skill"] not in (None, "readable-verilog-generator"):
            selected = list(task["protocols"])
            catalog = None
            if selected or result["next_skill"] in {"readable-verilog-spec", "readable-verilog-rtl-implement", "readable-verilog-edit"}:
                from .interfaces.catalog import profiles
                catalog = profiles(selected, context=task["objective"] or "")
            if catalog and (selected or catalog["profiles"]):
                names = [p["protocol"] for p in catalog["profiles"]]
                result["bus_contracts"] = {"selected": names if selected else [],
                                           "port_prefixes": {p["protocol"]:p["port_prefix"] for p in catalog["profiles"]},
                                           "references": {p["protocol"]:p["reference"] for p in catalog["profiles"]},
                                           "needs_specification": catalog["needs_specification"]}
                if not selected:
                    result["bus_contracts"]["mentioned"] = names
        assign_skills(result)
        attach_plan(result, task, host_observation)
        result["plan"]["changed"] = any(previous.get(k) != task[k] for k in ("objective", "design_only")) or not previous
        mark_verified(work,result)
        save(artifacts / "last-run.json", result)
        return result
    finally:
        lock.rmdir()


def dispatch_existing(work, folder, kind, goal, sources, bench, includes, top, pass_marker, fail_marker, observation, dsh_session=None):
    """Freeze the as-built spec, then hand off the entire route to the host without initializing a design project."""
    folder.mkdir(parents=True, exist_ok=True)
    lock = folder / ".dispatch-lock"
    lock.mkdir()
    try:
        from .schematic.revisions import review as pending_edits
        pending = pending_edits(work)
        if pending:
            return pending
        task_file = folder / "task.json"
        previous = json.loads(task_file.read_bytes()) if task_file.is_file() else {}
        same = previous.get("task_type") == kind and (goal is None or goal.strip() == previous.get("objective"))
        task = dict(previous) if same else {"task_type": kind, "objective": None}
        if dsh_session:
            task["dsh_session"] = dsh_session
        if goal is not None:
            if not goal.strip():
                raise ValueError("--goal 需要具体的交付目标")
            task["objective"] = goal.strip()
        inputs = dict(task.get("inputs", {}))
        for key, values in (("sources", sources), ("bench", bench), ("includes", includes)):
            if values:
                inputs[key] = [str(Path(p).resolve()) for p in values]
        for key, value in (("top", top), ("pass_marker", pass_marker), ("fail_marker", fail_marker)):
            if value:
                inputs[key] = value
        task["inputs"] = inputs
        handoff = host_handoff(task["objective"], observation)
        stages = [{"skill": "readable-verilog-" + name, "entry": f"../readable-verilog-{name}/SKILL.md",
                   "task": instruction} for name, instruction in FLOWS[kind]]
        for stage in stages:
            if stage["skill"] in {"readable-verilog-spec", "readable-verilog-edit"}:
                stage["required_if_defining_bus_ports"] = ["../readable-verilog-bus/SKILL.md"]
            if stage["skill"] == "readable-verilog-edit":
                stage["required_entries"] = [stage["entry"], "../readable-verilog-compact/SKILL.md",
                                             "../readable-verilog-classify/SKILL.md", WORKSPACE_ENTRY]
                if kind == "optimize":
                    stage["support"] = {"合并控制分支时": "../readable-verilog-branch-simplify/SKILL.md",
                                        "优化比较或译码时": "../readable-verilog-compare-optimize/SKILL.md"}
            else:
                stage["required_if_creating_or_moving_files"] = [WORKSPACE_ENTRY]
            if kind == "optimize":
                stage.setdefault("support", {})["长组合路径需要分级打拍或验证流水延迟时"] = "../readable-verilog-pipeline/SKILL.md"
            stage.setdefault("support", {})[FPGA_WHEN] = "../readable-verilog-fpga/SKILL.md"
            if stage["skill"] in {"readable-verilog-edit", "readable-verilog-review", "readable-verilog-verify"}:
                stage.setdefault("support", {}).update({when: f"../readable-verilog-{name}/SKILL.md"
                                                       for name, when, _ in BLOCK_SKILLS})
        result = {"passed": False, "task_type": kind, "task": task, "host_goal": handoff,
                  "plan": {"stages": stages, "changed": not same}}
        files = inputs.get("sources", [])
        if handoff["action"] in {"resolve_goal_conflict", "await_user_resume"}:
            status, lead, action = handoff["action"], "generator", {"kind": "wait_for_user"}
        elif not files:
            status, lead = "select_existing_sources", "workspace"
            action = {"kind": status, "instruction": "根据用户提供的源码和工程清单定位原设计，按原目录、编译顺序传入 --source；头文件搜索目录用 -I。",
                      "resume_argv_template": [sys.executable, "-B", "-m", "verilog_generator", "dispatch",
                                               "--work-dir", str(work), "--task-type", kind, "--source", "<rtl_file>"]}
        else:
            if any(not Path(p).is_file() for p in files):
                raise ValueError("已有 RTL 源文件缺失：" + "、".join(p for p in files if not Path(p).is_file()))
            context = inputs.get("includes", [])
            old_inputs = previous.get("inputs", {})
            if not same or files != old_inputs.get("sources") or context != old_inputs.get("includes", []):
                task.pop("baseline", None)
            revision = task.get("baseline", "")
            if revision and not re.fullmatch("[a-f0-9]{64}", revision):
                raise ValueError("现状规格基线标识无效")
            baseline = folder / ("source-spec-" + revision + ".json")
            if not task.get("baseline"):
                spec = source_spec(files, context)
                revision = hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()
                baseline = folder / ("source-spec-" + revision + ".json")
                save(baseline, spec)
                task["baseline"] = revision
            else:
                if protected(baseline) or not baseline.is_file():
                    raise ValueError("原版现状规格缺失或路径不安全")
                spec = json.loads(baseline.read_bytes())
                if hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest() != revision:
                    raise ValueError("原版现状规格已改变，请恢复该基线再续跑")
            status = "diagnose_existing_rtl" if kind == "debug" else "baseline_optimization"
            lead = "debug" if kind == "debug" else "review"
            action = {"kind": status, "objective": task["objective"], "source_spec": str(baseline),
                      "existing_specs": [str(p) for p in (work / "spec.json", work / "docs/spec/spec.json") if p.is_file()],
                      "inputs": inputs, "steps": stages,
                      "changed_sources": [p for p, sha in spec["sources_sha256"].items()
                                          if not Path(p).is_file() or digest(Path(p)) != sha],
                      "instruction": "当前宿主先读取现状规格，再按 steps 和用户要求执行到交付；记录实测证据。"}
        result.update(status=status, next_skill="readable-verilog-" + lead, next_action=action)
        assign_skills(result)
        workspace_handoff(action, result["active_skills"][0]["entry"])
        attach_progress(result)
        if action["kind"] != "wait_for_user":
            save(task_file, task)
        save(folder / "last-run.json", result)
        return result
    finally:
        lock.rmdir()


def review_section(name, module, ports, path):
    """Render one module's formal review using only its own contract and linked cases."""
    from .specs.specification import readable_value

    def cell(value):
        return " ".join(readable_value(value).splitlines()).replace("|", r"\|")

    url = quote(path.as_posix(), safe="/:")
    lines = [f"### {name}", f"[{path.name}](<{url}>)", "",
             "| 事项 | 本次约定或待选方案 | 验收示例 |", "|---|---|---|"]
    missing = "本版尚未给出对应验收示例"

    def row(item, terms, example):
        lines.append(f"| {cell(item)} | {cell(terms)} | {cell(example or missing)} |")

    diagrams = module.get("timing_diagrams", [])
    cases = {case["id"]: case for case in module.get("model_cases", [])}
    examples = [d.get("feature") or d["id"] for d in diagrams] + list(cases)
    separate = "见下列验收场景（此条款未单独绑定检查点）" if examples else missing
    row("模块功能", module.get("description", name), "、".join(dict.fromkeys(examples)))
    row("外部端口", "、".join(f"{p.get('direction', '')} {p['name']}".strip() for p in ports), separate)
    for bus in module.get("bus_interfaces", []):
        related = [d.get("feature") or d["id"] for d in diagrams
                   if set(bus.get("signals", ())).intersection(d.get("signals", ()))]
        row(bus["name"], bus.get("transfer") or bus.get("protocol"), "、".join(related) or separate)
    for parameter in module.get("parameters", []):
        row(parameter["name"], {k: parameter[k] for k in ("default", "range", "meaning") if k in parameter},
            "、".join(c["id"] for c in cases.values() if parameter["name"] in c.get("parameters", {})) or separate)
    for block in module.get("implementation", []):
        row(block["block"], block["behavior"], separate)
    for field, title in (("clock_reset", "时钟与复位"), ("cycle_behavior", "逐拍行为"),
                         ("constraints", "约束"), ("corner_cases", "边界条件")):
        if module.get(field):
            row(title, module[field], separate)

    def check_example(case, start=0, stop=None, pins=()):
        # Keep the review short. Full vectors are available from the module document.
        checks = [c for c in case.get("checks", []) if c["cycle"] >= start
                  and (stop is None or c["cycle"] < stop)
                  and (not pins or set(pins).intersection(c["outputs"]))]
        if not checks:
            return ""
        check = next((c for c in checks if c["cycle"] == case.get("illustrate_cycle")), checks[0])
        cycle = check["cycle"]
        inputs = "、".join(f"{k}={v}" for k, v in case["inputs"][cycle].items())
        values = "、".join(f"{k}={v}" for k, v in check["outputs"].items() if not pins or k in pins)
        return f"第 {cycle} 拍（输入 {inputs}）预期 {values}" if inputs else f"第 {cycle} 拍预期 {values}"

    waves, linked = [], set()
    for d in diagrams:
        title = d.get("feature") or d.get("title") or d["id"]
        example = d.get("effect", "")
        case_id = d.get("model_case")
        if case_id in cases:
            linked.add(case_id)
            start = d.get("start_cycle", 0)
            stop = start + len(d["samples"]) if d.get("samples") else None
            check = check_example(cases[case_id], start, stop, d.get("signals", ()))
            example = " ".join(filter(None, [example, check]))
        row(title, d.get("input_condition") or d.get("initial_state") or title, example)
        wave = path.parent / "waveforms" / (d["id"] + ".svg")
        waves.append(f"[{d['id']}.svg](<{quote(wave.as_posix(), safe='/:')}>)")
    for label, case in cases.items():
        if label not in linked:
            row(label, case.get("description") or label,
                check_example(case) or case.get("effect") or case.get("description"))
            wave = path.parent / "waveforms" / "cases" / (label + "-1.svg")
            waves.append(f"[{label}-1.svg](<{quote(wave.as_posix(), safe='/:')}>)")
    if waves:
        lines.extend(["", "对应波形：" + "、".join(waves)])
    return "\n".join(lines)


def advance(work, artifacts, layout, confirm, reopen, sources, bench, top, includes, keep_layout, pass_marker, fail_marker, design_only, objective, questions, dsh_session, *, scope_pending=False, precision_search=None, style="compact"):
    from .workflows.full import check_ports, deliver, dut_probe, first_mismatch, trace_binding
    from .models.golden import validated_cases
    from .specs import specification as spec_renderer
    from .specs.specification import interface_summary, load_spec
    spec, model = work / layout["spec"], work / layout["model"]
    receipt = artifacts / "state.json"
    state = json.loads(receipt.read_text(encoding="utf-8")) if receipt.exists() else {}
    anchor = artifacts / "approved-model-cases.json"
    if protected(anchor):
        raise ValueError("已确认示例的快照路径异常")
    if state.get("confirmed") and not anchor.exists():
        old_revision = state["confirmed"]
        unchanged = spec.is_file() and digest(spec) == old_revision
        examples = acceptance_examples(json.loads(spec.read_bytes())) if unchanged else None
        save(anchor, {"revision": old_revision, "cases": examples})
    if state.get("confirmed") and not state.get("approval_call_id") and not state.get("human_approved"):
        # Older CLI state recorded a hash alone. Request a real decision on upgrade.
        state = {k: state[k] for k in ("objective", "dsh_session") if k in state}
        save(receipt, state)

    if state.get("objective") != objective or state.get("dsh_session") != dsh_session:
        state = {}

    def save_state(value):
        save(receipt, {**value, "objective": objective, "dsh_session": dsh_session})

    target = {}
    language = "Chinese"
    document = None
    renames = []

    def step(skill, status, **evidence):
        if renames:
            evidence["parameter_renames"] = renames
        if status == "draft":
            evidence.setdefault("path", str(spec))
            if isinstance(document, dict):
                evidence["draft_issues"] = spec_renderer.draft_issues(document)
        return {"passed": status in ("complete", "design_verified"), "status": status,
                "next_skill": "readable-verilog-" + skill if skill else None, "implementation_target": target,
                "comment_language": language, "code_style": style, **evidence}

    if questions:
        if confirm is not None:
            raise ValueError("请先取得这些规格问题的答复，再确认最终规格")
        if state.get("confirmed") or state.get("presented"):
            save_state({})
        before_draft = not spec.is_file()
        status = "await_scope_confirmation" if before_draft else "await_spec_answers"
        heading = f"本次目标：{objective}\n\n" if objective else ""
        lines = []
        for i, q in enumerate(questions, 1):
            if isinstance(q, str):
                lines.append(f"{i}. {q}")
            else:
                lines.append(f"{i}. {q['question']}（{' / '.join(q['options'])}）")
        question = heading + "\n".join(lines)
        if before_draft:
            question += "\n\n请答复上述规格事项，并确认或修正本次范围。"
        return step("spec", status, path=str(spec), spec_questions=questions, question=question)
    if scope_pending or not spec.is_file():
        if objective:
            return step("spec", "select_spec_questions", path=str(spec))
        return step("spec", "await_scope_confirmation", path=str(spec), question="本次需要交付什么功能或结果？")
    revision = digest(spec)
    try:
        document = json.loads(spec.read_text(encoding="utf-8-sig"))
        target = spec_renderer.implementation_target(document)
        language = spec_renderer.comment_language(document)
        if (confirm is None and not anchor.exists() and state.get("confirmed") != revision and not model.exists() and not sources and not bench
                and spec_renderer.parameter_name_issues(document)
                and not any(Path(p).suffix.lower() in {".v", ".sv", ".vh", ".svh"} and Path(p).parts[0] != "ip"
                            for p in layout["sources"])):
            from .specs.parameter_names import normalize_draft
            if protected(spec) or spec.resolve() != spec:
                raise ValueError("无法自动改写链接指向的规格")
            renames = normalize_draft(spec, expected_sha256=revision)
            if renames:
                revision = digest(spec)
                document = json.loads(spec.read_text(encoding="utf-8-sig"))
    except ValueError as error:
        return step("spec", "draft", path=str(spec), problem=str(error))
    if not objective:
        return step("spec", "draft", path=str(spec), question="本次需要交付什么功能或结果？")
    missing_tools = spec_renderer.tool_location_questions(target)
    if missing_tools:
        return step("spec", "draft", question=" ".join(row["question"] for row in missing_tools), tool_fields=missing_tools)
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
            if spec_renderer.parameter_name_issues(document):
                save_state({})
                return step("spec", "draft", problem=str(error))
            save_state({"rejected": revision, "question": str(error)})
            return step("spec", "revise", question=str(error))
    layout_hash = digest(Path(spec_renderer.__file__))[:12]
    confirmed = drafts / f"spec-{revision}-{layout_hash}-svg"
    if revision in (state.get("presented"), state.get("confirmed")):
        if not state.get("asset_hashes") or not confirmed.is_dir() or state.get("layout_hash") != layout_hash:
            # Old receipts cannot authorize a regenerated review bundle.
            state = {}
            save_state(state)
        else:
            check_review_files(work, state)
    if state.get("confirmed") != revision or not confirmed.is_dir():
        preview = "svg" if shutil.which("wavedrom") else "wavejson"
        draft = drafts / f"spec-{revision}-{layout_hash}-{preview}"
        try:
            modules = load_spec(spec)
            validated_cases(document, modules)
            if not draft.exists():
                deliver(spec, draft, modules=modules)
        except (ValueError, KeyError, TypeError) as error:
            try:
                proposed = interface_summary(load_spec(spec, check_contract=False))
            except (ValueError, KeyError, TypeError):
                proposed = []
            return step("spec", "draft", problem=str(error), interface_review=proposed,
                        documents=str(draft) if draft.exists() else None)
        if digest(spec) != revision:
            raise ValueError("讨论稿生成期间规格已变更")
        preview_report = json.loads((draft / "report.json").read_text(encoding="utf-8"))
        # A change of goal/session discards the decision, not the original rendering hashes.
        rendered = preview_report.get("rendered_sha256", {})
        if not rendered or set(rendered) != set(preview_report["documents"]):
            raise ValueError(f"缺少完整的渲染摘要，请移走该版目录后重新送审：{draft}")
        for name, sha in rendered.items():
            path = draft / name
            if (not path.is_relative_to(draft) or path.resolve() != path or
                    not path.is_file() or digest(path) != sha):
                raise ValueError(f"规格产物与生成时不一致：{path}。请恢复原件或移走该版目录后重新送审")
        missing = preview_report["wavejson_without_svg"]
        if missing:
            return step("spec", "render_waveform", documents=str(draft), pending_waveforms=missing,
                        problem="请使用已有 WaveDrom CLI 渲染必需时序图后重新调度")
        spec_files = [draft / name / (name + "_spec.md") for name in modules]
        for path in spec_files:
            if not path.is_file() or path.resolve() != path or not path.is_relative_to(work):
                raise ValueError(f"缺少可供用户审阅的当前版规格正文或路径异常：{path}")
        review_hashes = {p.relative_to(work).as_posix(): digest(p) for p in spec_files}
        case_diff = None
        cases = acceptance_examples(document)
        if anchor.exists():
            prior = json.loads(anchor.read_bytes())
            if cases != prior["cases"]:
                case_diff = draft / "model-cases.diff"
                if protected(case_diff):
                    raise ValueError("示例差异文件路径异常")
                previous = prior["cases"] if prior["cases"] is not None else "旧版仅保存摘要，需人工核对原版示例"
                old, new = (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True).splitlines(True)
                            for value in (previous, cases))
                case_diff.write_text("".join(difflib.unified_diff(old, new, prior["revision"], revision)), encoding="utf-8")
        assets = [draft / rel for rel in preview_report["documents"] if not rel.endswith(".md")]
        if case_diff:
            assets.append(case_diff)
        if any(not p.is_relative_to(draft) or p.resolve() != p or not p.is_file() for p in assets):
            raise ValueError("送审波形、激励或差异文件缺失或路径异常")
        bundle = {"review_hashes": review_hashes, "layout_hash": layout_hash,
                  "asset_hashes": {p.relative_to(work).as_posix(): digest(p) for p in assets}}
        if confirm is None and state.get("confirmed") != revision:
            if state.get("presented") != revision or any(state.get(k) != v for k, v in bundle.items()):
                state = {"presented": revision, **bundle}
            if dsh_session and not state.get("challenge"):
                state["challenge"] = uuid.uuid4().hex
            save_state(state)
            sections = [review_section(name, module, ports, p.relative_to(work) if dsh_session else p)
                        for (name, (module, ports)), p in zip(modules.items(), spec_files)]
            question = "请审阅本版规格。\n\n" + "\n\n".join(sections)
            if case_diff:
                question += f"\n\n本版变更了已确认的 model_cases，请逐项核对差异：{case_diff}"
            return step("spec", "await_confirmation", revision=revision, documents=str(draft),
                        spec_files=[str(p) for p in spec_files], interface_review=interface_summary(modules),
                        question=question + "\n\n请核对约定的行为和验收示例。如需修改，请指出对应项；如已符合要求，请明确确认本版。")
        if state.get("confirmed") != revision:
            if state.get("presented") != revision or confirm != revision:
                raise ValueError("请先展示并确认当前版本的规格和波形")
            if any(state.get(k) != v for k, v in bundle.items()):
                raise ValueError("规格正文与上次展示的文件不一致，请重新展示后确认")
            confirmed_state = {"confirmed": revision, **bundle}
            if dsh_session:
                confirmed_state["approval_call_id"] = require_dsh_answer(artifacts, dsh_session, state.get("challenge"), revision)
            else:
                approve_revision(revision, spec_files, case_diff)
                confirmed_state["human_approved"] = True
            check_review_files(work, confirmed_state)
            if digest(spec) != revision:
                raise ValueError("等待用户期间规格或正文已变更，请重新展示当前版本")
            save(anchor, {"revision": revision, "cases": cases})
            state = confirmed_state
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
    # Only a positive answer for this baseline can enable loading the search engine.
    baseline = state["golden_sha256"]
    choice = state.get("precision", {})
    if choice.get("baseline") != baseline and choice.get("phase") != "no":
        choice = {"phase": "ask", "baseline": baseline, "token": uuid.uuid4().hex}
        state["precision"] = choice
        save_state(state)
    phase = choice["phase"]
    if precision_search is not None:
        action, token = precision_search
        allowed = {"ask": ("yes", "no"), "yes": ("run", "no"), "review": ("keep", "no")}
        if token != choice["token"] or action not in allowed.get(phase, ()):
            raise ValueError("精度答复与当前模型或阶段不符，请按最新调度结果操作")
        if action == "run":
            from .precision.search import search
            config = artifacts / f"precision-input-{baseline}.json"
            if protected(config) or not config.is_file():
                raise ValueError("请提供当前模型的精度输入文件")
            raw = config.read_bytes()
            data = json.loads(raw, parse_float=str)
            if not isinstance(data, dict) or data.get("golden_sha256") != baseline:
                raise ValueError("精度输入不属于当前模型")
            try:
                modules = load_spec(spec)
                top_name = document.get("model_top") or next(iter(modules))
                module, pins = modules[top_name]
                outputs = {p["name"]: p for p in pins if p["direction"] in ("output", "inout")}
                checked = {(case["id"], check["cycle"], pin) for case in module["model_cases"]
                           for check in case["checks"] for pin in check["outputs"]}
                report = search(data, json.loads(golden.read_bytes()), ports=outputs, checked=checked)
            except (KeyError, TypeError) as exc:
                raise ValueError(f"缺少或无效的精度输入或输出字段：{exc}") from exc
            if (digest(golden) != baseline or digest(model) != model_hash or digest(spec) != revision
                    or dependency_hashes(document, model) != dependencies or config.read_bytes() != raw):
                raise ValueError("精度分析期间输入发生变化，请重新调度")
            key = hashlib.sha256(raw).hexdigest()
            path = artifacts / f"precision-report-{key}.json"
            save(path, {**report, "spec_sha256": revision, "golden_sha256": baseline, "input_sha256": key})
            choice.update(report=path.name, report_sha256=digest(path))
            action = "review"
        choice.update(phase=action, token=uuid.uuid4().hex)
        save_state(state)
        phase = action
    if phase == "ask":
        return step("generator", "await_precision_choice", token=choice["token"], **evidence)
    if phase == "yes":
        return step("precision", "prepare_precision", token=choice["token"], baseline=baseline,
                    path=str(artifacts / f"precision-input-{baseline}.json"), **evidence)
    if phase in ("review", "keep"):
        path = artifacts / choice["report"]
        if protected(path) or path.parent != artifacts or not path.is_file() or digest(path) != choice["report_sha256"]:
            raise ValueError("精度报告缺失或已变化，请核对原报告")
        evidence["precision_report"] = str(path)
        if phase == "review":
            return step("precision", "review_precision", token=choice["token"], **evidence)
    if phase not in ("no", "keep"):
        raise ValueError("当前精度选择记录无效")
    if not sources:
        candidates = [p for p in layout["sources"] if Path(p).parts[0] in ("rtl", "ip")
                      and Path(p).suffix.lower() in (".v", ".sv")]
        if candidates:
            return step("workspace", "select_sources", candidates=candidates, **evidence)
        return step("rtl-implement", "write_rtl", **evidence)
    from .formatting.render import format_file, port_comments_from_sources, region_text
    from .checks.design import review
    from .verification.simulate import verify
    from .debugging.locate import diagnose
    def finish(verified):
        check_review_files(work, state)
        tool = spec_renderer.synthesis_tool(target)
        if tool:
            from .manuals.evidence import report_files
            return step("verify", "synthesize_external", existing_reports=[p.relative_to(work).as_posix() for p in report_files(work)],
                        problem=f"功能仿真已通过。先核对现有 {tool} 报告，已有有效结果直接纳入手册。需要执行时使用工程入口，"
                        "核对目标器件、约束和所要求的资源或时序报告后由宿主交付。缺工具时报告阻塞。",
                        **{k: v for k, v in verified.items() if k != "design_verified"})
        if design_only:
            return step(None, "design_verified", **verified)
        from .manuals.delivery import publish
        specification = [confirmed / name / (name + "_spec.md") for name in load_spec(spec)]
        try:
            manuals = publish(work, specification, layout["sources"])
            check_review_files(work, state)
        except (ValueError, OSError, SyntaxError, subprocess.SubprocessError) as error:
            return step("manual", "export_manuals", problem=str(error), **verified)
        if not manuals["passed"]:
            return step("manual", "write_manuals", manuals=manuals, spec_files=[str(p) for p in specification],
                        verification_report=str(report_path), **verified)
        if any(digest(Path(p)) != sha for p, sha in verified["verified_sources"].items()) or (digest(spec), digest(model), dependency_hashes(document, model)) != (revision, model_hash, dependencies):
            raise ValueError("出版期间设计输入已更新，请重新验收")
        save(work/"reports/delivery.json", {"spec_revision": revision, "model_sha256": model_hash, **manuals})
        return step(None, "complete", manuals=manuals, **verified)

    report_path = work / "reports/verification.json"
    verified_sources = {str(Path(p).resolve()):digest(p) for p in [*sources, *bench]}
    if pass_marker is None and fail_marker is None:
        pass_marker, fail_marker = "PASS", "FAIL"
    elif not pass_marker or not fail_marker or pass_marker == fail_marker:
        raise ValueError("自检须指定两个不同的非空 --pass-marker / --fail-marker")
    owned_tb = {path for path in (Path(p).resolve() for p in bench)
                if path.is_relative_to(work / "tb") or (layout["legacy"] and not path.is_relative_to(work / "ip"))}
    tb_hashes = {str(path): verified_sources[str(path)] for path in owned_tb}
    invocation = {"sources": [str(Path(p).resolve()) for p in sources],
                  "testbench": [str(Path(p).resolve()) for p in bench], "top": top,
                  "includes": [str(Path(p).resolve()) for p in includes],
                  "markers": [pass_marker, fail_marker], "keep_layout": keep_layout, "code_style": style}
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
    simulator = spec_renderer.external_simulator(target)
    if reusable and not simulator and not design_only and report_path.is_file() and state.get("verification_sha256") == digest(report_path):
        prior = json.loads(report_path.read_text(encoding="utf-8"))
        if (prior.get("design_verified") and prior.get("dut_samples_checked") and prior.get("dut_instance")
                and prior.get("review", {}).get("comments_passed") is True
                and prior.get("tb_comments", {}).get("passed") is True
                and prior["tb_comments"].get("files") == tb_hashes
                and prior.get("simulation", {}).get("self_check") == {"pass_seen": True, "fail_seen": False}
                and prior.get("trace_matches") is True
                and "aligned_files" in prior.get("review", {})
                and prior.get("process_comments_checked") and prior.get("port_comments_checked")
                and (target.get("kind") == "simulation" or prior.get("review", {}).get("continuous_drivers_checked"))
                and prior.get("invocation") == invocation
                and prior.get("verified_sources") == verified_sources
                and prior.get("revision") == revision and prior.get("golden") == str(golden)
                and prior.get("golden_sha256") == state["golden_sha256"]):
            return finish(prior)
    from .formatting.regions import MissingRegionTitle, region_labels
    try:
        labels = region_labels(language, document.get("region_titles", {}))
    except ValueError as error:
        return step("spec", "revise", question=str(error))
    from .checks.comments import is_comment_rule
    owned_rtl = {p for p in (Path(source).resolve() for source in sources)
                 if p.is_relative_to(work / "rtl") or (layout["legacy"] and p.parent == work)}
    review_report = review(sources, includes, hardware=target.get("kind") != "simulation", comment_files=owned_rtl, labels=labels, fix_alignment=True)
    missing_comments = [f for f in review_report["findings"] if is_comment_rule(f["rule"])
                        and Path(f["file"]).resolve() in owned_rtl]
    verified_sources.update(review_report["aligned_files"])
    if review_report["aligned_files"]:
        evidence["aligned_files"] = list(review_report["aligned_files"])
    advice = [f for f in review_report["findings"] if f["rule"] == "always.multiple_registers"
              and Path(f["file"]).resolve() in owned_rtl]
    if advice:
        evidence["always_advice"] = advice
    if not review_report["structural_passed"]:
        blockers = [f for f in review_report["findings"] if f["level"] in ("error", "finding")]
        issue = next((f for f in blockers if f["rule"] != "architecture.procedural_path"), None)
        if issue is None:
            return step("edit", "repair_comb_path", paths=blockers, review=review_report, **evidence)
        raw = f"{issue['file']}:{issue['line']}: error: {issue['rule']} {issue['message']}"
        detail = diagnose(sources, "elaboration", raw, includes=includes)
        return step("debug", "diagnose_structure", review=review_report, diagnosis=detail, **evidence)
    if missing_comments:
        status = "document_always" if all(f["rule"] == "always.missing_comment" for f in missing_comments) else "document_blocks"
        return step("edit", status, missing_comments=missing_comments, **evidence)
    differences = []
    region_findings = []
    port_comments = port_comments_from_sources(sources) if len(sources) > 1 else None
    for path in sources:
        try:
            before, after = format_file(path, labels=labels, port_comments=port_comments, style=style,
                                        align_instance_columns=document.get("align_instance_columns", False))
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
            return step("format", "inspect_format", files=differences,
                        format_sources=invocation["sources"], **evidence)
        evidence["retained_layout"] = {"files": differences, "reason": keep_layout}
    parameter_names = [f for f in review_report["findings"] if f["rule"] == "parameter.prefix"
                       and Path(f["file"]).resolve() in owned_rtl]
    if parameter_names:
        first = parameter_names[0]
        return step("edit", "repair_interface", problem=f"{first['file']}:{first['line']}: {first['message']}",
                    parameter_findings=parameter_names, **evidence)
    try:
        modules = load_spec(spec)
        check_ports(modules, sources, includes)
    except ValueError as error:
        return step("edit", "repair_interface", problem=str(error), **evidence)
    model_top = document.get("model_top") or next(iter(modules))
    if not bench or not top:
        check_review_files(work, state)
        module, ports = modules[model_top]
        tb_file = Path(bench[0]).resolve() if bench else work / "tb" / f"tb_{model_top}.v"
        return step("verify", "write_testbench", review=review_report, testbench_inputs={
            "tb_file": str(tb_file), "tb_top": top or tb_file.stem,
            "tb_manual": str(work / "docs" / (tb_file.relative_to(work).as_posix() + ".md")),
            "pass_marker": pass_marker, "fail_marker": fail_marker,
            "dut": model_top,
            "case_files": [str(confirmed / model_top / "model_cases" / (case["id"] + ".json"))
                           for case in module["model_cases"]],
            "output_ports": [p["name"] for p in ports if p["direction"] in ("output", "inout")],
        }, **evidence)
    tb_review = review([*sources, *bench], includes, hardware=False, comment_files=owned_tb,
                       labels=labels, fix_alignment=True, testbench_comments_only=True)
    tb_hashes.update(tb_review["aligned_files"])
    verified_sources.update(tb_review["aligned_files"])
    comment_issues = [f for f in tb_review["findings"] if is_comment_rule(f["rule"])
                      and Path(f["file"]).resolve() in owned_tb]
    evidence["tb_comments"] = {"passed": tb_review["comments_passed"] is True, "files": tb_hashes,
                               "aligned_files": tb_review["aligned_files"]}
    if comment_issues:
        return step("verify", "document_testbench", missing_comments=comment_issues, **evidence)
    if not evidence["tb_comments"]["passed"]:
        return step("debug", "diagnose_structure", review=tb_review, problem="TB 语法解析失败，尚未完成注释验收", **evidence)
    if simulator:
        synthesis = spec_renderer.synthesis_tool(target)
        from .manuals.evidence import report_files
        return step("verify", "verify_external", invocation=invocation, functional_verdict="not_checked",
                    existing_reports=[p.relative_to(work).as_posix() for p in report_files(work)],
                    problem=f"正式验收指定 {simulator}，先核实已有报告。需要执行时使用工程入口。核对真实 DUT、自检标记和 golden。"
                            + (f"还须用 {synthesis} 综合并检查报告。" if synthesis else "")
                            + "保留命令、日志与逐拍结果，由宿主核实并交付。缺工具时报告阻塞。", **evidence)
    observed = []
    probe = dut_probe(bench, model_top, modules[model_top][1])
    sim = verify([*sources, *bench], top, includes, True, 120, pass_marker, fail_marker,
                 observed_trace=observed, exact_pass=True, probe=probe)
    reference = json.loads(golden.read_text(encoding="utf-8"))["trace"]
    compared = len(sim["stages"]) == 2 and sim["stages"][-1]["returncode"] == 0 and not sim.get("trace_error")
    mismatch = first_mismatch(sim, reference, modules[model_top], observed=observed) if compared else None
    evidence["trace_matches"] = (mismatch is None) if compared else None
    if not sim["passed"]:
        if sim.get("trace_error"):
            return step("verify", "repair_trace", simulation=sim, problem=sim["trace_error"],
                        functional_verdict="fail", **evidence)
        failed = sim["stages"][-1]
        if compared and sim["self_check"] != {"pass_seen": True, "fail_seen": False}:
            reason = f"观察到失败行 {sim['failure_line']}" if sim["self_check"]["fail_seen"] else f"缺少成功标记 {pass_marker}"
            return step("verify", "repair_self_check", simulation=sim, functional_verdict="fail",
                        problem=reason, first_mismatch=mismatch, **evidence)
        log = (failed["stderr"] + "\n" + failed["stdout"]).strip() or "未观察到自检通过标记"
        # verify records Icarus compilation first, then vvp only if compilation succeeded.
        compile_failed = sim["stages"][0]["returncode"] != 0
        stage = "elaboration" if compile_failed else "simulation"
        detail = diagnose([*sources, *bench], stage, log, top=top, includes=includes)
        status = "diagnose_structure" if compile_failed else "diagnose_simulation"
        return step("debug", status, simulation=sim, functional_verdict=sim["functional_verdict"], diagnosis=detail, **evidence)
    if (digest(spec), digest(model), dependency_hashes(document, model)) != (revision, model_hash, dependencies):
        raise ValueError("验收期间规格或模型已变更，请重新调度")
    try:
        evidence["dut_instance"] = trace_binding([*sources, *bench], includes, top, modules[model_top],
                                                 probe, sim, observed)
        evidence["dut_samples_checked"] = True
    except ValueError as error:
        return step("verify", "repair_trace", simulation=sim, problem=str(error), functional_verdict="fail", **evidence)
    if mismatch:
        expected, actual = mismatch["expected"], mismatch["actual"]
        pin = None
        if isinstance(expected, dict) and isinstance(actual, dict) and isinstance(actual.get("outputs"), dict):
            if (expected["case"], expected["cycle"]) == (actual.get("case"), actual.get("cycle")):
                pin = mismatch.get("port")
        dut = model_top
        detail = diagnose([*sources, *bench], "simulation", f"Golden mismatch at trace index {mismatch['index']}",
                          signal=pin, top=top, includes=includes, module=dut)
        return step("debug", "diagnose_mismatch", simulation=sim, functional_verdict="fail",
                    first_mismatch=mismatch, diagnosis=detail, **evidence)
    if any(digest(Path(p)) != sha for p,sha in verified_sources.items()):
        raise ValueError("对拍期间 RTL 或 TB 已更新，请重跑")
    verified = dict(cycles=len(reference), review=review_report, simulation=sim, design_verified=True, process_comments_checked=True, port_comments_checked=True, functional_verdict="pass",
                    verified_sources=verified_sources, **evidence)
    verified.update(invocation=invocation, golden_sha256=state["golden_sha256"])
    if spec_renderer.synthesis_tool(target):
        verified["design_verified"] = False
    save(report_path, verified)
    state["verification_sha256"] = digest(report_path)
    save_state(state)
    return finish(verified)
