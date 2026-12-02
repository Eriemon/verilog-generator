"""Keep the delivery objective, stage ownership and host Goal handoff explicit."""
import json
from pathlib import Path
import sys


def task_contract(previous, spec, goal, design_only, protocols):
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
    return {"objective": objective or None,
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


def next_action(result, task):
    status = result["status"]
    root = result.get("workspace_check", result.get("layout", {})).get("root")
    cli = [sys.executable, "-B", "-m", "verilog_generator"]
    if status == "draft":
        spec = Path(result["path"])
        if not spec.exists():
            fields = [{"name": "module", "source": "derive_or_ask"},
                      {"name": "target", "choices": list(result["choices"])},
                      {"name": "comment_language", "choices": ["Chinese", "English", "custom"],
                       "default": "Chinese", "custom": "填写具体语言名称"}]
            if not task["objective"]:
                fields.insert(0, {"name": "goal", "source": "derive_or_ask"})
            return {"kind": "prepare_spec", "path": str(spec), "fields": fields,
                    "argv_template": [*cli, "init-spec", "--module", "<module>", "--target", "<target>",
                                      "--comment-language", "<comment_language>", "--out", str(spec)]}
        return {"kind": "edit_spec", "path": str(spec), "instruction": "按 draft_issues 和 problem 修改现有规格；仅汇总尚无依据的设计选择询问用户。"}
    if status == "await_confirmation":
        return {"kind": "ask_user", "documents": result["documents"], "question": result["question"],
                "argv_after_approval": [*cli, "dispatch", "--work-dir", root, "--confirm", result["revision"]]}
    if status in ("resolve_goal_conflict", "await_user_resume"):
        return {"kind": "wait_for_user", "reason": status}
    if result["next_skill"] is None:
        return {"kind": "deliver", "evidence": "reports/delivery.json" if status == "complete" else "reports/verification.json"}
    action = {"kind": status, "skill": result["next_skill"], "instruction": result["active_skills"][0]["task"]}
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
    stages = [
        ("workspace", "工作区目录与源文件归属明确"),
        ("spec", "已生成 spec 讨论稿，用户已确认本版实现目标、注释语言、接口、行为和波形"),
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
