"""独立验证调度、用户确认、模型退回与真实 RTL 对拍。"""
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

    def test_comment_language_is_project_wide_and_resumes_from_spec(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = dispatch(root, goal="交付并验证两级流水")
            self.assertEqual(first["comment_language"], "Chinese")
            self.assertIn("English", first["question"])
            self.assertIn("自定义", first["question"])
            p = Path(first["path"])
            create_draft(["tx", "rx"], p, "fpga", "日本語")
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
            first = dispatch(root, goal="交付带自检的 I²S 发送器", protocols=["IIS"])
            action = first["next_action"]
            self.assertEqual(action["kind"], "prepare_spec")
            self.assertEqual(action["fields"][-1]["choices"], ["Chinese", "English", "custom"])
            values = {"<module>": "i2s_tx", "<target>": "fpga", "<comment_language>": "English"}
            argv = [values.get(arg, arg) for arg in action["argv_template"]]
            subprocess.run(argv, cwd=root, capture_output=True, check=True)
            second = dispatch(root)
            self.assertEqual(second["next_action"]["kind"], "edit_spec")
            issues = {p: row["owner"] for row in second["draft_issues"] for p in row["paths"]}
            self.assertEqual(issues["ports[0].width"], "user_if_unresolved")
            self.assertEqual(issues["model_cases[0].checks[0].outputs"], "spec")
            self.assertIn("stages", compact_report(first, "first.json")["plan"])
            self.assertNotIn("stages", compact_report(second, "second.json")["plan"])
            self.assertIn("stages", second["plan"])

    @unittest.skipUnless(shutil.which("wavedrom"), "需要 WaveDrom CLI")
    def test_golden_rechecks_file_inputs_and_preserves_history(self):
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
        result = assign_skills({"status": "write_rtl", "next_skill": "readable-verilog-generate",
                                "implementation_target": {"kind": "fpga"}, "bus_contracts": {"selected": ["SPI"]}})
        main = Path(__file__).resolve().parents[2] / "skills/readable-verilog-generator"
        lead, *support = result["active_skills"]
        self.assertEqual({s["skill"] for s in support}, {"readable-verilog-workspace", "readable-verilog-verify",
                                                        "readable-verilog-fpga", "readable-verilog-bus"})
        for row in support:
            self.assertTrue((main / row["entry"]).is_file())
            self.assertTrue(row["when"] and row["task"])
            self.assertEqual(row["handoff_to"], lead["skill"])

    def test_target_discussion_and_parallel_fpga_bus_routing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = dispatch(root, protocols=["SPI"])
            self.assertEqual(set(first["choices"]), {"fpga", "asic", "simulation"})
            self.assertIn("FPGA", first["question"])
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
    def test_revision_model_retry_and_rtl_trace(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            spec, model = root / "spec.json", root / "model.py"
            rtl, tb = root / "toggle.v", root / "witness.v"
            doc = {"implementation_target": {"kind": "asic"}, "name": "toggle", "description": "Invert a bit", "parameters": [],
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
            self.assertEqual(dispatch(root)["status"], "draft")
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
            self.assertIn("Chinese", pending["question"])
            self.assertEqual(pending["interface_review"][0]["module"], "toggle")
            self.assertEqual([(p["name"], p["direction"], p["default_bits"]) for p in pending["interface_review"][0]["ports"]],
                             [("a", "input", 1), ("y", "output", 1)])
            self.assertEqual([s["skill"] for s in pending["active_skills"]],
                             ["readable-verilog-spec", "readable-verilog-workspace", "readable-verilog-model"])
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
            frozen = dispatch(root)
            self.assertEqual(frozen["status"], "write_rtl")
            self.assertEqual(len(json.loads(Path(frozen["golden"]).read_text())["trace"]), 2)
            frozen_path = Path(frozen["golden"])
            frozen_path.write_text("[]")
            self.assertEqual(dispatch(root)["status"], "write_rtl")
            self.assertEqual(len(json.loads(frozen_path.read_text())["trace"]), 2)
            model.write_text(model.read_text() + "\n# equivalent implementation revision\n")
            self.assertNotEqual(dispatch(root)["golden"], frozen["golden"])
            rtl.write_text("module toggle(input a,output y);assign y=~a;endmodule")
            self.assertEqual(dispatch(root, sources=[rtl])["next_skill"], "readable-verilog-format")
            format_file(rtl, write=True)
            self.assertEqual(dispatch(root, sources=[rtl])["status"], "write_testbench")
            rtl.write_text("module toggle(input a,output [1:0] y);assign y={a,a};endmodule")
            format_file(rtl, write=True)
            self.assertEqual(dispatch(root, sources=[rtl])["status"], "repair_interface")
            rtl.write_text("module toggle(input a,output y);assign y=~a;endmodule")
            format_file(rtl, write=True)
            tb.write_text("module witness; missing_model u(); endmodule")
            failure = dispatch(root, sources=[rtl], bench=[tb], top="witness")
            self.assertEqual(len(failure["simulation"]["stages"]), 1)
            self.assertEqual(failure["diagnosis"]["stage"], "elaboration")
            self.assertEqual(failure["status"], "diagnose_structure")
            tb.write_text('module witness; reg a; wire y; toggle dut(a,y); integer i; initial begin '
                          'for(i=0;i<2;i=i+1) begin a=i; #1; '
                          '$display("RVG_TRACE {\\"case\\":\\"switch\\",\\"cycle\\":%0d,\\"outputs\\":{\\"y\\":%0d}}",i,y);'
                          'end $finish; end endmodule')
            # A plain design request must enter publication after the real TB passes.
            host = {"goal": {"status": "active", "objective": frozen["task"]["objective"]}}
            default = dispatch(root, sources=[rtl], bench=[tb], top="witness", host_observation=host)
            self.assertEqual(default["plan"]["terminal_status"], "complete")
            self.assertEqual(default["plan"]["stages"][1]["skill"], "readable-verilog-spec")
            self.assertEqual(default["plan"]["stages"][-1]["skill"], "readable-verilog-manual")
            self.assertEqual(default["next_skill"], "readable-verilog-manual")
            self.assertEqual(default["status"], "write_manuals")
            self.assertTrue(default["design_verified"])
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
            self.assertNotEqual(delivery["active_skills"][1]["task"], pending["active_skills"][1]["task"])
            self.assertEqual(delivery["next_skill"], "readable-verilog-manual")
            self.assertTrue(delivery["design_verified"])
            self.assertFalse(delivery["passed"])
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
            rtl.write_text("module toggle(input a,output y);assign y=a;endmodule")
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
