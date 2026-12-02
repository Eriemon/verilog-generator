"""共享命令入口。"""
import argparse
import difflib
import json
from pathlib import Path
import subprocess
import sys


def compact_report(report, evidence_path):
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
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(prog="readable-verilog")
    sub = parser.add_subparsers(dest="command", required=True)
    bus = sub.add_parser("bus", help="选择接口族、事务条件和边界验证参考")
    bus.add_argument("--protocol", action="append", default=[])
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
    fmt.add_argument("--spec", type=Path, help="按工程规格中的注释语言生成和检查区域标题")
    mode = fmt.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check-regions", action="store_true", help="只读检查区域标题与代码位置，输出源码行号")
    fmt.add_argument("--regions-only", action="store_true", help="仅修正区域注释，可配合 --write")
    check = sub.add_parser("review", help="只读静态审查")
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
    draft = sub.add_parser("init-spec", help="从参数化模板创建待讨论的规格")
    from .specs.specification import TARGET_KINDS
    draft.add_argument("--comment-language", default="Chinese", help="Chinese（默认）、English 或自定义语言")
    draft.add_argument("--target", choices=TARGET_KINDS, help="已确定的 RTL 实现目标")
    draft.add_argument("--module", action="append", required=True)
    draft.add_argument("--out", type=Path, required=True)
    model = sub.add_parser("run-model", help="按规格场景检查独立 Python 模型并冻结 golden")
    model.add_argument("--spec", type=Path, required=True)
    model.add_argument("--model", type=Path, required=True)
    model.add_argument("--out-dir", type=Path, required=True)
    flow = sub.add_parser("dispatch", help="推进规格讨论、模型检查和 RTL 验收")
    flow.add_argument("--work-dir", type=Path, required=True)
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
        workflow.add_argument("--spec", type=Path, required=True)
        workflow.add_argument("--out-dir", type=Path, required=True)
        workflow.add_argument("--source", type=Path, action="append", required=name == "run-workflow", default=[])
        workflow.add_argument("-I", "--include", type=Path, action="append", default=[])
        if name == "run-workflow":
            workflow.add_argument("--testbench", type=Path, action="append", required=True)
            workflow.add_argument("--top", required=True)
            workflow.add_argument("--expected", type=Path, required=True)
    for command in (flow, model, sub.choices["run-workflow"]):
        command.add_argument("--full-report", action="store_true", help="在标准输出包含完整逐拍证据")
    for command in (check, sim, debug):
        command.add_argument("files", type=Path, nargs="+")
        command.add_argument("-I", "--include", type=Path, action="append", default=[])
    args = parser.parse_args(argv)
    try:
        if args.command == "format":
            from .formatting.render import format_file, region_text
            labels = None
            if args.spec:
                from .formatting.regions import region_labels
                from .specs.specification import comment_language
                doc = json.loads(args.spec.read_bytes())
                labels = region_labels(comment_language(doc), doc.get("region_titles", {}))
            if args.check_regions:
                _, findings = region_text(args.file.read_bytes().decode("utf-8-sig"), args.file, labels)
                checked = not any(f["rule"] == "region.skipped" for f in findings)
                print(json.dumps({"file": str(args.file), "checked": checked, "passed": not findings, "findings": findings},
                                 ensure_ascii=False, indent=2))
                if not checked:
                    return 2
                return 1 if findings else 0
            before, after = format_file(args.file, args.write, args.regions_only, labels=labels)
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
            report = dispatch(args.work_dir, args.confirm, args.reopen, args.source, args.testbench,
                              args.top, args.include, args.keep_layout, args.pass_marker, args.fail_marker, args.protocol, args.design_only,
                              args.goal, observation)
            if not args.full_report and report["status"] != "organize_workspace":
                root = args.work_dir.resolve()
                folder = root / (".readable-verilog" if (root / "spec.json").is_file() or
                                 (root / "model.py").is_file() else "reports/workflow")
                report = compact_report(report, folder / "last-run.json")
            print(json.dumps(report, ensure_ascii=not sys.stdout.isatty(), indent=2))
            return 0 if report["passed"] else 1
        if args.command == "bus":
            from .interfaces.catalog import profiles
            report = profiles(args.protocol)
        elif args.command == "bus-ports":
            from .interfaces.ports import inspect_ports
            report = inspect_ports(args.files, args.top, args.instance, args.include, args.veo)
        elif args.command in ("workspace", "manual"):
            from .workspaces.layout import workspace
            report = workspace(args.work_dir, initialize=getattr(args, "init", False))
            if args.command == "manual" and report["passed"]:
                from .manuals.delivery import audit, publish
                root = args.work_dir.resolve()
                inventory = report["sources"]
                report = (publish(root, args.spec_md, inventory) if args.export else
                          audit(root, inventory, prepare=True))
        elif args.command == "init-spec":
            from .specs.specification import create_draft
            report = create_draft(args.module, args.out, args.target, args.comment_language)
        elif args.command == "run-model":
            from .models.golden import run_model
            from .dispatch import save
            report = run_model(args.spec, args.model)
            if report["passed"]:
                args.out_dir.mkdir(parents=True, exist_ok=False)
                save(args.out_dir / "golden.json", report)
                if not args.full_report:
                    report = compact_report(report, args.out_dir / "golden.json")
        elif args.command in {"write-spec", "run-workflow"}:
            from .workflows.full import deliver
            report = deliver(args.spec, args.out_dir, args.source, getattr(args, "testbench", ()),
                             getattr(args, "top", None), getattr(args, "expected", None), args.include)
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
            report = review(args.files, args.include, args.architecture_checks)
        else:
            from .verification.simulate import verify
            if args.timeout <= 0:
                raise ValueError("timeout 必须大于零")
            report = verify(args.files, args.top, args.include, args.run, args.timeout,
                            args.pass_marker, args.fail_marker)
        print(json.dumps(report, ensure_ascii=not sys.stdout.isatty(), indent=2))
        return 0 if report["passed"] else 1
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, ImportError, SyntaxError, subprocess.SubprocessError) as error:
        print(f"> ERR: [Verilog] {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
