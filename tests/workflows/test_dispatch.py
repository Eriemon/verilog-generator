"""独立验证调度、用户确认、模型退回与真实 RTL 对拍。"""
import re
import json
import os
import subprocess
import sys
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from verilog_generator.dispatch import dispatch
from verilog_generator.formatting.render import format_file
from verilog_generator.specs.specification import create_draft, load_spec


class DesignDispatch(unittest.TestCase):
    def test_coverage_requests_review_without_changing_verdict(self):
        from verilog_generator.orchestration import next_action

        reports = [{"path": "reports/coverage.json"}]
        evidence = {"reports": reports, "simulation": {"functional_verdict": "pass"}}
        result = {"status": "write_manuals", "next_skill": "readable-verilog-manual",
                  "manuals": {"design_manual": {"evidence": evidence}}, "spec_files": [],
                  "active_skills": [{"skill": "readable-verilog-manual", "entry": "manual", "task": "write"},
                                    {"skill": "readable-verilog-verify", "entry": "verify"}],
                  "verification_report": "verification.json", "golden": "golden"}
        default = next_action(result, {})
        self.assertNotIn("coverage_review", default["instruction"])
        self.assertNotIn("verify", default["required_entries"])
        reports[0]["coverage_review"] = [{"metric":"branch", "reasons":["零命中"]}]
        action = next_action(result, {})
        self.assertIn("verify", action["required_entries"])
        self.assertTrue(set(default["required_entries"]).issubset(action["required_entries"]))
        self.assertIn("coverage_review", action["instruction"])
        self.assertEqual(action["kind"], "write_manuals")
        self.assertEqual(action["design_manual"]["evidence"]["simulation"]["functional_verdict"], "pass")

    def test_format_handoff_preserves_port_definition_sources(self):
        from verilog_generator.dispatch import assign_skills
        from verilog_generator.orchestration import next_action

        result = assign_skills({"next_skill": "readable-verilog-format", "status": "inspect_format",
                                "files": ["rtl/parent.v"], "format_sources": ["rtl/child.v", "rtl/parent.v"]})
        action = next_action(result, {})
        self.assertEqual(action["files"], ["rtl/parent.v"])
        self.assertEqual(action["format_sources"], ["rtl/child.v", "rtl/parent.v"])
        self.assertIn("--source", action["instruction"])

    def test_review_window_excludes_later_manual_samples(self):
        from verilog_generator.dispatch import review_section
        case = {"id": "hold", "inputs": [{"en": 0}, {"en": 1}],
                "checks": [{"cycle": 0, "outputs": {"q": 0}}, {"cycle": 1, "outputs": {"q": 7}}],
                "illustrate_cycle": 1}
        diagram = {"id": "reset", "model_case": "hold", "start_cycle": 0, "samples": [{"q": 0}]}
        text = review_section("reg", {"model_cases": [case], "timing_diagrams": [diagram]},
                              [{"name": "q", "direction": "output"}], Path("reg/reg_spec.md"))
        self.assertIn("q=0", text)
        self.assertNotIn("q=7", text)

    def test_partial_resume_retains_source_order_and_bench(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dispatch(root, goal="设计校验逻辑")
            files = [root / rel for rel in ("rtl/b.v", "rtl/a.v", "tb/check.v")]
            for file in files:
                file.write_text(f"module {file.stem}; endmodule")
            initial = dispatch(root, sources=files[:2], bench=files[2:], top="check", includes=[root],
                               pass_marker="OK", fail_marker="BAD")
            inputs = initial["task"]["inputs"]
            resumed = dispatch(root, keep_layout="retain layout")
            self.assertEqual(resumed["task"]["inputs"], dict(inputs, keep_layout="retain layout"))
            self.assertEqual(dispatch(root, top="check")["task"]["inputs"]["pass_marker"], "OK")
            switched = dispatch(root, top="other")["task"]["inputs"]
            self.assertEqual(switched["sources"], inputs["sources"])
            self.assertEqual((switched["pass_marker"], switched["fail_marker"]), (None, None))
            replaced = dispatch(root, sources=[files[0]])["task"]["inputs"]
            self.assertEqual(replaced["bench"], [])
            self.assertIsNone(replaced["top"])
            self.assertNotIn("inputs", dispatch(root, goal="另一个设计")["task"])

    def test_conflicting_fpga_target_is_not_sent_for_approval(self):
        template = Path(__file__).resolve().parents[2] / "skills/readable-verilog-spec/references/capture-spec.json"
        with tempfile.TemporaryDirectory() as tmp:
            doc = json.loads(template.read_bytes())
            for vendor, family, part in (("xilinx", "Artix-7", "GW1N-1"), ("xilinx", "Artix-7", "xc7k325t"),
                                         ("gowin", "Artix-7", "")):
                with self.subTest(vendor=vendor, part=part):
                    doc["implementation_target"].update(vendor=vendor, family=family, part=part)
                    Path(tmp, "spec.json").write_text(json.dumps(doc))
                    result = dispatch(tmp)
                    self.assertEqual(result["status"], "draft")
                    self.assertIn("冲突", result["problem"])
            doc["implementation_target"].update(vendor="xilinx", part="custom-part")
            Path(tmp, "spec.json").write_text(json.dumps(doc))
            self.assertTrue(load_spec(Path(tmp, "spec.json")))

    @unittest.skipUnless(shutil.which("wavedrom"), "需要 WaveDrom CLI")
    @patch("verilog_generator.dispatch.approve_revision", return_value=None)
    def test_review_assets_must_stay_bound_after_confirmation(self, decision):
        from verilog_generator.dispatch import require_model_approval
        template = Path(__file__).resolve().parents[2] / "skills/readable-verilog-spec/references/capture-spec.json"
        with tempfile.TemporaryDirectory() as tmp:
            spec = Path(tmp, "spec.json")
            spec.write_bytes(template.read_bytes())
            pending = dispatch(tmp)
            folder = Path(pending["documents"]) / "capture"
            assets = [folder / name for name in ("architecture-1.svg", "waveforms/hold.svg", "waveforms/hold.json", "model_cases/hold.json")]
            for asset in assets:
                with self.subTest(before=asset.name):
                    original = asset.read_bytes()
                    try:
                        asset.write_bytes(b"changed")
                        with self.assertRaises(ValueError):
                            dispatch(tmp, confirm=pending["revision"])
                    finally:
                        asset.write_bytes(original)
            self.assertEqual(dispatch(tmp, confirm=pending["revision"])["status"], "write_model")
            for asset in [*assets, Path(pending["spec_files"][0])]:
                with self.subTest(after=asset.name):
                    original = asset.read_bytes()
                    try:
                        asset.write_bytes(b"stale")
                        with self.assertRaises(ValueError):
                            require_model_approval(spec)
                        with self.assertRaises(ValueError):
                            dispatch(tmp)
                    finally:
                        asset.write_bytes(original)
            self.assertEqual(require_model_approval(spec), pending["revision"])

    def test_review_tables_bind_each_modules_own_wave_window(self):
        from verilog_generator.dispatch import review_section
        pins = [{"name": "q", "direction": "output"}]
        case = {"id": "sample", "inputs": [{"en": 0}, {"en": 1}],
                "checks": [{"cycle": 0, "outputs": {"q": 0}}, {"cycle": 1, "outputs": {"q": 9}}]}
        diagram = {"id": "accepted", "feature": "采样", "input_condition": "使能有效",
                   "model_case": "sample", "signals": ["q"], "start_cycle": 1, "samples": [{"q": 9}]}
        module = {"description": "输入|输出\n同拍", "model_cases": [case], "timing_diagrams": [diagram]}
        path = Path("docs/spec with space/top/top_spec.md")
        first = review_section("top", module, pins, path)
        self.assertIn(r"输入\|输出 同拍", first)
        self.assertIn("| 采样 | 使能有效 | 第 1 拍（输入 en=1）预期 q=9 |", first)
        self.assertIn("docs/spec%20with%20space/top/waveforms/accepted.svg", first)
        self.assertNotIn("q=0", first)
        diagram["effect"] = "沿后保持"
        second = review_section("aux", {"timing_diagrams": [dict(diagram, model_case=None)]},
                                pins, Path("aux/aux_spec.md"))
        self.assertIn("| 采样 | 使能有效 | 沿后保持 |", second)
        self.assertNotIn("q=9", second)
        self.assertIn("本版尚未给出对应验收示例", review_section("plain", {}, pins, path))

    def test_changed_examples_need_fresh_user_approval(self):
        from verilog_generator.dispatch import require_model_approval
        example = Path(__file__).resolve().parents[2] / "skills/readable-verilog-spec/references/capture-spec.json"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            spec = root / "spec.json"
            spec.write_bytes(example.read_bytes())
            first = dispatch(root)
            with self.assertRaises(ValueError):
                require_model_approval(spec)
            with patch("verilog_generator.dispatch.approve_revision") as decision:
                self.assertEqual(dispatch(root, confirm=first["revision"])["status"], "write_model")
                self.assertIsNone(decision.call_args.args[2])
            require_model_approval(spec)
            anchor = root / ".readable-verilog/approved-model-cases.json"
            frozen = anchor.read_bytes()
            rename = subprocess.run([sys.executable, "-B", "-m", "verilog_generator", "write-spec",
                                     "--spec", str(spec), "--out-dir", str(root / "preview"), "--fix-parameter-names"],
                                    capture_output=True, timeout=20)
            self.assertNotEqual(rename.returncode, 0)
            self.assertEqual(spec.read_bytes(), example.read_bytes())
            doc = json.loads(spec.read_bytes())
            doc["model_cases"].append(dict(doc["model_cases"][0], id="additional_example"))
            spec.write_text(json.dumps(doc), encoding="utf8")
            pending = dispatch(root)
            self.assertIn("model-cases.diff", pending["question"])
            diff = Path(pending["documents"]) / "model-cases.diff"
            saved = diff.read_bytes()
            diff.write_bytes(b"stale")
            with self.assertRaises(ValueError):
                dispatch(root, confirm=pending["revision"])
            diff.write_bytes(saved)
            with self.assertRaises(ValueError):
                require_model_approval(spec)
            with self.assertRaises(ValueError):
                dispatch(root, confirm=first["revision"])
            with patch("verilog_generator.dispatch.approve_revision", side_effect=ValueError("declined")) as decision:
                with self.assertRaisesRegex(ValueError, "declined"):
                    dispatch(root, confirm=pending["revision"])
                self.assertIn("additional_example", decision.call_args.args[2].read_text(encoding="utf8"))
            self.assertEqual(anchor.read_bytes(), frozen)
            self.assertFalse((root / "model.py").exists())

    def test_new_design_requires_scope_answers_even_when_a_spec_appears(self):
        sample = Path(__file__).resolve().parents[2] / "skills/readable-verilog-spec/references/capture-spec.json"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            selection = dispatch(root, goal="设计采样寄存器", dsh_session="scope-test")
            path = Path(selection["path"])
            misplaced = root / "spec.json"
            misplaced.write_bytes(sample.read_bytes())
            with self.assertRaisesRegex(ValueError, "docs/spec/spec.json"):
                dispatch(root)
            misplaced.rename(path)
            for flags in ({}, {"confirm": "unreviewed"}):
                self.assertEqual(dispatch(root, **flags)["status"], "select_spec_questions")
            with self.assertRaisesRegex(ValueError, "尚未登记"):
                dispatch(root, spec_answered=True)
            # Old installations have the last stage but no pending flag in their task snapshot.
            snapshot = root / "reports/workflow/task.json"
            task = json.loads(snapshot.read_bytes())
            del task["scope_questions_pending"]
            snapshot.write_text(json.dumps(task))
            self.assertEqual(dispatch(root)["status"], "select_spec_questions")
            command = selection["next_action"]["argv_if_scope_known"]
            result = json.loads(subprocess.run(command, capture_output=True).stdout)
            self.assertEqual(result["status"], "await_spec_answers")
            self.assertEqual(len(result["spec_questions"][0]["options"]), 1)
            self.assertEqual(result["next_action"]["tool"], "verilog_confirm_spec")
            with self.assertRaisesRegex(ValueError, "缺少本次用户确认"):
                dispatch(root, spec_answered=True)
            self.assertEqual(path.read_bytes(), sample.read_bytes())
            self.assertFalse((root / "reports/workflow/state.json").exists())

    def test_spec_choice_cli_batched_on_first_dispatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = [sys.executable, "-m", "verilog_generator", "dispatch", "--work-dir", tmp, "--brief",
                    "--goal", "设计 AXI 总线矩阵", "--dsh-session", "axi-choices"]
            def run(*args):
                proc = subprocess.run([*base, *args], capture_output=True, text=True)
                self.assertEqual(proc.returncode, 1, proc.stderr)
                return json.loads(proc.stdout)
            args = ["--spec-question", "在途策略？", "单笔按序", "多笔跨 ID 乱序", "--spec-input", "外部 IP 在哪？"]
            first = run(*args)
            self.assertEqual(first["status"], "await_scope_confirmation")
            self.assertIn("多笔跨 ID 乱序", first["next_action"]["question"])
            state = Path(tmp) / "reports/workflow/task.json"
            task = json.loads(state.read_bytes())
            self.assertEqual(task["spec_questions"][1], "外部 IP 在哪？")
            self.assertEqual(run()["next_action"], first["next_action"])
            run(*args, "--spec-question", "仲裁策略？", "轮询", "固定优先级")
            self.assertNotEqual(task["question_challenge"], json.loads(state.read_bytes())["question_challenge"])
            bad = subprocess.run([*base, "--spec-question", "在途策略？"], capture_output=True, text=True)
            self.assertEqual(bad.returncode, 2)
            self.assertIn("--spec-input", bad.stderr)
    def test_dsh_scope_answers_are_bound_to_the_batch_and_session(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pending = dispatch(root, goal="设计 UART", spec_questions=["帧格式为 8N1 吗？"], dsh_session="session-a")
            from verilog_generator.__main__ import compact_report
            brief = compact_report(pending, "report.json", brief=True)
            self.assertNotIn("after_user_reply", brief["next_action"])
            self.assertIn("after_user_reply", pending["next_action"])
            self.assertIn("8N1", brief["next_action"]["question"])
            create_draft(["uart"], Path(pending["path"]))
            self.assertEqual(pending["next_action"]["tool"], "verilog_confirm_spec")
            with self.assertRaisesRegex(ValueError, "缺少本次用户确认"):
                dispatch(root, spec_answered=True)
            challenge = pending["task"]["question_challenge"]
            receipt = root / "reports/workflow" / f"spec-approval-{challenge}.json"
            for session, approved in (("session-b", True), ("session-a", False), ("session-a", True)):
                receipt.write_text(json.dumps({"session": session, "revision": None, "approved": approved,
                                               "challenge": challenge, "call_id": "fixture-answer"}))
                if approved and session == "session-a":
                    self.assertEqual(dispatch(root, spec_answered=True)["next_action"]["kind"], "edit_spec")
                else:
                    with self.assertRaisesRegex(ValueError, "不匹配"):
                        dispatch(root, spec_answered=True)
    def test_parameterized_draft_is_incomplete_and_never_overwrites(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "spec.json")
            create_draft(["sender", "receiver"], path)
            draft = json.loads(path.read_text())
            self.assertEqual([m["name"] for m in draft["modules"]], ["sender", "receiver"])
            self.assertIn("event", draft["modules"][1]["ports"][0])
            with self.assertRaises(ValueError):
                load_spec(path)
            with self.assertRaises(FileExistsError):
                create_draft(["replacement"], path)

    def test_style_question_and_project_scope(self):
        from verilog_generator.orchestration import STYLE_QUESTION
        for choice in ("compact", "relaxed"):
            with self.subTest(style=choice), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                batch = dispatch(root, goal="设计接收器", spec_questions=["输入约束？"])
                self.assertEqual(batch["spec_questions"].count(STYLE_QUESTION), 1)
                self.assertEqual(batch["spec_questions"][0], "输入约束？")
                self.assertEqual(dispatch(root)["spec_questions"], batch["spec_questions"])
                self.assertIn("紧凑版（默认）", batch["next_action"]["question"])
                path = Path(batch["path"])
                create_draft(["receiver"], path)
                original = path.read_bytes()
                args = batch["next_action"]["after_user_reply"]["resume_after_work"]
                if choice == "relaxed":
                    args += ["--style", choice]
                result = json.loads(subprocess.run(args, capture_output=True).stdout)
                self.assertEqual(result["code_style"], choice)
                self.assertEqual(dispatch(root)["task"]["code_style"], choice)
                self.assertEqual(path.read_bytes(), original)
                changed = dispatch(root, spec_questions=["再确认一下？"])
                self.assertNotIn(STYLE_QUESTION, changed["spec_questions"])
                self.assertEqual(changed["code_style"], choice)

    def test_native_style_answer_is_bound_to_approved_batch(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            first = dispatch(root, goal="测试", spec_questions=["数据速率？"], dsh_session="test")
            create_draft(["receiver"], Path(first["path"]))
            challenge = first["task"]["question_challenge"]
            receipt = root / "reports/workflow" / f"spec-approval-{challenge}.json"
            answer = {"id": "spec_2", "selected": [first["spec_questions"][1]["options"][1]]}
            receipt.write_text(json.dumps({"session":"test", "challenge":challenge, "revision":None,
                                           "approved":True, "call_id":"local-test", "answers":[answer]}))
            self.assertEqual(dispatch(root, spec_answered=True)["code_style"], "relaxed")

    def test_comment_language_is_project_wide_and_resumes_from_spec(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = dispatch(root, goal="交付并验证两级流水")
            self.assertEqual(first["comment_language"], "Chinese")
            self.assertEqual(first["next_action"]["kind"], "select_spec_questions")
            p = Path(first["path"])
            known = first["next_action"]["argv_if_scope_known"]
            pending = json.loads(subprocess.run(known, capture_output=True).stdout)
            self.assertEqual(pending["status"], "await_scope_confirmation")
            create_draft(["tx", "rx"], p, "fpga", "日本語")
            dispatch(root, spec_answered=True)
            doc = json.loads(p.read_text(encoding="utf8"))
            self.assertTrue(all("comment_language" not in m for m in doc["modules"]))
            for m in doc["modules"]:
                m["ports"] = [{"name": "x", "direction": "input"}]
            for raw, expected in [("日本語", "日本語"), ("english", "English"), ("中文", "Chinese")]:
                doc["comment_language"] = raw
                p.write_text(json.dumps(doc), encoding="utf8")
                self.assertEqual(dispatch(root)["comment_language"], expected)
                for module, _ in load_spec(p, check_contract=False).values():
                    self.assertEqual(module["comment_language"], expected)
            del doc["comment_language"]
            p.write_text(json.dumps(doc), encoding="utf8")
            self.assertEqual(dispatch(root)["comment_language"], "Chinese")
            doc["modules"][0]["comment_language"] = "English"
            p.write_text(json.dumps(doc), encoding="utf8")
            with self.assertRaisesRegex(ValueError, "工程顶层"):
                load_spec(p, check_contract=False)

    def test_first_action_replays_into_path_specific_draft_feedback(self):
        from verilog_generator.__main__ import compact_report

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            selection = dispatch(root, goal="交付带自检的 I²S 发送器", protocols=["IIS"])
            self.assertEqual(selection["next_action"]["kind"], "select_spec_questions")
            questions = ["每声道采样位宽和时隙位宽分别是多少？", "上游来不及提供新样本时，发送零还是重复上一帧？"]
            first = dispatch(root, spec_questions=questions)
            self.assertEqual(first["status"], "await_scope_confirmation")
            action = first["next_action"]
            for question in questions:
                self.assertIn(question, action["question"])
            self.assertEqual(action["kind"], "ask_user")
            self.assertTrue(action["wait_for_user_reply"])
            self.assertNotIn("argv_template", action)
            self.assertEqual(dispatch(root)["next_action"], action)
            self.assertFalse(Path(first["path"]).exists())
            action = action["after_user_reply"]
            self.assertEqual(action["kind"], "prepare_spec")
            self.assertEqual(action["required_entries"], ["../readable-verilog-spec/SKILL.md",
                                                        "../readable-verilog-workspace/SKILL.md",
                                                        "../readable-verilog-bus/SKILL.md"])
            self.assertEqual([row["name"] for row in action["fields"]], ["module"])
            values = {"<module>": "i2s_tx"}
            argv = [values.get(arg, arg) for arg in action["argv_template"]]
            subprocess.run(argv, cwd=root, capture_output=True, check=True)
            self.assertEqual(json.loads(Path(first["path"]).read_bytes())["implementation_target"], {})
            pending = dispatch(root)
            self.assertEqual(pending["status"], "await_spec_answers")
            self.assertIn(questions[1], pending["next_action"]["question"])
            with self.assertRaisesRegex(ValueError, "答复"):
                dispatch(root, confirm="outstanding")
            second = dispatch(root, spec_answered=True)
            self.assertEqual(second["next_action"]["kind"], "edit_spec")
            issues = {p: row["owner"] for row in second["draft_issues"] for p in row["paths"]}
            self.assertEqual(issues["ports[0].width"], "user_if_unresolved")
            self.assertEqual(issues["model_cases[0].checks[0].outputs"], "spec")
            self.assertIn("stages", compact_report(selection, "first.json")["plan"])
            brief = compact_report(first, "first.json", brief=True)
            self.assertEqual(brief["current_order"], 2)
            self.assertEqual(brief["stage_progress"]["todos"][1]["status"], "in_progress")
            self.assertTrue(all("skill" in row and "role" in row for row in brief["active_skills"]))
            self.assertTrue(brief["next_action"]["wait_for_user_reply"])
            prepared = brief["next_action"]["after_user_reply"]
            self.assertEqual(prepared["argv_template"], action["argv_template"])
            self.assertNotIn("--brief", action["argv_template"])
            resume = second["next_action"]["resume_after_work"]
            self.assertEqual(resume[-2:], ["--work-dir", str(root.resolve())])
            self.assertEqual(prepared["resume_after_work"], [*resume, "--spec-answered", "--brief"])
            self.assertNotIn("stages", compact_report(second, "second.json")["plan"])
            self.assertIn("stages", second["plan"])

    @unittest.skipUnless(shutil.which("wavedrom"), "需要 WaveDrom CLI")
    @patch("verilog_generator.dispatch.approve_revision", return_value=None)
    def test_golden_rechecks_file_inputs_and_preserves_history(self, approved):
        example = Path(__file__).resolve().parents[2] / "skills/readable-verilog-spec/references/capture-spec.json"
        for declared in (True, False):
            with self.subTest(declared=declared), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                doc = json.loads(example.read_bytes())
                if declared:
                    doc["model_dependencies"] = ["offset.txt"]
                (root / "spec.json").write_text(json.dumps(doc))
                model = root / "model.py"
                model.write_text("import json,sys\nfrom pathlib import Path\n"
                                 "delta=int(Path('offset.txt').read_text()); q=0; trace=[]\n"
                                 "for row in json.load(sys.stdin)['case']['inputs']:\n"
                                 " if row['reset']: q=0\n elif row['en']: q=row['d']\n"
                                 " trace.append({'q': q+delta})\nprint(json.dumps(trace))")
                dep = root / "offset.txt"
                dep.write_text("0")
                pending = dispatch(root)
                ready = dispatch(root, confirm=pending["revision"])
                self.assertEqual(ready["status"], "await_precision_choice")
                ready = dispatch(root, precision_search=("no", ready["token"]))
                golden = Path(ready["golden"])
                baseline = golden.read_bytes()
                if declared:
                    with patch("verilog_generator.dispatch.run_model", side_effect=AssertionError("unexpected rerun")):
                        self.assertEqual(dispatch(root)["golden"], str(golden))
                dep.write_text("00")
                same_behavior = dispatch(root)
                self.assertEqual(same_behavior["status"], "write_rtl")
                if declared:
                    self.assertNotEqual(same_behavior["golden"], str(golden))
                self.assertTrue(golden.is_file())
                dep.write_text("1")
                failure = dispatch(root)
                self.assertEqual(failure["status"], "repair_model")
                self.assertEqual(failure["evidence"]["cycle"], 0)
                self.assertEqual(golden.read_bytes(), baseline)
                if declared:
                    dep.unlink()
                    self.assertIn("offset.txt", dispatch(root)["problem"])

    def test_objective_resume_and_host_goal_handoff(self):
        objective = "交付可回环验证的 SPI 接收器和自检仿真"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = dispatch(root, goal=objective, design_only=True, protocols=["SPI"],
                             host_observation={"goal": None})
            self.assertEqual(first["host_goal"], {"action": "create_goal", "objective": objective})
            self.assertEqual(first["plan"]["terminal_status"], "design_verified")
            self.assertEqual(first["plan"]["stages"][-1]["skill"], "readable-verilog-verify")
            self.assertEqual([stage["order"] for stage in first["plan"]["stages"]], list(range(1, 8)))
            self.assertEqual(first["plan"]["current_order"], 2)
            stored = root / "reports/workflow/task.json"
            initial = stored.read_bytes()
            for host in [{"status": "active", "threadId": "case"}, {"phase": "active", "id": "goal", "revision": 2}]:
                with self.subTest(host=host):
                    result = dispatch(root, host_observation={"goal": dict(host, objective=objective)})
                    self.assertEqual(result["task"], first["task"])
                    self.assertEqual(result["host_goal"]["action"], "continue")
                    self.assertEqual(result["bus_contracts"]["selected"], ["SPI"])
            for host, status in [({"objective": "另一个任务", "status": "active"}, "resolve_goal_conflict"),
                                 ({"objective": objective, "phase": "paused"}, "await_user_resume")]:
                result = dispatch(root, host_observation={"goal": host})
                self.assertEqual(result["status"], status)
                self.assertEqual(result["next_skill"], "readable-verilog-generator")
                self.assertEqual(stored.read_bytes(), initial)
            self.assertEqual(dispatch(root, design_only=False)["plan"]["terminal_status"], "complete")

    def test_host_goal_utf8_pipe_matches_unicode_objective(self):
        objective = "交付带自检的接收器"
        raw = json.dumps({"goal": {"objective": objective, "status": "active"}}, ensure_ascii=False)
        with tempfile.TemporaryDirectory() as tmp:
            run = subprocess.run([sys.executable, "-B", "-m", "verilog_generator", "dispatch", "--work-dir", tmp,
                                  "--goal", objective, "--host-goal-file", "-"],
                                 input=raw.encode("utf-8"), capture_output=True,
                                 env=dict(os.environ, PYTHONIOENCODING="cp1252"))
            self.assertEqual(run.returncode, 1, run.stderr)
            self.assertEqual(json.loads(run.stdout)["host_goal"]["action"], "continue")

    def test_collaboration_returns_owned_artifacts_to_the_lead(self):
        from verilog_generator.dispatch import assign_skills
        first = assign_skills({"status": "draft", "next_skill": "readable-verilog-spec"})
        self.assertNotIn("readable-verilog-model", [row["skill"] for row in first["active_skills"]])
        result = assign_skills({"status": "write_rtl", "next_skill": "readable-verilog-rtl-implement",
                                "implementation_target": {"kind": "fpga"}, "bus_contracts": {"selected": ["SPI"]}})
        main = Path(__file__).resolve().parents[2] / "skills/readable-verilog-generator"
        lead, *support = result["active_skills"]
        self.assertEqual({s["skill"] for s in support}, {"readable-verilog-workspace", "readable-verilog-verify",
                                                        "readable-verilog-fpga", "readable-verilog-bus",
                                                        "readable-verilog-fsm", "readable-verilog-always",
                                                        "readable-verilog-compact", "readable-verilog-pipeline",
                                                        "readable-verilog-classify", "readable-verilog-generate-block",
                                                        "readable-verilog-function", "readable-verilog-task"})
        for row in support:
            self.assertTrue((main / row["entry"]).is_file())
            self.assertTrue(row["when"] and row["task"])
            self.assertEqual(row["handoff_to"], lead["skill"])

    def test_external_tools_require_their_own_locations(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            goal = "设计一个 SPI 控制器"
            path = Path(dispatch(root, goal=goal, spec_questions=[["是否使用 DC？", "使用 DC"]])["path"])
            create_draft(["spi"], path, "asic", simulator="iverilog", synthesis_tool="Design Compiler (DC)")
            action = dispatch(root, spec_answered=True)["next_action"]
            self.assertEqual(action["kind"], "ask_user")
            self.assertEqual([f["name"] for f in action["fields"]], ["implementation_target.tool_path"])
            self.assertIn("Design Compiler (DC)", action["question"])
            doc = json.loads(path.read_bytes())
            target = doc["implementation_target"]
            target["simulator"] = "Vivado XSim"
            path.write_text(json.dumps(doc))
            fields = dispatch(root)["next_action"]["fields"]
            self.assertEqual([f["name"] for f in fields], ["implementation_target.simulator_path",
                                                         "implementation_target.tool_path"])
            target["tool_path"] = "/eda/synopsys/bin/dc_shell"
            path.write_text(json.dumps(doc))
            action = dispatch(root)["next_action"]
            self.assertEqual([f["name"] for f in action["fields"]], ["implementation_target.simulator_path"])
            target.update(simulator="其他", simulator_path=r"D:\Vendor Tools\bin")
            path.write_text(json.dumps(doc))
            self.assertEqual(dispatch(root)["next_action"]["fields"][0]["name"], "implementation_target.simulator")
            target["simulator"] = "VCS"
            path.write_text(json.dumps(doc))
            self.assertEqual(dispatch(root)["next_action"]["kind"], "edit_spec")

    def test_simulation_only_skips_synthesis_questions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            draft = dispatch(root, goal="只做功能仿真，按现有激励观察输出",
                             spec_questions=["复位释放后第一个上升沿应观察到哪个计数值？"])
            self.assertIn("只做功能仿真", draft["question"])
            self.assertNotIn("综合", draft["question"])
            self.assertTrue(draft["next_action"]["wait_for_user_reply"])
            self.assertEqual([row["name"] for row in draft["next_action"]["after_user_reply"]["fields"]], ["module"])
            path = Path(draft["path"])
            create_draft(["counter"], path, target="simulation", simulator="iverilog")
            resumed = dispatch(root, spec_answered=True)
            self.assertEqual(resumed["implementation_target"], {"kind": "simulation", "simulator": "iverilog"})
            self.assertNotIn("tool_fields", resumed)
            self.assertEqual(resumed["next_action"]["kind"], "edit_spec")

    def test_writing_actions_require_compact_before_work(self):
        from verilog_generator.dispatch import assign_skills
        from verilog_generator.orchestration import next_action
        from verilog_generator.__main__ import compact_report

        for lead, status in (("rtl-implement", "write_rtl"), ("edit", "repair_interface"),
                             ("verify", "write_testbench"), ("format", "inspect_format")):
            result = assign_skills({"next_skill": f"readable-verilog-{lead}", "status": status})
            result["next_action"] = next_action(result, {})
            result["passed"] = False
            action = compact_report(result, "report.json", brief=True)["next_action"]
            if lead == "format":
                self.assertNotIn("required_entries", action)
                self.assertEqual(action["required_if_creating_or_moving_files"], ["../readable-verilog-workspace/SKILL.md"])
            else:
                self.assertEqual(action["required_entries"], [f"../readable-verilog-{lead}/SKILL.md",
                                                              *(["../readable-verilog-pipeline/SKILL.md"] if lead == "rtl-implement" else []),
                                                              "../readable-verilog-compact/SKILL.md",
                                                              *(["../readable-verilog-classify/SKILL.md"] if lead in ("rtl-implement", "edit", "verify") else []),
                                                              "../readable-verilog-workspace/SKILL.md"])
        for target in ("fpga", "asic", "simulation"):
            result = assign_skills({"next_skill": "readable-verilog-rtl-implement", "status": "write_rtl",
                                    "implementation_target": {"kind": target}})
            entries = next_action(result, {})["required_entries"]
            self.assertEqual("../readable-verilog-pipeline/SKILL.md" in entries, target != "simulation")

    def test_target_discussion_and_parallel_fpga_bus_routing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = dispatch(root, protocols=["SPI"])
            self.assertNotIn("choices", first)
            self.assertIn("交付", first["question"])
            path = Path(first["path"])
            create_draft(["tx", "rx"], path, "fpga")
            doc = json.loads(path.read_text())
            self.assertFalse(any("implementation_target" in m for m in doc["modules"]))
            for m in doc["modules"]:
                m["ports"] = [{"name": "x", "direction": "input"}]
            for kind in ["fpga", "asic", "simulation"]:
                with self.subTest(kind=kind):
                    doc["implementation_target"] = {"kind": kind}
                    if kind == "fpga":
                        doc["implementation_target"].update(family="Artix-7")
                    path.write_text(json.dumps(doc))
                    result = dispatch(root, protocols=["SPI"])
                    self.assertEqual(result["implementation_target"], doc["implementation_target"])
                    active = [s["skill"] for s in result["active_skills"]]
                    self.assertIn("readable-verilog-bus", active)
                    self.assertEqual("readable-verilog-fpga" in active, kind == "fpga")
                    for module, _ in load_spec(path, check_contract=False).values():
                        self.assertEqual(module["implementation_target"], doc["implementation_target"])
            for target in [{}, {"kind": "unknown"}, "fpga"]:
                doc["implementation_target"] = target
                path.write_text(json.dumps(doc))
                self.assertEqual(dispatch(root, confirm="old")["status"], "draft")
                self.assertFalse((root / "reports/workflow/state.json").exists())

    @unittest.skipUnless(shutil.which("wavedrom"), "完整规格验收需要 WaveDrom CLI")
    @patch("verilog_generator.dispatch.approve_revision", return_value=None)
    def test_revision_model_retry_and_rtl_trace(self, approved):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            spec, model = root / "spec.json", root / "model.py"
            rtl, tb = root / "toggle.v", root / "witness.v"
            doc = {"name": "toggle", "description": "Invert a bit", "parameters": [],
                   "clock_reset": "Combinational; no clock or reset",
                   "ports": [{"name": name, "direction": direction, "width": 1, "kind": "data",
                              "domain": "comb", "event": "level", "active": "data", "role": role,
                              "condition": "observe after settling"}
                             for name, direction, role in [("a","input","source"), ("y","output","inverted value")]],
                   "implementation": [{"block": "inverter", "kind": "combinational", "inputs": ["a"],
                                       "behavior": "bitwise invert a", "drives": ["y"]}],
                   "cycle_behavior": "invert the sampled input",
                   "timing_diagrams": [{"id": "toggle", "feature": "inversion", "initial_state": "stateless",
                                        "input_condition": "drive zero then one", "effect": "output one then zero",
                                        "model_case": "switch", "samples": [{"a": 0, "y": 1}, {"a": 1, "y": 0}]}],
                   "model_cases": [{"id": "switch", "inputs": [{"a": 0}, {"a": 1}],
                                    "checks": [{"cycle": 0, "outputs": {"y": 1}}]}]}
            self.assertEqual(dispatch(root)["status"], "await_scope_confirmation")
            spec.write_text(json.dumps(doc))
            for field in ("domain", "event", "active", "condition"):
                missing = doc["ports"][0].pop(field)
                spec.write_text(json.dumps(doc))
                self.assertEqual(dispatch(root)["status"], "draft")
                doc["ports"][0][field] = missing
            for field in ("implementation", "timing_diagrams"):
                missing = doc.pop(field)
                spec.write_text(json.dumps(doc))
                self.assertEqual(dispatch(root)["status"], "draft")
                doc[field] = missing
            spec.write_text(json.dumps(doc))
            with patch("shutil.which", return_value=None):
                self.assertEqual(dispatch(root)["status"], "render_waveform")
            pending = dispatch(root)
            self.assertEqual(pending["status"], "await_confirmation")
            ask = pending["next_action"]
            self.assertEqual(ask["kind"], "ask_user")
            markdown = Path(pending["documents"]) / "toggle/toggle_spec.md"
            self.assertEqual(ask["spec_files"], [str(markdown)])
            self.assertIn("[toggle_spec.md]", ask["question"])
            self.assertIn("## 模块概述", markdown.read_text(encoding="utf8"))
            shown = markdown.read_bytes()
            markdown.write_bytes(shown + b"\nChanged after presentation\n")
            with self.assertRaisesRegex(ValueError, "正文与上次展示"):
                dispatch(root, confirm=pending["revision"])
            markdown.write_bytes(shown)
            self.assertTrue(ask["wait_for_user_reply"])
            for options in ([], ["--brief"]):
                waiting = subprocess.run([sys.executable, "-m", "verilog_generator", "dispatch", "--work-dir", str(root), *options],
                                         capture_output=True, text=True)
                self.assertEqual(waiting.returncode, 1, waiting.stderr)
                blocked = json.loads(waiting.stdout)
                self.assertEqual(blocked["status"], "await_confirmation")
                self.assertTrue(blocked["next_action"]["wait_for_user_reply"])
                self.assertEqual(blocked["next_action"]["spec_files"], [str(markdown)])
                if options:
                    self.assertEqual(blocked["current_stage"], "spec")
                    self.assertTrue(blocked["stage_done_when"])
                    self.assertNotIn("interface_review", blocked)
                    self.assertEqual(json.loads(Path(blocked["report_path"]).read_bytes())["interface_review"],
                                     pending["interface_review"])
                self.assertNotIn("golden", blocked)
            self.assertIn("| 事项 | 本次约定或待选方案 | 验收示例 |", ask["question"])
            self.assertIn("原样展示", ask["instruction"])
            self.assertEqual(blocked["next_action"]["question"], ask["question"])
            self.assertIn("明确确认本版", ask["question"])
            self.assertEqual(ask["argv_after_approval"][-2:], ["--confirm", pending["revision"]])
            self.assertEqual(pending["comment_language"], "Chinese")
            self.assertEqual(pending["interface_review"][0]["module"], "toggle")
            self.assertEqual([(p["name"], p["direction"], p["default_bits"]) for p in pending["interface_review"][0]["ports"]],
                             [("a", "input", 1), ("y", "output", 1)])
            self.assertEqual([s["skill"] for s in pending["active_skills"]], ["readable-verilog-spec"])
            self.assertEqual(pending["active_skills"][0]["role"], "lead")
            wave = Path(pending["documents"]) / "toggle/waveforms/toggle.json"
            self.assertEqual(json.loads(wave.read_text())["signal"][0]["wave"], "01")
            self.assertEqual(dispatch(root, confirm=pending["revision"])["status"], "write_model")
            model.write_text('print(\'{"spec_question":"Which input polarity is active?"}\')')
            self.assertEqual(dispatch(root)["status"], "revise")
            self.assertEqual(dispatch(root, confirm=pending["revision"])["status"], "revise")
            doc["constraints"] = "Active-high input, negative logic output"
            spec.write_text(json.dumps(doc))
            pending = dispatch(root)
            with self.assertRaises(ValueError):
                dispatch(root, confirm="outdated")
            model.write_text('print(\'[{"y":0},{"y":0}]\')')
            failed = dispatch(root, confirm=pending["revision"])
            self.assertEqual(failed["status"], "repair_model")
            self.assertEqual(failed["evidence"]["cycle"], 0)
            self.assertFalse(list((root / ".readable-verilog").glob("golden-*")))
            model.write_text('import sys,json\nc=json.load(sys.stdin)["case"]\n'
                             'assert "checks" not in c\nprint(json.dumps([{"y":1-x["a"]} for x in c["inputs"]]))')
            choice = dispatch(root)
            self.assertEqual(choice["status"], "await_precision_choice")
            frozen = dispatch(root, precision_search=("no", choice["token"]))
            self.assertEqual(frozen["status"], "write_rtl")
            cli = subprocess.run([sys.executable, "-m", "verilog_generator", "dispatch", "--work-dir", str(root),
                                  "--brief"], capture_output=True, text=True)
            self.assertEqual(cli.returncode, 1, cli.stderr)
            writing = json.loads(cli.stdout)["next_action"]
            self.assertEqual(writing["kind"], "write_rtl")
            self.assertIn("英中头", writing["instruction"])
            self.assertEqual(writing["required_entries"], ["../readable-verilog-rtl-implement/SKILL.md",
                                                          "../readable-verilog-pipeline/SKILL.md",
                                                          "../readable-verilog-compact/SKILL.md",
                                                          "../readable-verilog-classify/SKILL.md",
                                                          "../readable-verilog-workspace/SKILL.md"])
            self.assertEqual(len(json.loads(Path(frozen["golden"]).read_text())["trace"]), 2)
            frozen_path = Path(frozen["golden"])
            frozen_path.write_text("[]")
            self.assertEqual(dispatch(root)["status"], "write_rtl")
            self.assertEqual(len(json.loads(frozen_path.read_text())["trace"]), 2)
            model.write_text(model.read_text() + "\n# equivalent implementation revision\n")
            self.assertNotEqual(dispatch(root)["golden"], frozen["golden"])
            header = (Path(__file__).resolve().parents[1]/"checks/module_header.txt").read_text(encoding="utf8")
            header = header.replace("UNIT", "toggle").replace("PURPOSE_EN", "Invert the input.").replace("PURPOSE_ZH", "输入取反。")
            def write_rtl(body):
                rtl.write_text(header + body, encoding="utf8")

            rtl.write_text("module toggle(input a,output y);\n// Invert input.\nassign y=~a;endmodule")
            preview = dispatch(root, sources=[rtl])
            self.assertEqual(preview["status"], "document_blocks")
            self.assertIn("header.missing", {f["rule"] for f in preview["missing_comments"]})
            self.assertEqual(preview["next_skill"], "readable-verilog-edit")
            ports = dispatch(root, sources=[rtl], keep_layout="Preserve public declaration order")
            self.assertEqual(ports["status"], "document_blocks")
            self.assertIn("header.missing", [f["rule"] for f in ports["missing_comments"]])
            self.assertEqual([f["rule"] for f in ports["missing_comments"] if f["rule"].startswith("port.")],
                             ["port.missing_region", "port.missing_comment", "port.missing_comment"])
            write_rtl("\nmodule toggle(\ninput a, // Input value.\noutput reg y // Result.\n); reg [7:0] t; integer i;\n"
                           "// Reduce all lanes in one cycle.\nalways @* begin t=0; "
                           "for(i=0;i<8;i=i+1)t=t+a; y=t[0]; end endmodule")
            format_file(rtl, write=True)
            timing = dispatch(root, sources=[rtl])
            self.assertEqual(timing["status"], "repair_comb_path")
            self.assertIn("../readable-verilog-pipeline/SKILL.md", timing["next_action"]["required_entries"])
            self.assertEqual(timing["next_action"]["paths"][0]["rule"], "architecture.procedural_path")
            write_rtl("\nmodule toggle(\ninput a, // Input value.\noutput y // Result.\n);localparam C_MASK=1;\n// Apply the inversion mask.\nassign y=a^C_MASK;endmodule")
            format_file(rtl, write=True)
            naming = dispatch(root, sources=[rtl])
            self.assertEqual(naming["status"], "repair_interface")
            self.assertIn("C_MASK", naming["problem"])
            write_rtl("\nmodule toggle(\ninput a, // Input value.\noutput y // Result.\n);\n// Invert the input.\nassign y=~a;endmodule")
            self.assertEqual(dispatch(root, sources=[rtl])["status"], "document_blocks")
            format_file(rtl, write=True)
            correct = rtl.read_bytes()
            wrong = re.sub(rb"[ \t]+// Input value", b" // Input value", correct)
            self.assertNotEqual(correct, wrong)
            for layout_reason in (None, "Keep authored layout"):
                rtl.write_bytes(wrong)
                aligned = dispatch(root, sources=[rtl], keep_layout=layout_reason)
                self.assertEqual(aligned["status"], "write_testbench")
                self.assertEqual(rtl.read_bytes(), correct)
                self.assertIn(str(rtl.resolve()), aligned["aligned_files"])
            bench_step = dispatch(root, sources=[rtl])
            self.assertEqual(bench_step["status"], "write_testbench")
            handoff = bench_step["next_action"]
            self.assertEqual(Path(handoff["tb_file"]), root / "tb/tb_toggle.v")
            self.assertEqual(handoff["tb_top"], "tb_toggle")
            self.assertEqual(Path(handoff["tb_manual"]), root / "docs/tb/tb_toggle.v.md")
            self.assertEqual(handoff["resume_argv_template"][-8:],
                             ["--testbench", handoff["tb_file"], "--top", "tb_toggle",
                              "--pass-marker", "PASS", "--fail-marker", "FAIL"])
            custom = dispatch(root, sources=[rtl], top="user_witness", pass_marker="OK", fail_marker="BAD")
            self.assertEqual(custom["next_action"]["tb_top"], "user_witness")
            custom_args = custom["next_action"]["resume_argv_template"]
            self.assertEqual(custom_args[custom_args.index("--pass-marker")+1], "OK")
            self.assertEqual(custom_args[custom_args.index("--fail-marker")+1], "BAD")
            self.assertEqual((handoff["dut"], handoff["output_ports"]), ("toggle", ["y"]))
            self.assertEqual([json.loads(Path(p).read_bytes()) for p in handoff["case_files"]], doc["model_cases"])
            write_rtl("\nmodule toggle(\ninput a, // Sample clock.\noutput reg y // Sampled value.\n);"
                      "\n// Hold the previous output.\nreg saved;"
                      "\n// Capture the previous output and clear the new value.\n"
                      "always @(posedge a) begin saved<=y;y<=0;end\nendmodule")
            format_file(rtl, write=True)
            advisory = dispatch(root, sources=[rtl])
            self.assertEqual(advisory["status"], "write_testbench")
            suggestion, = advisory["always_advice"]
            self.assertEqual(suggestion["rule"], "always.multiple_registers")
            for name in ("toggle.y", "toggle.saved"):
                self.assertIn(name, suggestion["message"])
            from verilog_generator.__main__ import compact_report
            brief = compact_report(advisory, "report.json", brief=True)
            self.assertEqual(brief["always_advice"], [suggestion])
            write_rtl("\nmodule toggle(\ninput a, // Input value.\noutput reg y // Result.\n);\nalways @* y=~a;\nendmodule\n")
            format_file(rtl, write=True)
            needs_comment = dispatch(root, sources=[rtl])
            self.assertEqual(needs_comment["status"], "document_always")
            self.assertIn("../readable-verilog-classify/SKILL.md", needs_comment["next_action"]["required_entries"])
            line = needs_comment["missing_comments"][0]["line"]
            self.assertIn("always", rtl.read_text(encoding="utf8").splitlines()[line-1])
            write_rtl("\nmodule toggle(\ninput a, // Input value.\noutput reg y // Result.\n);\n// Invert the input without storing it.\nalways @* y=~a;\nendmodule\n")
            format_file(rtl, write=True)
            self.assertEqual(dispatch(root, sources=[rtl])["status"], "write_testbench")
            write_rtl("\nmodule toggle(\ninput a, // Input value.\noutput [1:0] y // Result.\n);\n// Replicate the input.\nassign y={a,a};endmodule")
            format_file(rtl, write=True)
            self.assertEqual(dispatch(root, sources=[rtl])["status"], "repair_interface")
            write_rtl("\nmodule toggle(\ninput a, // Input value.\noutput y // Result.\n);\n// Invert the input.\nassign y=~a;endmodule")
            format_file(rtl, write=True)
            def write_bench(body):
                tb_header = header.replace("toggle", "witness").replace("Invert the input.", "Check the DUT output.").replace("输入取反。", "核对被测模块输出。")
                tb.write_text(tb_header + "\nmodule witness;\n" + body + "\nendmodule\n", encoding="utf8")
                format_file(tb, write=True)

            write_bench("// Exercise the missing instance.\nmissing_model u();")
            failure = dispatch(root, sources=[rtl], bench=[tb], top="witness")
            self.assertEqual(len(failure["simulation"]["stages"]), 1)
            self.assertEqual(failure["diagnosis"]["stage"], "elaboration")
            self.assertEqual(failure["status"], "diagnose_structure")
            write_bench(r'''// Emit an intentionally malformed trace.
initial begin
  $display("RVG_TRACE {\"case\":\"switch\",\"cycle\":0,\"outputs\":{\"y\":x}}"); $finish;
end''')
            malformed = dispatch(root, sources=[rtl], bench=[tb], top="witness")
            self.assertEqual(malformed["status"], "repair_trace")
            self.assertEqual(malformed["next_skill"], "readable-verilog-verify")
            self.assertIn('cycle=0 port=y', malformed["next_action"]["instruction"])
            write_bench('// Drive the input.\nreg a;\n// Observe the output.\nwire y;\n'
                          '// Connect the device.\ntoggle dut(a,y);\n// Count samples.\ninteger i;\n'
                          '// Drive and report two transactions.\ninitial begin '
                          'for(i=0;i<2;i=i+1) begin a=i; #1; '
                          '$display("RVG_TRACE {\\"case\\":\\"switch\\",\\"cycle\\":%0d,\\"outputs\\":{\\"y\\":%0d}}",i,y);'
                          'end $display("PASS"); $finish; end')
            # A plain design request must enter publication after the real TB passes.
            host = {"goal": {"status": "active", "objective": frozen["task"]["objective"]}}
            default = dispatch(root, sources=[rtl], bench=[tb], top="witness", host_observation=host)
            self.assertEqual(default["plan"]["terminal_status"], "complete")
            self.assertEqual(default["plan"]["stages"][1]["skill"], "readable-verilog-spec")
            self.assertEqual(default["plan"]["stages"][-1]["skill"], "readable-verilog-manual")
            self.assertEqual(default["next_skill"], "readable-verilog-manual")
            self.assertEqual(default["status"], "write_manuals")
            self.assertEqual(default["next_action"]["design_manual"]["document"], "docs/manual.md")
            inputs = default["next_action"]["design_manual"]["evidence"]
            self.assertIn(tb.name, [Path(path).name for path in inputs["testbenches"]])
            self.assertEqual(inputs["simulation"]["top"], "witness")
            self.assertEqual(inputs["simulation"]["functional_verdict"], "pass")
            self.assertFalse(inputs["issues"])
            self.assertTrue(default["next_action"]["design_manual"]["issues"])
            self.assertTrue(Path(default["next_action"]["verification_report"]).is_file())
            self.assertTrue(Path(default["next_action"]["spec_files"][0]).is_file())
            self.assertTrue(default["design_verified"])
            self.assertTrue(default["tb_comments"]["passed"])
            self.assertTrue(default["trace_matches"])
            self.assertEqual(default["simulation"]["self_check"], {"pass_seen": True, "fail_seen": False})
            original = tb.read_bytes()
            rtl.write_bytes(correct.replace(b"~a;", b"a;"))
            self.assertIn(b"= a;", rtl.read_bytes())
            for replacement in ("", "toggle dut(a, y);"):
                with self.subTest(disconnected=replacement):
                    write_bench("// Drive input.\nreg a;\n// Result.\nwire y;\n"
                                + ("// Connect the device.\n" + replacement + "\n" if replacement else "")
                                + '// Compute reference.\nwire ref_y = ~a;\n// Count samples.\ninteger i;\n'
                                  '// Print only the reference.\ninitial begin '
                                  'for(i=0;i<2;i=i+1) begin a=i; #1; '
                                  '$display("RVG_TRACE {\\"case\\":\\"switch\\",\\"cycle\\":%0d,\\"outputs\\":{\\"y\\":%0d}}",i,ref_y);'
                                  'end $display("PASS"); $finish; end')
                    rejected = dispatch(root, sources=[rtl], bench=[tb], top="witness", design_only=True)
                    self.assertEqual(rejected["status"], "repair_trace")
                    self.assertIn("DUT", rejected["problem"])
                    self.assertFalse(rejected["passed"])
            rtl.write_bytes(correct)
            tb.write_bytes(original)
            dispatch(root, design_only=False)
            for old, new, expected_status in (
                    (b"// Drive and report two transactions.", b"", "document_testbench"),
                    (b'$display("PASS");', b"", "repair_self_check"),
                    (b'$display("PASS");', b'$display("PASS still checking");', "repair_self_check"),
                    (b'$display("PASS");', b'$display("PASS");$display("FAIL: mismatch");', "repair_self_check"),
                    (b'$display("PASS");', b'$display("FAIL");$display("PASS");', "repair_self_check")):
                self.assertIn(old, original)
                tb.write_bytes(original.replace(old, new))
                refused = dispatch(root, sources=[rtl], bench=[tb], top="witness")
                self.assertEqual(refused["status"], expected_status)
                if expected_status == "document_testbench":
                    self.assertNotIn("simulation", refused)
                    self.assertIn("initial.missing_comment", [f["rule"] for f in refused["missing_comments"]])
                else:
                    self.assertTrue(refused["trace_matches"])
                    self.assertEqual(refused["simulation"]["functional_verdict"], "fail")
            tb.write_bytes(original)
            self.assertFalse(default["passed"])
            self.assertEqual(default["host_goal"]["action"], "continue")
            self.assertFalse((root / "reports/delivery.json").exists())
            design = dispatch(root, sources=[rtl], bench=[tb], top="witness", design_only=True)
            self.assertTrue(design["passed"])
            self.assertEqual(design["status"], "design_verified")
            self.assertFalse((root / "reports/delivery.json").exists())
            native = {"goal": {"id": "goal", "revision": 4, "objective": design["task"]["objective"], "phase": "active"}}
            resumed = dispatch(root, host_observation=native)
            self.assertEqual(resumed["status"], "design_verified")
            self.assertEqual(resumed["host_goal"]["action"], "update_goal_complete")
            self.assertEqual(resumed["host_goal"]["revision"], 4)
            delivery = dispatch(root, sources=[rtl], bench=[tb], top="witness", design_only=False, host_observation=native)
            self.assertEqual(delivery["host_goal"]["action"], "continue")
            self.assertEqual(delivery["status"], "write_manuals")
            self.assertIn("readable-verilog-workspace", [s["skill"] for s in delivery["active_skills"]])
            self.assertEqual(delivery["next_skill"], "readable-verilog-manual")
            self.assertTrue(delivery["design_verified"])
            self.assertFalse(delivery["passed"])
            # A checksum-valid report from before TB comment acceptance still needs a fresh run.
            from verilog_generator.models.golden import digest
            verification_path = root / "reports/verification.json"
            old_report = json.loads(verification_path.read_bytes())
            old_report.pop("tb_comments")
            verification_path.write_text(json.dumps(old_report), encoding="utf8")
            state_path = root / ".readable-verilog/state.json"
            old_state = json.loads(state_path.read_bytes())
            old_state["verification_sha256"] = digest(verification_path)
            state_path.write_text(json.dumps(old_state), encoding="utf8")
            renewed = dispatch(root, sources=[rtl], bench=[tb], top="witness")
            self.assertEqual(renewed["tb_comments"]["files"], {str(tb.resolve()): digest(tb)})
            with patch("verilog_generator.verification.simulate.verify", side_effect=AssertionError("repeated simulation")):
                again = dispatch(root, sources=[rtl], bench=[tb], top="witness")
            self.assertEqual(again["status"], "write_manuals")
            from verilog_generator.__main__ import compact_report
            from verilog_generator.verification.simulate import verify
            compact = compact_report(again, root / ".readable-verilog/last-run.json")
            self.assertNotIn("RVG_TRACE", json.dumps(compact))
            self.assertIn("RVG_TRACE", Path(compact["report_path"]).read_text())
            with patch("verilog_generator.verification.simulate.verify", wraps=verify) as runner:
                dispatch(root, sources=[rtl], bench=[tb], top="witness", includes=[root])
                runner.assert_called_once()
            write_rtl("\nmodule toggle(\ninput a, // Input value.\noutput y // Result.\n);\n// Forward the input.\nassign y=a;endmodule")
            format_file(rtl, write=True)
            result = dispatch(root, sources=[rtl], bench=[tb], top="witness")
            self.assertEqual(result["status"], "diagnose_mismatch")
            self.assertEqual(result["next_skill"], "readable-verilog-debug")
            self.assertEqual(result["diagnosis"]["signal"], "witness.dut.y")
            self.assertEqual(result["first_mismatch"]["index"], 0)
            # Changing target changes the spec revision and reopens confirmation.
            doc["implementation_target"] = {"kind": "fpga", "family": "Artix-7"}
            spec.write_text(json.dumps(doc))
            new_target = dispatch(root)
            self.assertEqual(new_target["status"], "await_confirmation")
            self.assertNotEqual(new_target["revision"], pending["revision"])
            self.assertIn("Artix-7", (Path(new_target["documents"]) / "toggle/toggle_spec.md").read_text(encoding="utf8"))
            self.assertEqual(dispatch(root, reopen="clarify sample edge")["status"], "revise")
            self.assertTrue(Path(frozen["golden"]).exists())
            self.assertFalse(dispatch(root, sources=[rtl], bench=[tb], top="witness")["passed"])
            rtl.write_bytes(correct)
            doc["implementation_target"].update(simulator="XSim", simulator_path="Z:/missing/xsim")
            spec.write_text(json.dumps(doc))
            pending = dispatch(root)
            external = dispatch(root, confirm=pending["revision"], sources=[rtl], bench=[tb], top="witness",
                                design_only=True, host_observation=native)
            external = dispatch(root, precision_search=("no", external["token"]), host_observation=native)
            self.assertFalse(external["passed"])
            self.assertNotIn("design_verified", external)
            self.assertNotEqual(external["host_goal"]["action"], "update_goal_complete")
            self.assertIn("XSim", external["next_action"]["instruction"])
