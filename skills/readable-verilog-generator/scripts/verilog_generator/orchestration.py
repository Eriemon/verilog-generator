"""Keep the delivery objective, stage ownership and host Goal handoff explicit."""
import json
from pathlib import Path
import sys


STYLE_QUESTION = {"question": "Verilog 代码采用哪种排版风格？",
                  "options": ["紧凑版（默认）", "宽松版（声明与实例分组对齐）"]}

def task_contract(previous, spec, goal, design_only, protocols):
    if previous.get("task_type", "design") != "design":
        previous = {}
    if goal is not None and not goal.strip():
        raise ValueError("--goal 需要具体的交付目标")
    objective = goal.strip() if goal is not None else previous.get("objective")
    # Existing projects can start from the function already described in their spec.
    declared = []
    if spec and spec.is_file():
        try:
            document = json.loads(spec.read_text(encoding="utf-8-sig"))
        except ValueError:
            document = None
        if isinstance(document, dict):
            modules = document.get("modules", [document])
            if isinstance(modules, list):
                for module in modules:
                    if not isinstance(module, dict):
                        continue
                    interfaces = module.get("bus_interfaces")
                    if isinstance(interfaces, list):
                        declared.extend(b["protocol"] for b in interfaces
                                        if isinstance(b, dict) and isinstance(b.get("protocol"), str))
                    description = module.get("description")
                    if not objective and (len(modules) == 1 or module.get("name") == document.get("model_top")):
                        if isinstance(description, str):
                            objective = description.strip()
    if previous.get("objective") and previous["objective"] != objective:
        previous = {}
    return {"task_type": "design", "objective": objective or None,
            "design_only": previous.get("design_only", False) if design_only is None else design_only,
            "protocols": list(dict.fromkeys([*protocols, *declared])) or previous.get("protocols", [])}


def host_handoff(objective, observation, finished=False):
    """Interpret an actual get_goal response; mutations belong to the host agent."""
    if not objective:
        return {"action": "define_objective"}
    if observation is None:
        return {"action": "get_goal"}
    if not isinstance(observation, dict) or "goal" not in observation:
        raise ValueError("请提供原生 get_goal 返回的 JSON 对象（含 goal 字段）")
    goal = observation["goal"]
    if goal is None:
        return {"action": "none" if finished else "create_goal", "objective": objective}
    if not isinstance(goal, dict) or not isinstance(goal.get("objective"), str):
        raise ValueError("宿主 Goal 缺少 objective")
    status = goal.get("status", goal.get("phase"))
    if status not in ("active", "paused", "blocked", "complete"):
        raise ValueError(f"无法识别的宿主 Goal 状态: {status}")
    binding = {k: goal[k] for k in ("id", "revision", "threadId") if k in goal}
    binding["observed_status"] = status
    if goal["objective"] != objective:
        if status == "complete":
            action = "none" if finished else "create_goal"
        else:
            action = "resolve_goal_conflict"
    elif status in ("paused", "blocked"):
        action = "await_user_resume"
    elif status == "complete":
        action = "none" if finished else "check_completion"
    elif finished:
        action = "update_goal_complete"
    else:
        action = "continue"
    return {**binding, "action": action, "objective": objective}


WORKSPACE_ENTRY = "../readable-verilog-workspace/SKILL.md"


def workspace_handoff(action, lead_entry):
    """Bind the workspace skill before known writes, or when a read-only action turns into a file operation."""
    if action["kind"] in {"prepare_spec", "edit_spec", "revise", "render_waveform", "organize_workspace",
                          "write_model", "repair_model", "write_rtl", "repair_interface", "repair_comb_path", "document_always", "document_blocks", "write_testbench", "document_testbench", "repair_self_check", "repair_trace",
                          "write_manuals", "export_manuals"}:
        entries = action.setdefault("required_entries", [lead_entry])
        if WORKSPACE_ENTRY not in entries:
            entries.append(WORKSPACE_ENTRY)
    elif action["kind"] not in {"wait_for_user", "deliver"}:
        action["required_if_creating_or_moving_files"] = [WORKSPACE_ENTRY]
    return action


def next_action(result, task):
    action = _stage_action(result, task)
    if STYLE_QUESTION in result.get("spec_questions", []):
        follow = action.get("after_user_reply", action)
        follow["instruction"] += " 风格仅存入任务。宽松版在 --spec-answered 后加 --style relaxed，默认紧凑版。"
    if result["status"] in {"write_rtl", "write_testbench", "inspect_format"}:
        style = result.get("code_style", "compact")
        action["code_style"] = style
        action["instruction"] += f" 排版使用 format --style {style}，RTL 与测试台保持一致。"
    if result["status"] in {"await_confirmation", "await_precision_choice", "review_precision"}:
        return action
    if action["kind"] == "organize_workspace" and task.get("dsh_session"):
        action["resume_after_work"].extend(["--dsh-session", task["dsh_session"]])
    if action["kind"] == "ask_user" and task.get("dsh_session"):
        action.update(tool="verilog_confirm_spec", wait_for_user_reply=True)
        if result.get("spec_questions"):
            action["instruction"] = "现在直接调用 verilog_confirm_spec 一次收集本批答复；通用 ask_user_question 无法生成该批回执。使用该工具在答复后返回的 next_action 继续。"
    if result.get("active_skills"):
        lead = result["active_skills"][0]["entry"]
        workspace_handoff(action, lead)
        if result["next_skill"] in {"readable-verilog-spec", "readable-verilog-rtl-implement", "readable-verilog-edit"}:
            bus_entry = "../readable-verilog-bus/SKILL.md"
            if any(pin.get("suggested_protocol_name") for module in result.get("interface_review", ())
                   for pin in module["ports"]):
                action["instruction"] += " 对照端口表的 suggested_protocol_name 修正协议端口及引用；固定外部名称须记录绑定依据，再提交本版确认。"
            for step in (action, action.get("after_user_reply")):
                if step is None:
                    continue
                if result.get("bus_contracts"):
                    step.setdefault("required_entries", [lead]).append(bus_entry)
                else:
                    step["required_if_defining_bus_ports"] = [bus_entry]
    return action


def _stage_action(result, task):
    status = result["status"]
    root = result.get("workspace_check", result.get("layout", {})).get("root")
    cli = [sys.executable, "-B", "-m", "verilog_generator"]
    if status in {"await_precision_choice", "prepare_precision", "review_precision"}:
        command = [*cli, "dispatch", "--work-dir", root]
        option = [*command, "--precision-search"]
        token = result["token"]
        if status == "await_precision_choice":
            return {"kind": "ask_user", "wait_for_user_reply": True,
                    "question": "是否在编写 RTL 前搜索精度与量化位宽，评估减少计算资源的机会？",
                    "options": ["不搜索，沿用确认规格", "搜索，按输入范围和误差限比较候选"],
                    "instruction": "等待用户明确答复。仅同意时执行 argv_yes，拒绝时执行 argv_no。不得代选。",
                    "argv_yes": [*option, "yes", token], "argv_no": [*option, "no", token]}
        if status == "prepare_precision":
            return {"kind": status, "required_entries": ["../readable-verilog-precision/SKILL.md", WORKSPACE_ENTRY],
                    "instruction": "单信号定点用 signals，多级或自定义算法用模型回放 candidates。按技能模板核对误差限，写入 path 后执行 resume_after_work。",
                    "path": result["path"], "golden": result["golden"], "golden_sha256": result["baseline"],
                    "resume_after_work": [*option, "run", token], "argv_cancel": [*option, "no", token]}
        return {"kind": "ask_user", "wait_for_user_reply": True, "report": result["precision_report"],
                "question": "保留现有规格继续，还是根据搜索结果修订规格并重新确认？",
                "instruction": "展示范围、误差、资源估算和失败样本。没有合格候选时说明原因。保留原规格才执行 argv_keep。更改数值行为先退回规格。",
                "argv_keep": [*option, "keep", token],
                "argv_revise": [*command, "--reopen", "按精度报告修订位宽与数值行为，重新确认并建模"]}
    if status == "select_spec_questions":
        return {"kind": status, "required_entries": [result["active_skills"][0]["entry"]],
                "instruction": "本步只登记要问用户的问题。需求与验收条件已明确时，直接运行 argv_if_scope_known。"
                               "有实质取舍时，用 argv_template 填具体题干与可点击的答案，一次提交，推荐项排首位；仅开放值用 --spec-input。"
                               "接着按返回的 ask_user 提问，收到答复后再创建或更新草稿。",
                "argv_if_scope_known": [*cli, "dispatch", "--work-dir", root, "--spec-question",
                                        "按上述功能、接口和验收条件起草本版规格？", "按上述约定起草"],
                "argv_template": [*cli, "dispatch", "--work-dir", root, "--spec-question", "<本设计的具体规格问题>", "<推荐方案>", "<另一方案>"]}
    if status == "await_spec_answers":
        return {"kind": "ask_user", "wait_for_user_reply": True, "question": result["question"],
                "instruction": "在当前对话逐条展示本轮问题并等待用户。取得答复后将选择、优先级或验收值写入当前草稿，再续跑。",
                "path": result["path"], "argv_after_answers": [*cli, "dispatch", "--work-dir", root, "--spec-answered"]}
    if status in {"draft", "await_scope_confirmation"}:
        spec = Path(result["path"])
        resume = [*cli, "dispatch", "--work-dir", root]
        if not task["objective"]:
            resume.extend(["--goal", "<goal>"])
        if status == "await_scope_confirmation":
            if not task["objective"] and not result.get("spec_questions"):
                return {"kind": "ask_user", "wait_for_user_reply": True, "question": result["question"],
                        "after_user_reply": {"kind": "select_spec_questions", "argv_template": resume}}
            resume.extend(["--spec-answered"])
            fields = [{"name": "module", "source": "derive_or_ask"}]
            if not task["objective"]:
                fields.insert(0, {"name": "goal", "source": "derive_or_ask"})
            return {"kind": "ask_user", "wait_for_user_reply": True, "question": result["question"],
                    "instruction": "在当前对话逐条展示 question 中的具体规格问题，并等待用户回答。只确认范围而未回答未决问题时继续讨论。"
                                   "取得答复后起草，把具体选择写入规格和验收场景。此次答复不代替正式规格确认。",
                    "after_user_reply": workspace_handoff(
                        {"kind": "prepare_spec", "path": str(spec), "fields": fields, "resume_after_work": resume,
                         "instruction": "先执行 argv_template。按 init-spec 回执 authoring 中的字段取值和配套示例填写 path。公开参数用 C_XXXX，每个端口独立一行。"
                                        "先按用户约定推导每个关键拍的期望常量并填写 checks，禁止用临时 DUT 模型仿真输出回填检查点。"
                                        "激励与期望只写在 model_cases；波形用 model_case + signals 引用，按需指定 start_cycle 和 cycles。"
                                        "共用初值写顶层 input_defaults，长场景只写变化拍。采样时刻按本设计的 cycle_behavior 定义。"
                                        "多端口总线先用非零通道核对打包位段，用命中和未命中地址核对掩码，再扩展场景。"
                                        "提交前在草稿中一次核对寄存器写入职责、握手沿使用当前输入还是上一拍锁存值，以及场景与端口名是否一致。"
                                        "执行 resume_after_work 校验并生成送审正文。",
                         "argv_template": [*cli, "init-spec", "--module", "<module>", "--out", str(spec)]},
                        result["active_skills"][0]["entry"])}
        if result.get("tool_fields"):
            return {"kind": "ask_user", "path": str(spec), "fields": result["tool_fields"], "question": result["question"],
                    "instruction": "先核对该软件仍用于本次任务；旧稿中超出范围的选择应更新。对适用的工具复用已给位置，仅就缺失位置提问或请用户确认检测到的路径。",
                    "resume_after_work": resume}
        return {"kind": "edit_spec", "path": str(spec), "resume_after_work": resume,
                "instruction": "在 path 中按 problem 指出的场景、拍号或 draft_issues[].paths 局部修正，保留其余场景与波形。"
                               "首拍缺值时，将已知的共用初值填入 input_defaults，或补在该场景的首拍。出现会改变行为或验收的未决项时，"
                               "在续跑命令按题追加 --spec-question，由 ask_user 展示并等待答复；信息齐备才提交草稿评审。"}
    if status == "await_confirmation":
        if task.get("dsh_session"):
            return {"kind": "ask_user", "wait_for_user_reply": True, "documents": result["documents"], "spec_files": result["spec_files"],
                    "question": result["question"], "tool": "verilog_confirm_spec",
                    "instruction": "原样展示 next_action.question 的完整 Markdown，保留表格、规格链接、时序图链接和版本差异提示。同一步调用 verilog_confirm_spec，等待用户决定。"}
        return {"kind": "ask_user", "wait_for_user_reply": True, "documents": result["documents"], "spec_files": result["spec_files"], "question": result["question"],
                "instruction": "原样展示 next_action.question 的完整 Markdown，保留表格、规格链接、时序图链接和版本差异提示。"
                               "展示后执行 argv_after_approval 让用户亲自决定本版。Windows 弹窗默认否；终端或桌面无法取得用户操作时停在此步。代理不得代点、代输或代填回执。要求修改则修订并重新展示。",
                "argv_after_approval": [*cli, "dispatch", "--work-dir", root, "--confirm", result["revision"]]}
    if status in ("resolve_goal_conflict", "await_user_resume"):
        return {"kind": "wait_for_user", "reason": status}
    if result["next_skill"] is None:
        return {"kind": "deliver", "evidence": "reports/delivery.json" if status == "complete" else "reports/verification.json"}
    action = {"kind": status, "skill": result["next_skill"], "instruction": result["active_skills"][0]["task"]}
    if status in ("verify_external", "synthesize_external"):
        return {**action, "instruction": result["problem"], "inputs": result["invocation"],
                "existing_reports": result.get("existing_reports", []),
                "target": result["implementation_target"], "golden": result["golden"]}
    if status == "write_manuals":
        action.update(design_manual=result["manuals"]["design_manual"], spec_files=result["spec_files"],
                      verification_report=result["verification_report"], golden=result["golden"])
        if result.get("precision_report"):
            action["precision_report"] = result["precision_report"]
        action["instruction"] = ("按 design-manual.md 独立编写 docs/manual.md。说明用法、例化、结构、控制和时序。"
                                 "逐项核对 design_manual.evidence 中的测试台、仿真、覆盖率、综合及实现资源和时序报告。"
                                 "有依据才写入，注明来源和阶段。冲突先核对，不为补手册重跑。处理 issues 后登记设计摘要。"
                                 "另按 manuals.files 维护逐文件说明，不得拼接作为总册。")
        reports = action["design_manual"].get("evidence", {}).get("reports", [])
        if any(r.get("coverage_review") for r in reports):
            action["required_entries"] = [row["entry"] for row in result["active_skills"]
                                          if row["skill"] in {"readable-verilog-manual", "readable-verilog-verify"}]
            action["instruction"] += ("按 coverage_review 逐项交验证技能核对原始报告、统计范围、计算口径和实际行为。"
                                      "保留原值，说明缺口、依据和影响。资料不足标待核查，单独判断功能仿真与覆盖目标。")
    if status == "write_testbench" and "testbench_inputs" in result:
        action.update(result["testbench_inputs"])
        action["instruction"] = ('在 tb_file 编写自检台，顶层使用 tb_top；tb_manual 是手册阶段的对应说明路径。'
                                 '写全模块头、声明分组、过程和任务用途。按 case_files 顺序驱动 inputs，依各场景约定采样真实 DUT 输出。每例从第 0 拍起，每拍输出一行，'
                                 '例如 RVG_TRACE {"case":"toggle","cycle":0,"outputs":{"y":1}}。替换为实际场景 ID 和全部 output_ports。'
                                 '四态值写成 JSON 字符串 "x" 或 "z"。全部检查完成后单独输出一行 pass_marker；'
                                 '首次失配或超时输出 fail_marker 和诊断，并以非零状态退出。直接执行 resume_argv_template。')
    if status == "document_testbench":
        action["instruction"] = "按 missing_comments 的文件、行号和规则补齐 TB 注释，保留原激励、判据和采样时刻，再续跑。"
    if status == "repair_self_check":
        action["instruction"] = f"核对自检台的成功、失败和超时分支，按原场景重放。{result['problem']}"
    if status == "repair_trace":
        action["instruction"] = f"核对 testbench 采样路径和轨迹序列化后重放原激励，保持 DUT 契约。{result['problem']}"
    if status == "write_rtl":
        action["instruction"] += " 每个模块随代码填写英中头，按接口与内部职责划区；写全端口尾注、声明和 assign 组说明及各过程用途。交回源码前逐项对照实际行为。"
    if status == "document_always":
        action["instruction"] = "按 missing_comments 的源码位置，为每个 always 添加贴近本块的用途与更新条件说明，并按职责分组后续跑。"
    if status == "document_blocks":
        action["instruction"] = "按 missing_comments 的文件、行号和规则修正模块头、区域归属、端口尾注或代码职责说明。对照实际 RTL 填写后续跑。"
    if status == "repair_comb_path":
        action["paths"] = result["paths"]
        action["instruction"] = "按 paths 的源位置核对组合依赖和寄存边界；优先在既定接口与周期内重构。需改变延迟、吞吐或握手时先退回 spec 确认，再修改并对拍。"
    for row in result["active_skills"]:
        if (row["skill"] == "readable-verilog-compact" or
                (row["skill"] == "readable-verilog-classify" and (result["next_skill"] in {"readable-verilog-rtl-implement", "readable-verilog-edit"}
                 or status in {"write_testbench", "document_testbench"}))):
            action.setdefault("required_entries", [result["active_skills"][0]["entry"]]).append(row["entry"])
        if row["skill"] == "readable-verilog-pipeline" and status in {"write_rtl", "repair_comb_path"}:
            action.setdefault("required_entries", [result["active_skills"][0]["entry"]]).append(row["entry"])
            if status == "write_rtl":
                action["instruction"] += " 动笔前按寄存边界列出关键路径：循环是独立复制还是逐项依赖，动态索引、函数内算术和选择器如何串接。按约定延迟和吞吐决定并行、分拍或资源复用，再写 RTL。"
    if status == "inspect_format" and result.get("region_findings"):
        action["instruction"] = "按 files 预览排版差异，再按 region_findings 核对相关声明组的位置和归属。"
    if status == "inspect_format" and result.get("format_sources"):
        action["files"] = result["files"]
        action["format_sources"] = result["format_sources"]
        action["instruction"] += " 格式化 files 中的每个目标时，用 --source 逐个传入 format_sources，按子模块定义补齐具名端口尾注。"
    if result.get("always_advice"):
        action["instruction"] += " 按 always_advice 中的目标和采样关系决定是否拆块；需要时直接修改自维护 RTL，再用原激励对拍。"
    if result.get("path"):
        action["path"] = result["path"]
    if root:
        resume = [*cli, "dispatch", "--work-dir", root]
        if status in ("write_rtl", "select_sources", "write_testbench"):
            inputs = task.get("inputs", {})
            for flag, key in (("--source", "sources"), ("--testbench", "bench"), ("-I", "includes")):
                for path in inputs.get(key, []):
                    resume.extend([flag, path])
            for flag, key in (("--top", "top"), ("--keep-layout", "keep_layout"),
                              ("--pass-marker", "pass_marker"), ("--fail-marker", "fail_marker")):
                if inputs.get(key):
                    resume.extend([flag, inputs[key]])
            if not inputs.get("sources"):
                candidates = result.get("candidates", [])
                if status == "select_sources":
                    action["instruction"] = "从 candidates 选择属于本设计的 RTL，按工程编译顺序为每个文件传入一个 --source。"
                source = str(Path(root) / candidates[0]) if len(candidates) == 1 else "<rtl_file>"
                resume.extend(["--source", source])
            if status == "write_testbench":
                if not inputs.get("bench"):
                    resume.extend(["--testbench", action["tb_file"]])
                if not inputs.get("top"):
                    resume.extend(["--top", action["tb_top"]])
                for flag, key in (("--pass-marker", "pass_marker"), ("--fail-marker", "fail_marker")):
                    if not inputs.get(key):
                        resume.extend([flag, action[key]])
            action["resume_argv_template"] = resume
        else:
            action["resume_after_work"] = resume
    return action


def attach_plan(result, task, observation):
    result["task_type"] = "design"
    stages = [
        ("workspace", "工作区目录与源文件归属明确"),
        ("spec", "用户已确认与本次交付相关的行为、接口、验收示例及设计约定"),
        ("model", "独立模型通过场景并产生同版 golden"),
        ("rtl-implement", "RTL 已实现或修复，模块头、区域与职责说明已随代码核对"),
        ("format", "排版差异已处理或已说明保留原因"),
        ("review", "寄存器输入的跨连线组合路径与接口已核对，已有注释对齐完成，模块头、区域和代码说明齐备"),
        ("verify", "实际 TB 逐拍对齐 golden，生成验证记录"),
    ]
    if not task["design_only"]:
        stages.append(("manual", "两册时序说明已核对，正式 DOC/PDF 已导出，交付回执为 reports/delivery.json"))
    terminal = "design_verified" if task["design_only"] else "complete"
    finished = result["passed"] and result["status"] == terminal
    # A debug or edit handoff changes the owner without advancing the design phase.
    current = (result["next_skill"] or "").removeprefix("readable-verilog-") or None
    if current == "precision" or result["status"] == "await_precision_choice":
        current = "model"
    if result["status"] == "select_sources" or current == "edit":
        current = "rtl-implement"
    if current == "debug":
        current = "verify" if "simulation" in result or result["status"] == "diagnose_mismatch" else "review"
    result["next_action"] = next_action(result, task)
    result["task"] = task
    result["plan"] = {"stages": [{"order": order, "skill": "readable-verilog-" + skill, "done_when": outcome}
                                 for order, (skill, outcome) in enumerate(stages, 1)],
                      "current_order": next((i for i, (stage, _) in enumerate(stages, 1) if stage == current), None),
                      "current_stage": current, "current_skill": result["next_skill"], "terminal_status": terminal}
    result["host_goal"] = host_handoff(task["objective"], observation, finished)
    attach_progress(result)
    return result


def attach_progress(result):
    """Render the same route for CLI and the DSH native todo projection."""
    plan = result["plan"]
    route = result["task_type"]
    titles = {"workspace": "整理工作区与源清单", "spec": "核对与确认规格", "model": "建立模型并冻结 golden",
              "rtl-implement": "实现或修复 RTL", "format": "排版与分组", "review": "静态审查",
              "verify": "编译与验证", "manual": "出版规格书与实现手册", "edit": "修改 RTL", "debug": "定位故障"}
    names = [s["skill"].removeprefix("readable-verilog-") for s in plan["stages"]]
    finished = result["passed"] and result["status"] in {"complete", "design_verified"}
    waiting = result["status"] in {"resolve_goal_conflict", "await_user_resume"}
    current = plan.get("current_order")
    if route != "design":
        # The host executes next_action.steps. Only source selection is completed by dispatch.
        titles.update(workspace="定位已有 RTL 源清单", spec="核对源码现状与故障期望", review="记录原版行为与优化基线")
        names.insert(0, "workspace")
        current = 0 if result["status"] == "select_existing_sources" else 1
    first = 1 if route == "design" else 0
    todos = []
    for order, name in enumerate(names, first):
        status = "pending"
        if finished or (not waiting and current is not None and order < current):
            status = "completed"
        elif not waiting and order == current:
            status = "in_progress"
        todos.append({"content": f"RTL {order}. {titles[name]} ({name})", "status": status})
    result["stage_progress"] = {"route": route, "current_order": None if waiting else current,
                                "current_stage": None if waiting or finished or current is None else names[current-first]}
    if result["task"].get("dsh_session") and not waiting:
        action = result["next_action"]
        action["stage_update"] = {"tool": "todo_write", "arguments": {"todos": todos}}
        panel = "首次、阶段变化或新一轮面板清空时，同轮执行 stage_update；保留其他待办和宿主已完成的步骤。"
        action["instruction"] = panel + action.get("instruction", "")
    else:
        result["stage_progress"]["todos"] = todos
