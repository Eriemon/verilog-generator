"""Keep the delivery objective, stage ownership and host Goal handoff explicit."""
import json
from pathlib import Path
import sys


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
                          "write_model", "repair_model", "write_rtl", "repair_interface", "write_testbench", "repair_trace",
                          "write_manuals", "export_manuals"}:
        entries = action.setdefault("required_entries", [lead_entry])
        if WORKSPACE_ENTRY not in entries:
            entries.append(WORKSPACE_ENTRY)
    elif action["kind"] not in {"wait_for_user", "deliver"}:
        action["required_if_creating_or_moving_files"] = [WORKSPACE_ENTRY]
    return action


def next_action(result, task):
    action = _stage_action(result, task)
    if action["kind"] == "organize_workspace" and task.get("dsh_session"):
        action["resume_after_work"].extend(["--dsh-session", task["dsh_session"]])
    if action["kind"] == "ask_user" and task.get("dsh_session"):
        action.update(tool="verilog_confirm_spec", wait_for_user_reply=True)
    if result.get("active_skills"):
        lead = result["active_skills"][0]["entry"]
        workspace_handoff(action, lead)
        if result["next_skill"] in {"readable-verilog-spec", "readable-verilog-generate", "readable-verilog-edit"}:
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
    if status == "select_spec_questions":
        return {"kind": status, "required_entries": [result["active_skills"][0]["entry"]],
                "instruction": "先读 spec 技能的确认事项表，对照当前请求、已有接口及工程资料选出真正未定的规格问题。"
                               "写出信号、触发条件、可选行为或采样拍，每题一个 --spec-question。若条件已明确，"
                               "用已知输入和预期输出写一条行为验收确认题。然后运行该命令，把返回的问题呈给用户。",
                "argv_template": [*cli, "dispatch", "--work-dir", root, "--spec-question", "<本设计的具体规格问题>"]}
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
                         "argv_template": [*cli, "init-spec", "--module", "<module>", "--out", str(spec)]},
                        result["active_skills"][0]["entry"])}
        if result.get("tool_fields"):
            return {"kind": "ask_user", "path": str(spec), "fields": result["tool_fields"], "question": result["question"],
                    "instruction": "先核对该软件仍用于本次任务；旧稿中超出范围的选择应更新。对适用的工具复用已给位置，仅就缺失位置提问或请用户确认检测到的路径。",
                    "resume_after_work": resume}
        return {"kind": "edit_spec", "path": str(spec), "resume_after_work": resume,
                "instruction": "按任务范围解释 draft_issues 和 problem，从需求与工程补齐已知值。出现会改变行为或验收的未决项时，"
                               "在续跑命令按题追加 --spec-question，由 ask_user 展示并等待答复；信息齐备才提交草稿评审。"}
    if status == "await_confirmation":
        if task.get("dsh_session"):
            return {"kind": "ask_user", "wait_for_user_reply": True, "documents": result["documents"],
                    "question": result["question"], "tool": "verilog_confirm_spec",
                    "instruction": "先在当前对话展示本版适用约定、独立检查点与波形，再调用宿主确认工具。只有该工具收到用户同意才返回确认命令。"}
        return {"kind": "ask_user", "wait_for_user_reply": True, "documents": result["documents"], "question": result["question"],
                "instruction": "按 spec 技能的确认事项表，从当前版本提取功能、外部接口、验收判据，以及适用的总线、并行、状态、缓冲等约定。"
                               "在当前对话展示“事项｜本次约定或待选方案｜验收示例”和相应波形，发出确认问题后停止。"
                               "只有收到用户明确同意本版的下一条回复，才执行 argv_after_approval。要求修改则修订并重新展示。",
                "argv_after_approval": [*cli, "dispatch", "--work-dir", root, "--confirm", result["revision"]]}
    if status in ("resolve_goal_conflict", "await_user_resume"):
        return {"kind": "wait_for_user", "reason": status}
    if result["next_skill"] is None:
        return {"kind": "deliver", "evidence": "reports/delivery.json" if status == "complete" else "reports/verification.json"}
    action = {"kind": status, "skill": result["next_skill"], "instruction": result["active_skills"][0]["task"]}
    if status == "repair_trace":
        action["instruction"] = f"修复 testbench 的轨迹序列化后重放原激励，保持 DUT 契约。{result['problem']}"
    for row in result["active_skills"]:
        if row["skill"] == "readable-verilog-compact":
            action["required_entries"] = [result["active_skills"][0]["entry"], row["entry"]]
            break
    if status == "inspect_format" and result.get("region_findings"):
        action["instruction"] = "按 files 预览排版差异，再看 region_findings 的文件、行号和区域；核对依赖后只调整涉及的标题或声明组，再续跑。"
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
                resume.extend(["--source", "<rtl_file>"])
            if status == "write_testbench":
                if not inputs.get("bench"):
                    resume.extend(["--testbench", "<tb_file>"])
                if not inputs.get("top"):
                    resume.extend(["--top", "<tb_top>"])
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
        ("generate", "交付目标涉及的 RTL 已编写或由 edit 修复"),
        ("format", "排版差异已处理或已说明保留原因"),
        ("review", "最终源码通过静态审查及接口核对"),
        ("verify", "实际 TB 逐拍对齐 golden，生成验证记录"),
    ]
    if not task["design_only"]:
        stages.append(("manual", "已出版正式规格书（spec）和基于最终源码的代码设计手册（manual），两册均有 MD、DOC、PDF，交付回执为 reports/delivery.json"))
    terminal = "design_verified" if task["design_only"] else "complete"
    finished = result["passed"] and result["status"] == terminal
    # A debug or edit handoff changes the owner without advancing the design phase.
    current = (result["next_skill"] or "").removeprefix("readable-verilog-") or None
    if result["status"] == "select_sources" or current == "edit":
        current = "generate"
    if current == "debug":
        current = "verify" if "simulation" in result or result["status"] == "diagnose_mismatch" else "review"
    result["next_action"] = next_action(result, task)
    result["task"] = task
    result["plan"] = {"stages": [{"order": order, "skill": "readable-verilog-" + skill, "done_when": outcome}
                                 for order, (skill, outcome) in enumerate(stages, 1)],
                      "current_order": next((i for i, (stage, _) in enumerate(stages, 1) if stage == current), None),
                      "current_stage": current, "current_skill": result["next_skill"], "terminal_status": terminal}
    result["host_goal"] = host_handoff(task["objective"], observation, finished)
    return result
