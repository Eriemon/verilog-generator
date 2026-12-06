"""Check task selection and as-built baselines through the public CLI."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from verilog_generator.dispatch import dispatch
from verilog_generator.existing_rtl import task_type


class ExistingRTL(unittest.TestCase):
    def test_intent_and_explicit_selection(self):
        for goal, expected in (("排查现有 SPI 的移位错误", "debug"), ("现有设计需要优化面积", "optimize"),
                               ("新写一个带 debug 输出的模块", "design"), ("帮我debug这个模块", "debug"),
                               ("给优先选择链分组打拍", "optimize"), ("Pipeline the existing reduction loop", "optimize"),
                               ("pipeline mismatch", "debug"), ("仿真失败", "debug")):
            self.assertEqual(task_type(None, goal, {}), expected)
        self.assertEqual(task_type("design", "调试接口", {}), "design")

    def test_existing_project_and_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "hdl" / "top.v"
            src.parent.mkdir()
            src.write_text("module top(input clk, d, output reg q);\nalways @(posedge clk) q <= d;\nendmodule\n")
            base = [sys.executable, "-m", "verilog_generator", "dispatch", "--brief", "--work-dir", tmp]

            def run(*args):
                result = subprocess.run([*base, *args], capture_output=True, text=True)
                self.assertEqual(result.returncode, 1, result.stderr)
                return json.loads(result.stdout)

            waiting = run("--goal", "debug the output delay")
            self.assertEqual(waiting["status"], "select_existing_sources")
            self.assertIn("--source", waiting["next_action"]["resume_argv_template"])
            debug = run("--source", str(src))
            self.assertEqual(debug["task_type"], "debug")
            action = debug["next_action"]
            original = Path(action["source_spec"])
            fact = json.loads(original.read_bytes())["modules"][0]
            self.assertEqual(fact["module"], "top")
            self.assertIn("output reg q", fact["interface"])
            self.assertEqual(fact["implementation"][0]["writes"], ["q"])
            self.assertIn("posedge clk", fact["implementation"][0]["event"])
            self.assertEqual([step["skill"].split("-")[-1] for step in action["steps"]], ["spec", "debug", "edit", "verify"])
            for stage in action["steps"]:
                self.assertIn("../readable-verilog-fpga/SKILL.md", stage["support"].values())
            src.write_text(src.read_text().replace("<= d", "<= ~d"))
            resumed = run()["next_action"]
            self.assertEqual(resumed["source_spec"], str(original))
            self.assertEqual(resumed["changed_sources"], [str(src)])
            optimized = run("--goal", "优化 top 的组合路径", "--source", str(src))
            self.assertEqual(optimized["task_type"], "optimize")
            steps = optimized["next_action"]["steps"]
            for stage in steps:
                self.assertIn("../readable-verilog-pipeline/SKILL.md", stage["support"].values())
                self.assertIn("../readable-verilog-fpga/SKILL.md", stage["support"].values())
            self.assertEqual([s["skill"].split("-")[-1] for s in steps], ["review", "edit", "verify"])
            self.assertIn("../readable-verilog-compact/SKILL.md", steps[1]["required_entries"])
            self.assertIn("../readable-verilog-workspace/SKILL.md", steps[1]["required_entries"])
            self.assertEqual(steps[0]["required_if_creating_or_moving_files"], ["../readable-verilog-workspace/SKILL.md"])
            self.assertFalse((root / "model").exists())
            self.assertTrue(src.exists())

    def test_syntax_error_is_debug_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "broken.v"
            src.write_text("module broken(input clk); always @(posedge clk) bad <= ; endmodule\n")
            result = dispatch(root, goal="排查编译错误", sources=[src])
            self.assertEqual(result["status"], "diagnose_existing_rtl")
            spec = json.loads(Path(result["next_action"]["source_spec"]).read_bytes())
            self.assertIn("error:", spec["parse_diagnostics"])
            self.assertFalse((root / "docs" / "spec" / "spec.json").exists())

    def test_included_header_remains_bound_to_original_baseline(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            header = root / "width.vh"
            header.write_text("`define WIDTH 8\n")
            src = root / "port.v"
            src.write_text('`include "width.vh"\nmodule port(input [`WIDTH-1:0] a); endmodule\n')
            first = dispatch(root, goal="优化端口译码", sources=[src], includes=[root])
            original = first["next_action"]["source_spec"]
            header.write_text("`define WIDTH 4\n")
            resumed = dispatch(root)["next_action"]
            self.assertEqual(resumed["source_spec"], original)
            self.assertEqual(resumed["changed_sources"], [str(header)])
