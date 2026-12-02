"""Keep the delivery objective, stage ownership and host Goal handoff explicit."""
import json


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
    result["task"] = task
    result["plan"] = {"stages": [{"skill": "readable-verilog-" + skill, "done_when": outcome}
                                 for skill, outcome in stages],
                      "current_stage": current, "current_skill": result["next_skill"], "terminal_status": terminal}
    result["host_goal"] = host_handoff(task["objective"], observation, finished)
    return result
