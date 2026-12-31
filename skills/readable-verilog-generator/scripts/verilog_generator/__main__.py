"""共享命令入口。"""
import argparse
import difflib
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def compact_report(report, evidence_path, *, brief=False):
    """Keep actionable failures and hand large traces back by file path."""
    result = dict(report, report_path=str(evidence_path))
    if report.get("plan", {}).get("changed") is False:
        result["plan"] = {k: v for k, v in report["plan"].items() if k != "stages"}
    if "trace" in result:
        result["cycles"] = len(result.pop("trace"))
    if "simulation" in result:
        sim = result["simulation"]
        result["simulation"] = {k: v for k, v in sim.items() if k != "stages"}
    for field in ("invocation", "verified_sources", "golden_sha256"):
        result.pop(field, None)
    if brief:
        plan = report.get("plan", {})
        if "stage_progress" in report:
            progress = report["stage_progress"]
            result["current_stage"] = progress["current_stage"]
            result["current_order"] = progress["current_order"]
            result["stage_progress"] = progress
            if report.get("task", {}).get("dsh_session"):
                result["dsh_session"] = report["task"]["dsh_session"]
        if plan.get("current_order"):
            result["stage_done_when"] = plan["stages"][plan["current_order"] - 1]["done_when"]
        elif report.get("task_type") in {"debug", "optimize"} and result.get("current_order") is not None:
            order = result["current_order"]
            result["stage_done_when"] = plan["stages"][order - 1]["task"] if order else "已有工程源文件已按编译顺序确定"
        if report.get("status") == "await_confirmation" or (report.get("status") == "draft" and report.get("problem")):
            # Keep actionable renames in the brief without echoing every port and parameter.
            suggestions = [{"module": module["module"], "name": pin["name"], "suggested_protocol_name": pin["suggested_protocol_name"]}
                           for module in result.pop("interface_review", []) for pin in module["ports"]
                           if "suggested_protocol_name" in pin]
            if suggestions:
                result["port_name_suggestions"] = suggestions
        if report.get("status") == "draft" and report.get("problem"):
            issues = result.get("draft_issues", [])
            if len(issues) > 12:
                result["draft_issue_count"] = len(issues)
                result["draft_issues"] = issues[:12]
            result["problem"] = report["problem"][:1200]
        for field in ("plan", "task", "workspace_check", "testbench_inputs"):
            result.pop(field, None)
        if report.get("status") == "write_testbench":
            result.pop("review", None)
        result["active_skills"] = report["active_skills"]
        action = dict(result["next_action"])
        if action.get("tool") == "verilog_confirm_spec" and report.get("spec_questions"):
            # The native tool reads the full handoff and returns the continuation after an actual reply.
            for key in ("question", "spec_questions"):
                result.pop(key, None)
            for key in ("after_user_reply", "argv_after_answers"):
                action.pop(key, None)
        if "after_user_reply" in action:
            action["after_user_reply"] = dict(action["after_user_reply"])
        for step in (action, action.get("after_user_reply", {})):
            for key, argv in step.items():
                if isinstance(argv, list) and argv[2:5] == ["-m", "verilog_generator", "dispatch"]:
                    step[key] = [*argv, "--brief"]
        result["next_action"] = action
        if report.get("status") == "await_confirmation" and action.get("tool") == "verilog_confirm_spec":
            # Lead with the native card, which already reads the version-bound Markdown and links.
            for key in ("question", "spec_files", "documents"):
                result.pop(key, None)
            result = {"status": result.pop("status"), "next_action": result.pop("next_action"), **result}
        if result["passed"]:
            result.pop("manuals", None)
            result.pop("review", None)
    return result


def verification_summary(report, directory, fail_marker):
    """Save the complete simulator transcript and return a bounded CLI response."""
    directory.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=directory,
                                     prefix="verify-", suffix=".json", delete=False) as evidence:
        json.dump(report, evidence, ensure_ascii=False)
    stages = report["stages"]
    result = {key: report[key] for key in ("passed", "functional_verdict", "self_check")}
    if "blocked_markdown" in report:
        result["blocked_markdown"] = report["blocked_markdown"]
    result.update(report_path=str(Path(evidence.name).resolve()), compile_exit=stages[0]["returncode"],
                  simulation_exit=stages[1]["returncode"] if len(stages) > 1 else None)
    stdout = stages[-1]["stdout"].splitlines()
    result["trace_rows"] = report["trace_rows"]
    if not report["passed"]:
        lines = [line.strip() for line in stages[-1]["stderr"].splitlines() + stdout
                 if line.strip() and not line.startswith("RVG_TRACE ")]
        from .verification.simulate import failure_line
        marker = failure_line(lines, fail_marker)
        error = next((line for line in lines if "error" in line.lower() or "fatal" in line.lower()), None)
        fallback = (lines[0] if lines else "工具以非零状态退出") if stages[-1]["returncode"] else "未观察到通过标记"
        result["diagnostic"] = (report.get("trace_error") or marker or error or fallback)[:500]
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(prog="readable-verilog")
    sub = parser.add_subparsers(dest="command", required=True)
    diagram = sub.add_parser("schematic", help="在本机浏览 RTL 层次和电路，支持显式保存参数")
    diagram.add_argument("--work-dir", required=True, type=Path)
    diagram.add_argument("--source", action="append", type=Path, default=[], help="相对工程根的 RTL 路径，可重复")
    diagram.add_argument("-I", "--include", action="append", type=Path, default=[])
    diagram.add_argument("--top", help="设计顶层模块")
    diagram.add_argument("--port", type=int, default=0, help="本地端口，默认自动分配")
    bus = sub.add_parser("bus", help="选择接口族、事务条件和边界验证参考")
    bus.add_argument("--protocol", action="append", default=[])
    fpga = sub.add_parser("fpga", help="按厂商、器件系列或料号选择资源与文档")
    for field in ("vendor", "family", "part", "resource"):
        fpga.add_argument("--" + field, default="")
    pins = sub.add_parser("bus-ports", help="从生成的 RTL 或 stub 读取真实端口")
    pins.add_argument("--top", required=True)
    pins.add_argument("--instance")
    pins.add_argument("--veo", type=Path)
    pins.add_argument("-I", "--include", type=Path, action="append", default=[])
    pins.add_argument("files", type=Path, nargs="+")
    project = sub.add_parser("workspace", help="检查或初始化 RTL 工程的固定目录")
    project.add_argument("--work-dir", type=Path, required=True)
    project.add_argument("--init", action="store_true")
    manuals = sub.add_parser("manual", help="核对源码说明，导出规格与实现手册")
    manuals.add_argument("--work-dir", type=Path, required=True)
    manuals.add_argument("--spec-md", type=Path, action="append", default=[])
    manuals.add_argument("--export", action="store_true")
    fmt = sub.add_parser("format", help="比较或写回排版结果")
    fmt.add_argument("file", type=Path)
    fmt.add_argument("--source", type=Path, action="append", default=[], help="读取子模块端口定义，可重复；只格式化目标文件")
    fmt.add_argument("--style", choices=("compact", "relaxed"), default="compact", help="排版风格，默认 compact")
    fmt.add_argument("--spec", type=Path, help="按工程规格中的注释语言生成和检查区域标题")
    fmt.add_argument("--align-instance-columns", action="store_true", help="分组对齐具名实例参数和端口映射的括号")
    mode = fmt.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check-regions", action="store_true", help="只读检查区域标题与代码位置，输出源码行号")
    fmt.add_argument("--regions-only", action="store_true", help="仅修正区域注释，可配合 --write")
    check = sub.add_parser("review", help="静态审查并对齐已有信号尾注")
    check.add_argument("--check-only", action="store_true", help="保留源码，报告待对齐的尾注")
    check.add_argument("--architecture-checks", action="store_true")
    debug = sub.add_parser("diagnose", help="从仿真/综合诊断追到直接驱动和上游实例")
    debug.add_argument("--stage", choices=("elaboration", "simulation", "synthesis"), required=True)
    evidence = debug.add_mutually_exclusive_group()
    evidence.add_argument("--log", type=Path)
    evidence.add_argument("--message", default="")
    debug.add_argument("--signal", help="优先使用具体实例的完整信号路径")
    debug.add_argument("--top", help="展开顶层，如仿真 testbench 或综合 DUT")
    debug.add_argument("--module", help="限制起始信号所属的模块定义")
    debug.add_argument("--max-depth", type=int, default=8)
    comments = sub.add_parser("comment-check", help="核对仅注释修改")
    comments.add_argument("before", type=Path)
    comments.add_argument("after", type=Path)
    sim = sub.add_parser("verify", help="编译或运行 testbench")
    sim.add_argument("--top", required=True)
    sim.add_argument("--run", action="store_true")
    sim.add_argument("--timeout", type=int, default=120)
    sim.add_argument("--pass-marker", help="自检完成行的标记")
    sim.add_argument("--fail-marker", help="自检失败行的标记")
    sim.add_argument("--report-dir", type=Path, help="保存完整日志到此目录，仅回显验收摘要")
    sim.add_argument("--blocked-markdown", type=Path, help="验证受阻时写入的 Markdown 路径")
    draft = sub.add_parser("init-spec", help="从参数化模板创建待讨论的规格")
    from .specs.specification import TARGET_KINDS
    draft.add_argument("--comment-language", default="Chinese", help="Chinese（默认）、English 或自定义语言")
    draft.add_argument("--target", choices=TARGET_KINDS, help="已确定的 RTL 实现目标")
    draft.add_argument("--simulator", help="本次需要记录的仿真软件")
    draft.add_argument("--synthesis-tool", help="本次需要记录的综合软件")
    draft.add_argument("--module", action="append", required=True)
    draft.add_argument("--out", type=Path, required=True)
    model = sub.add_parser("run-model", help="按规格场景检查独立 Python 模型并冻结 golden")
    model.add_argument("--spec", type=Path, required=True)
    model.add_argument("--model", type=Path, required=True)
    model.add_argument("--out-dir", type=Path, required=True)
    flow = sub.add_parser("dispatch", help="判定任务并调度新设计、已有 RTL 排错或优化")
    flow.add_argument("--blocked-markdown", type=Path, help="完整任务仿真受阻时的 Markdown 路径")
    flow.add_argument("--work-dir", type=Path, required=True)
    edits = flow.add_mutually_exclusive_group()
    edits.add_argument("--check-edits", action="store_true", help="检查网页待处理修订，不推进任务")
    edits.add_argument("--start-review",metavar="TOKEN",help="标记本轮修订正在审阅")
    flow.add_argument("--review-file",metavar="JSON",help="逐条审阅意见 JSON 数组，- 从标准输入读取")
    edits.add_argument("--ack-edits", metavar="TOKEN", help="按批次及源码版本确认已审阅网页修改")
    flow.add_argument("--style", choices=("compact", "relaxed"), help="保存当前设计的代码风格，默认 compact")
    flow.add_argument("--dsh-session", help="由 DSH verilog_runtime 提供，绑定宿主交互确认")
    flow.add_argument("--task-type", choices=("design", "debug", "optimize"), help="新设计、已有 RTL 排错或已有 RTL 优化；显式选择优先")
    discussion = flow.add_mutually_exclusive_group()
    discussion.add_argument("--precision-search", nargs=2, metavar=("ACTION", "TOKEN"),
                            help="按当前模型交接执行精度选择 yes/no、搜索 run 或保留原规格 keep")
    discussion.add_argument("--spec-question", action="append", nargs="+", metavar="TEXT",
                            help="一道选择题：题干、可点击的答案依次作为独立参数传入；可重复")
    flow.add_argument("--spec-input", dest="spec_question", action="append", metavar="QUESTION",
                      help="仅需用户填写实际路径或其他无法列举的值时使用；可与选择题混用")
    discussion.add_argument("--spec-answered", action="store_true", help="收到用户回复并处理当前草稿的问题；仍须单独确认最终规格")
    flow.add_argument("--goal", help="用户要求交付的具体结果及验收条件；续跑时复用")
    flow.add_argument("--host-goal-file", type=Path, help="本轮原生 get_goal 的 JSON 回读，可用 - 从 stdin 输入")
    delivery = flow.add_mutually_exclusive_group()
    delivery.add_argument("--design-only", dest="design_only", action="store_true", help="显式省略最终文档；仍需确认 spec 并通过逐拍验收")
    delivery.add_argument("--with-manuals", dest="design_only", action="store_false", help="出版规格书与最终代码设计手册（新任务默认）")
    flow.set_defaults(design_only=None)
    flow.add_argument("--protocol", action="append", default=[], help="需求阶段显式指定接口，桥接可重复给出")
    decision = flow.add_mutually_exclusive_group()
    decision.add_argument("--confirm", metavar="SPEC_SHA256")
    decision.add_argument("--reopen", metavar="QUESTION")
    flow.add_argument("--source", type=Path, action="append", default=[])
    flow.add_argument("--testbench", type=Path, action="append", default=[])
    flow.add_argument("--top")
    flow.add_argument("-I", "--include", type=Path, action="append", default=[])
    flow.add_argument("--keep-layout", metavar="REASON")
    flow.add_argument("--pass-marker")
    flow.add_argument("--fail-marker")
    for name in ("write-spec", "run-workflow"):
        workflow = sub.add_parser(name)
        if name == "run-workflow":
            workflow.add_argument("--blocked-markdown", type=Path, help="仿真受阻回应路径")
        workflow.add_argument("--spec", type=Path, required=True)
        workflow.add_argument("--out-dir", type=Path, required=True)
        workflow.add_argument("--source", type=Path, action="append", required=name == "run-workflow", default=[])
        workflow.add_argument("-I", "--include", type=Path, action="append", default=[])
        if name == "write-spec":
            workflow.add_argument("--fix-parameter-names", action="store_true", help="原子修正草稿参数名与引用后生成规格")
        if name == "run-workflow":
            workflow.add_argument("--testbench", type=Path, action="append", required=True)
            workflow.add_argument("--top", required=True)
            workflow.add_argument("--expected", type=Path, required=True)
            workflow.add_argument("--pass-marker", help="自检成功的完整标记行，与 --fail-marker 配对")
            workflow.add_argument("--fail-marker", help="自检失败行的标记")
    display = flow.add_mutually_exclusive_group()
    display.add_argument("--brief", action="store_true", help="只回显当前阶段交接、证据和续跑动作")
    for command in (display, model, sub.choices["run-workflow"]):
        command.add_argument("--full-report", action="store_true", help="在标准输出包含完整逐拍证据")
    for command in (check, sim, debug):
        command.add_argument("files", type=Path, nargs="+")
        command.add_argument("-I", "--include", type=Path, action="append", default=[])
    args = parser.parse_args(argv)
    try:
        if args.command == "schematic":
            from .schematic.server import serve
            return serve(args)
        if args.command == "format":
            from .formatting.render import format_file, port_comments_from_sources, region_text
            labels = None
            align_columns = args.align_instance_columns
            if args.spec:
                from .formatting.regions import region_labels
                from .specs.specification import comment_language
                doc = json.loads(args.spec.read_bytes())
                labels = region_labels(comment_language(doc), doc.get("region_titles", {}))
                align_columns = align_columns or doc.get("align_instance_columns", False)
            if args.check_regions:
                _, findings = region_text(args.file.read_bytes().decode("utf-8-sig"), args.file, labels)
                checked = not any(f["rule"] == "region.skipped" for f in findings)
                print(json.dumps({"file": str(args.file), "checked": checked, "passed": not findings, "findings": findings},
                                 ensure_ascii=False, indent=2))
                if not checked:
                    return 2
                return 1 if findings else 0
            comments = port_comments_from_sources([args.file, *args.source]) if args.source and not args.regions_only else None
            before, after = format_file(args.file, args.write, args.regions_only, labels=labels,
                                        align_instance_columns=align_columns, port_comments=comments, style=args.style)
            if args.write:
                print(f"> INFO: [Format] {args.file}")
            else:
                sys.stdout.writelines(difflib.unified_diff(before.splitlines(True), after.splitlines(True),
                                                          fromfile=str(args.file), tofile=str(args.file)))
            return 0
        if args.command == "dispatch":
            from .dispatch import dispatch
            observation = None
            if args.host_goal_file is not None:
                raw = sys.stdin.buffer.read() if str(args.host_goal_file) == "-" else args.host_goal_file.read_bytes()
                observation = json.loads(raw)
                if not isinstance(observation, dict):
                    raise ValueError("宿主 Goal 回读应为 JSON 对象")
            opinions = None
            if args.review_file:
                opinions = json.loads(sys.stdin.buffer.read() if args.review_file=="-" else Path(args.review_file).read_bytes())
            report = dispatch(args.work_dir, args.confirm, args.reopen, args.source, args.testbench,
                              args.top, args.include, args.keep_layout, args.pass_marker, args.fail_marker, args.protocol, args.design_only,
                              args.goal, observation, args.task_type, args.spec_question, args.spec_answered, args.dsh_session,
                              precision_search=args.precision_search, style=args.style,
                              check_edits=args.check_edits, ack_edits=args.ack_edits, opinions=opinions, start_review=args.start_review)
            if "simulation" in report and not report["simulation"]["passed"]:
                from .blocked_report import record_simulation_blocker
                record_simulation_blocker(report, report["simulation"], args.blocked_markdown or
                                          args.work_dir / "reports/verification-blocked.md")
            if not args.full_report and (args.brief or report["status"] != "organize_workspace"):
                root = args.work_dir.resolve()
                folder = root / (".readable-verilog" if (root / "spec.json").is_file() or
                                 (root / "model.py").is_file() else "reports/workflow")
                if report["status"] not in {"review_user_edits","no_pending_edits","edits_reviewed","reviewing_edits","await_edit_reply"}:
                    report = compact_report(report, folder / "last-run.json", brief=args.brief)
                if report["status"] == "organize_workspace":
                    report.pop("report_path", None)
            print(json.dumps(report, ensure_ascii=not sys.stdout.isatty(), indent=None if args.brief else 2))
            return 0 if report["passed"] else 1
        if args.command == "bus":
            from .interfaces.catalog import profiles
            report = profiles(args.protocol)
        elif args.command == "fpga":
            from .devices.catalog import lookup
            report = lookup(args.vendor, args.family, args.part, args.resource)
        elif args.command == "bus-ports":
            from .interfaces.ports import inspect_ports
            report = inspect_ports(args.files, args.top, args.instance, args.include, args.veo)
        elif args.command in ("workspace", "manual"):
            from .workspaces.layout import workspace
            report = workspace(args.work_dir, initialize=getattr(args, "init", False))
            if args.command == "manual" and report["passed"]:
                from .manuals.delivery import manual_audit, publish
                root = args.work_dir.resolve()
                inventory = report["sources"]
                report = (publish(root, args.spec_md, inventory) if args.export else
                          manual_audit(root, inventory))
        elif args.command == "init-spec":
            from .specs.specification import create_draft
            report = create_draft(args.module, args.out, args.target, args.comment_language, args.simulator, args.synthesis_tool)
        elif args.command == "run-model":
            from .models.golden import run_model
            from .dispatch import require_model_approval, save
            approved = require_model_approval(args.spec)
            report = run_model(args.spec, args.model)
            if report["passed"]:
                if report["spec_sha256"] != approved or require_model_approval(args.spec) != approved:
                    raise ValueError("模型运行期间确认版本已变更，取消保存 golden")
                args.out_dir.mkdir(parents=True, exist_ok=False)
                save(args.out_dir / "golden.json", report)
                if not args.full_report:
                    report = compact_report(report, args.out_dir / "golden.json")
        elif args.command in {"write-spec", "run-workflow"}:
            from .workflows.full import deliver
            if args.command == "run-workflow":
                from .dispatch import require_model_approval
                require_model_approval(args.spec)
            renames = []
            if getattr(args, "fix_parameter_names", False):
                from .specs.parameter_names import normalize_draft
                from .dispatch import approval_folder
                folder = approval_folder(args.spec)
                state = folder / "state.json"
                if (folder / "approved-model-cases.json").exists() or (state.is_file() and
                        json.loads(state.read_bytes()).get("confirmed")):
                    raise ValueError("该工程已有获准示例；请提出修改并重新送审，禁用自动草稿改名")
                if args.source or args.out_dir.exists():
                    raise ValueError("--fix-parameter-names 仅用于新草稿，请选择新输出目录并省略已有 RTL 源清单")
                renames = normalize_draft(args.spec)
            report = deliver(args.spec, args.out_dir, args.source, getattr(args, "testbench", ()),
                             getattr(args, "top", None), getattr(args, "expected", None), args.include,
                             pass_marker=getattr(args, "pass_marker", None), fail_marker=getattr(args, "fail_marker", None))
            if renames:
                report["parameter_renames"] = renames
            if args.command == "run-workflow" and "simulation" in report:
                from .blocked_report import record_simulation_blocker
                record_simulation_blocker(report, report["simulation"],
                                          args.blocked_markdown or Path("reports/verification-blocked.md"))
            if args.command == "run-workflow" and not args.full_report:
                report = compact_report(report, args.out_dir / "report.json")
        elif args.command == "comment-check":
            from .edits.comments import compare
            report = compare(args.before, args.after)
        elif args.command == "diagnose":
            from .debugging.locate import diagnose, read_text
            report = diagnose(args.files, args.stage, read_text(args.log) if args.log else args.message,
                              args.signal, args.top, args.include, args.max_depth, args.module)
        elif args.command == "review":
            from .checks.design import review
            report = review(args.files, args.include, args.architecture_checks, fix_alignment=not args.check_only)
        else:
            from .verification.simulate import verify
            if args.timeout <= 0:
                raise ValueError("timeout 必须大于零")
            report = verify(args.files, args.top, args.include, args.run, args.timeout,
                            args.pass_marker, args.fail_marker)
            from .blocked_report import record_simulation_blocker
            record_simulation_blocker(report, report, args.blocked_markdown or Path("reports/verification-blocked.md"))
            if args.report_dir is not None:
                report = verification_summary(report, args.report_dir, args.fail_marker)
        print(json.dumps(report, ensure_ascii=not sys.stdout.isatty(), indent=None if args.command == "init-spec" else 2))
        return 0 if report["passed"] else 1
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, ImportError, SyntaxError, subprocess.SubprocessError) as error:
        if args.command == "verify" or (args.command in {"dispatch", "run-workflow"} and
                (isinstance(error, (subprocess.SubprocessError, ImportError, FileNotFoundError)) or "Icarus" in str(error))):
            from .blocked_report import write_blocked
            dest = args.blocked_markdown or Path(getattr(args, "work_dir", "."), "reports/verification-blocked.md")
            path = write_blocked(dest, [sys.executable, "-m", "verilog_generator", *(sys.argv[1:] if argv is None else argv)], error)
            print(f"> ERR: [Verification] {path}", file=sys.stderr)
        print(f"> ERR: [Verilog] {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
