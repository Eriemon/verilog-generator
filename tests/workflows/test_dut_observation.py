"""Run the public workflow against independent, deliberately incorrect DUT/TB combinations."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from verilog_generator.dispatch import dispatch
from verilog_generator.formatting.render import format_file


ROOT = Path(__file__).resolve().parents[2]


@unittest.skipUnless(shutil.which("wavedrom"), "需要 WaveDrom CLI")
class DutObservation(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.spec = self.root / "spec.json"
        self.rtl, self.tb = self.root / "toggle.v", self.root / "witness.v"
        self.doc = {
            "schema": "readable-verilog-spec", "name": "toggle", "description": "Invert a bit",
            "clock_reset": "Combinational, no clock or reset", "cycle_behavior": "Observe after settling",
            "parameters": [{"name": "C_INVERT", "range": "0 or 1", "default": 1,
                            "meaning": "Invert when enabled", "affects": "output polarity"}],
            "ports": [{"name": pin, "direction": direction, "width": 1, "kind": "data", "domain": "comb",
                       "event": "level", "active": "data", "role": pin, "condition": "after settling"}
                      for pin, direction in (("a", "input"), ("y", "output"))],
            "implementation": [{"block": "polarity", "kind": "combinational", "inputs": ["a"],
                                "behavior": "conditional inversion", "drives": ["y"]}],
            "model_cases": [{"id": "switch", "inputs": [{"a": 0}, {"a": 1}],
                             "checks": [{"cycle": 0, "outputs": {"y": 1}}, {"cycle": 1, "outputs": {"y": 0}}]}],
            "timing_diagrams": [{"id": "switch", "feature": "inversion", "initial_state": "stateless",
                                 "input_condition": "drive both levels", "effect": "inverted",
                                 "model_case": "switch", "signals": ["a", "y"]}],
        }
        self.spec.write_text(json.dumps(self.doc))
        (self.root / "model.py").write_text(
            'import json, sys\nprint(json.dumps([{"y": 1-row["a"]} for row in json.load(sys.stdin)["case"]["inputs"]]))\n')
        self.inputs = dict(sources=[self.rtl], bench=[self.tb], top="witness", design_only=True)
        self.header = (ROOT / "tests/checks/module_header.txt").read_text(encoding="utf8")
        self.design = """
module toggle #(
    parameter C_INVERT=1 // Select inverted output.
)(
    input a, // Input.
    output y // Response.
);
// Apply configured polarity.
assign y=C_INVERT ? ~a : a;
endmodule
"""
        self.bench = r'''
module witness;
// Drive the input.
reg a;
// Sample the DUT.
wire y;
// Connect the device.
toggle dut(a,y);
// Count samples.
integer i;
// Apply two input values.
initial begin
    for(i=0;i<2;i=i+1) begin
        a=i;
        #1;
        $display("RVG_TRACE {\"case\":\"switch\",\"cycle\":%0d,\"outputs\":{\"y\":%0d}}",i,y);
    end
    $display("PASS");
    $finish;
end
endmodule
'''
        self.write(self.rtl, self.design)
        self.write(self.tb, self.bench)

    def write(self, path, body):
        header = self.header.replace("UNIT", path.stem).replace("PURPOSE_EN", "Check polarity.")
        path.write_text(header.replace("PURPOSE_ZH", "检查极性。") + body, encoding="utf8")
        format_file(path, write=True)

    def approve(self, **options):
        self.spec.write_text(json.dumps(self.doc))
        pending = dispatch(self.root)
        self.assertEqual(pending["status"], "await_confirmation", pending.get("problem"))
        with patch("verilog_generator.dispatch.approve_revision", return_value=None):
            choice = dispatch(self.root, confirm=pending["revision"], **self.inputs, **options)
            self.assertEqual(choice["status"], "await_precision_choice")
            return dispatch(self.root, precision_search=("no", choice["token"]), **options)

    def test_wrong_dut_cannot_be_hidden_by_stimulus_or_trace_fields(self):
        self.assertTrue(self.approve()["passed"])
        self.write(self.rtl, self.design.replace("~a : a", "a : ~a"))
        self.assertEqual(dispatch(self.root)["status"], "diagnose_mismatch")
        trace = next(line for line in self.bench.splitlines() if "RVG_TRACE" in line)
        inactive = "if (0) " + trace + "\n" + trace.replace(",i,y);", ",i,~a);")
        for key, modified in (("input", self.bench.replace("a=i;", "a=~i;")),
                              ("field", self.bench.replace(",i,y);", ",y,~a);")),
                              ("inactive", self.bench.replace(trace, inactive))):
            with self.subTest(key=key):
                self.write(self.tb, modified)
                before = self.tb.read_bytes()
                result = dispatch(self.root)
                self.assertEqual(result["status"], "repair_trace", result.get("problem"))
                self.assertIn("a" if key == "input" else "y", result["problem"])
                self.assertFalse(result["passed"])
                self.assertEqual(self.tb.read_bytes(), before)

    def test_tb_parameter_must_match_case(self):
        self.write(self.rtl, self.design.replace("~a : a", "a : ~a"))
        self.write(self.tb, self.bench.replace("toggle dut", "toggle #(.C_INVERT(0)) dut"))
        with self.subTest(configuration="undeclared"):
            result = self.approve()
            self.assertFalse(result["passed"])
            self.assertIn("C_INVERT", result["problem"])
        self.doc["model_cases"][0]["parameters"] = {"C_INVERT": 0}
        self.assertTrue(self.approve()["passed"])

    def test_bad_stimulus_is_returned_to_bench_even_if_output_differs(self):
        self.assertTrue(self.approve()["passed"])
        self.write(self.tb, self.bench.replace("a=i;", "a=~i;"))
        failed = dispatch(self.root)
        self.assertEqual(failed["status"], "repair_trace")
        self.assertIn("witness.dut.a", failed["problem"])

    def test_unselected_generate_instance_is_not_probed(self):
        branch = ("generate\n// Only the first branch is active.\nif(1) begin : used\n"
                  "// Connect the selected polarity.\ntoggle dut(a,y);\nend else begin : unused\n"
                  "// Alternative polarity.\ntoggle #(.C_INVERT(0)) dut(a,y);\nend\nendgenerate")
        self.write(self.tb, self.bench.replace("toggle dut(a,y);", branch))
        result = self.approve()
        self.assertEqual(result["status"], "design_verified", result.get("missing_comments"))
        self.assertEqual(result["dut_instance"], "witness.used.dut")

    def test_requested_synthesis_is_not_signed_off_by_icarus(self):
        self.doc["implementation_target"] = {"kind": "fpga", "simulator": "iverilog",
                                             "tool": "Vivado", "tool_path": "Z:/missing/vivado"}
        result = self.approve(host_observation={"goal": {"objective": self.doc["description"], "status": "active"}})
        self.assertFalse(result["passed"])
        self.assertNotEqual(result["host_goal"]["action"], "update_goal_complete")
        self.assertIn("Vivado", result["next_action"]["instruction"])
        self.assertTrue(result["trace_matches"])

    def test_cli_resumes_after_default_compile_failure_report(self):
        self.assertTrue(self.approve()["passed"])
        self.write(self.tb, self.bench.replace("toggle dut", "missing dut"))
        cmd = [sys.executable, "-B", "-m", "verilog_generator", "dispatch", "--brief", "--work-dir", self.root]
        failed = subprocess.run(cmd, cwd=self.root, capture_output=True, timeout=25)
        self.assertEqual(json.loads(failed.stdout)["status"], "diagnose_structure")
        self.write(self.tb, self.bench)
        retry = subprocess.run(cmd, cwd=self.root, capture_output=True, timeout=25)
        self.assertEqual(json.loads(retry.stdout)["status"], "design_verified")

    def test_new_objective_must_not_trust_changed_cached_assets(self):
        self.assertTrue(self.approve()["passed"])
        path = next(p for p in self.root.rglob("switch.json") if p.parent.name == "model_cases")
        data = json.loads(path.read_bytes())
        data["inputs"][0]["a"] = 1
        path.write_text(json.dumps(data))
        with self.assertRaises(ValueError):
            dispatch(self.root, goal="Recheck inversion")

    def test_documented_script_requires_approval_and_runs_afterwards(self):
        argv = [sys.executable, "-B", ROOT / "skills/readable-verilog-rtl-implement/scripts/workflows/full.py",
                "--spec", self.spec, "--out-dir", self.root / "reports/compat", "--source", self.rtl,
                "--testbench", self.tb, "--top", "witness", "--expected"]
        no = subprocess.run([*argv, self.root / "none.json"], cwd=self.root, capture_output=True, timeout=25)
        self.assertEqual(no.returncode, 2)
        approved = self.approve()
        yes = subprocess.run([*argv, approved["golden"]], cwd=self.root, capture_output=True, timeout=25)
        self.assertEqual(yes.returncode, 0, yes.stderr)
        self.assertTrue(json.loads(yes.stdout)["passed"])
        raw = self.root / "expected.json"
        raw.write_text("[1,0]")
        self.write(self.rtl, self.design.replace("~a : a", "a : ~a"))
        scalar = self.bench.replace("a=i;", "a=~i;")
        trace = next(line for line in scalar.splitlines() if "RVG_TRACE" in line)
        self.write(self.tb, scalar.replace(trace, '$display("RVG_TRACE %0d",y);'))
        argv[argv.index("--out-dir") + 1] = self.root / "reports/scalar"
        rejected = subprocess.run([*argv, raw], cwd=self.root, capture_output=True, timeout=25)
        self.assertEqual(rejected.returncode, 1, rejected.stderr)
        self.assertIn("witness.dut.a", json.loads(rejected.stdout)["problem"])
