"""真实编译和仿真结果的最小独立验收。"""
from pathlib import Path
import json
import re
import subprocess
import sys
import tempfile
import unittest

from verilog_generator.verification.simulate import verify


@unittest.skipUnless((Path(sys.prefix) / "tools/iverilog").is_dir(), "需要套件虚拟环境的 Icarus Verilog")
class ToolResults(unittest.TestCase):
    def test_nonzero_self_check_failure_is_not_an_environment_blocker(self):
        with tempfile.TemporaryDirectory() as tmp:
            tb = Path(tmp, "tb.v")
            tb.write_text('module tb; initial begin $display("FAIL: cycle=2 expected=1 actual=0"); '
                          '$finish_and_return(1); end endmodule')
            cmd = [sys.executable, "-B", "-m", "verilog_generator", "verify", tb, "--top", "tb",
                   "--run", "--pass-marker", "PASS", "--fail-marker", "FAIL", "--report-dir", tmp]
            proc = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 1, proc.stderr)
            report = json.loads(proc.stdout)
            self.assertEqual(report["functional_verdict"], "fail")
            self.assertNotIn("blocked_markdown", report)
            self.assertIn("cycle=2", report["diagnostic"])
            tb.write_text("module tb; missing u(); endmodule")
            blocked = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True)
            self.assertTrue(Path(json.loads(blocked.stdout)["blocked_markdown"]).is_file())

    def test_documented_self_check_returns_nonzero_on_unknown_output(self):
        entry = Path(__file__).resolve().parents[2] / "skills/readable-verilog-verify/SKILL.md"
        example, = re.findall(r"^```verilog\n(.*?)^```", entry.read_text(encoding="utf8"), re.M | re.S)
        with tempfile.TemporaryDirectory() as work:
            tb = Path(work, "witness.v")
            for matches in (True, False):
                drive = "always @(posedge clk) if(en) q<=d;" if matches else ""
                tb.write_text("module witness; reg clk=0,en; reg [7:0] d,q; always #5 clk=~clk;\n"
                              + drive + "\n" + example + "endmodule\n", encoding="utf8")
                result = verify([tb], "witness", [], True, 20, "PASS", "FAIL")
                self.assertEqual(result["self_check"], {"pass_seen": matches, "fail_seen": not matches})
                self.assertEqual(result["stages"][-1]["returncode"], 0 if matches else 1)

    def test_classification_and_block_skill_examples_run_together(self):
        skills = Path(__file__).resolve().parents[2] / "skills"
        def examples(name):
            entry = skills / ("readable-verilog-" + name) / "SKILL.md"
            return re.findall(r"^```verilog\n(.*?)^```", entry.read_text(encoding="utf8"), re.M | re.S)

        from verilog_generator.formatting.render import format_text
        rtl, declarations = examples("classify")
        fragments = [declarations]
        for name in ("generate-block", "function", "task"):
            example, = examples(name)
            fragments.append(example)
        source = """`timescale 1ns/1ps
module witness #(parameter C_WIDTH=4)();
reg clk=0;
reg i_enable;
reg [C_WIDTH-1:0] i_data;
wire [C_WIDTH-1:0] o_data;
wire o_ready, o_parity;
wire [7:0] sampled;
real actual;
always #5 clk=~clk;
sample_register u(clk,1'b1,1'b1,8'hA4,o_ready,i_enable,sampled,o_parity);
""" + "\n".join(fragments) + """
initial begin
    i_enable=1; i_data=4'b1010;
    #1;
    if(o_data!==i_data || low_bit(8'hA5)!==1'b1)begin $display("FAIL"); $finish; end
    measure_period(actual);
    #1;
    if(actual!=10.0 || sampled!==8'hA4 || o_parity!==^8'hA4)begin $display("FAIL"); $finish; end
    $display("PASS"); $finish;
end
endmodule
""" + rtl
        with tempfile.TemporaryDirectory() as work:
            path = Path(work, "examples.v")
            for text in (source, format_text(source)):
                path.write_text(text, encoding="utf8")
                result = verify([path], "witness", [], True, 30, "PASS", "FAIL")
                self.assertEqual(result["functional_verdict"], "pass", result["stages"])

    def test_compile_failure_appends_to_the_requested_markdown(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            tb = root / "bad.v"
            tb.write_text("module bad; assign = ; endmodule")
            response = root / "response.md"
            response.write_text("# Existing diff\n", encoding="utf8")
            proc = subprocess.run([sys.executable, "-m", "verilog_generator", "verify", str(tb),
                                   "--top", "bad", "--blocked-markdown", str(response), "--report-dir", work],
                                  cwd=work, capture_output=True, timeout=30)
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(Path(json.loads(proc.stdout)["blocked_markdown"]), response)
            body = response.read_text(encoding="utf8")
            self.assertTrue(body.startswith("# Existing diff"))
            self.assertIn("bad.v", body)
            self.assertIn("失配拍号", body)
            self.assertIn("待验证", body)
    def test_marker_cannot_hide_malformed_four_state_trace(self):
        with tempfile.TemporaryDirectory() as work:
            tb = Path(work, "tb.v")
            tb.write_text(r'''module tb; reg q;
initial begin
 $display("RVG_TRACE {\"case\":\"empty\",\"cycle\":0,\"outputs\":{\"data\":%0d}}", q);
 $display("DONE"); $finish;
end endmodule''')
            result = verify([tb], "tb", [], True, 15, "DONE", "BAD")
            self.assertTrue(result["self_check"]["pass_seen"])
            self.assertFalse(result["passed"])
            self.assertIn('case="empty" cycle=0 port=data', result["trace_error"])

    def test_cli_summary_preserves_the_full_simulation_transcript(self):
        with tempfile.TemporaryDirectory() as work:
            tb = Path(work, "tb.v")
            cli = [sys.executable, "-B", "-m", "verilog_generator", "verify", str(tb), "--top", "tb",
                   "--run", "--pass-marker", "DONE", "--fail-marker", "BAD", "--report-dir", work]
            for marker in ("DONE", "BAD mismatch"):
                with self.subTest(marker=marker):
                    tb.write_text('module tb; initial begin repeat (753) $display("RVG_TRACE {}"); '
                                  f'$display("{marker}"); $finish; end endmodule')
                    proc = subprocess.run(cli, capture_output=True, timeout=30)
                    self.assertEqual(proc.returncode, int(marker != "DONE"), proc.stderr)
                    summary = json.loads(proc.stdout)
                    self.assertEqual(summary["trace_rows"], 753)
                    self.assertLess(len(proc.stdout), 1500)
                    self.assertNotIn("stages", summary)
                    full = json.loads(Path(summary["report_path"]).read_bytes())
                    self.assertEqual(full["stages"][-1]["stdout"].count("RVG_TRACE"), 753)
                    self.assertEqual(summary["self_check"], full["self_check"])
                    if marker != "DONE":
                        self.assertEqual(summary["diagnostic"], marker)
            self.assertEqual(len(list(Path(work).glob("verify-*.json"))), 2)

    def test_self_check_markers_control_the_verdict(self):
        with tempfile.TemporaryDirectory() as work:
            rtl = Path(work, "self_test.v")
            for output, passed in [("DONE checks=1", True), ("DONEISH", False), ("DONE\\nBAD timeout", False),
                                   ("DONE still checking", False), ("DONE\\nBAD: mismatch", False),
                                   ("DONE\\nTB_FAIL: mismatch", False), ("DONE\\nfail: timeout", False)]:
                with self.subTest(output=output):
                    rtl.write_text(f'module witness; initial begin $display("{output}"); $finish; end endmodule')
                    result = verify([rtl], "witness", [], True, 10, "DONE", "BAD")
                    self.assertEqual(result["stages"][-1]["returncode"], 0)
                    self.assertEqual(result["passed"], passed, result)
                    self.assertEqual(result["functional_verdict"], "pass" if passed else "fail")

    def test_process_exit_without_markers_is_not_a_functional_verdict(self):
        with tempfile.TemporaryDirectory() as tmp:
            tb = Path(tmp, "tb.v")
            tb.write_text('module tb; initial begin $display("TEST_FAIL mismatch"); $finish; end endmodule')
            for run in (False, True):
                result = verify([tb], "tb", [], run, 10)
                self.assertTrue(result["passed"])
                self.assertEqual(result["functional_verdict"], "not_checked")
            checked = verify([tb], "tb", [], True, 10, "TEST_PASS", "TEST_FAIL")
            self.assertFalse(checked["passed"])
            self.assertEqual(checked["functional_verdict"], "fail")

    def test_clocked_capture(self):
        with tempfile.TemporaryDirectory() as work:
            rtl = Path(work, "sample.v")
            rtl.write_text("""module circuit(input c,input d,output reg q);
always @(posedge c) q <= d;
endmodule
module witness;
reg c,d;
wire q;
circuit sampled(c,d,q);
initial begin
    c=0; d=1; #2 c=1; #1;
    if(q !== 1'b1) $display("MISMATCH");
    else $display("CAPTURE_OK");
    $finish;
end
endmodule""")
            result = verify([rtl], "witness", [], True, 10)
            self.assertTrue(result["passed"], result)
            self.assertIn("CAPTURE_OK", result["stages"][-1]["stdout"])
