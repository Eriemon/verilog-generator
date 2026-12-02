"""真实编译和仿真结果的最小独立验收。"""
from pathlib import Path
import sys
import tempfile
import unittest

from verilog_generator.verification.simulate import verify


@unittest.skipUnless((Path(sys.prefix) / "tools/iverilog").is_dir(), "需要套件虚拟环境的 Icarus Verilog")
class ToolResults(unittest.TestCase):
    def test_self_check_markers_control_the_verdict(self):
        with tempfile.TemporaryDirectory() as work:
            rtl = Path(work, "self_test.v")
            for output, passed in [("DONE checks=1", True), ("DONEISH", False), ("DONE\\nBAD timeout", False)]:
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
