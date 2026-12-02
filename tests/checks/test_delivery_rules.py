"""静态展开、位宽及已知错误的独立用例。"""
import tempfile
import unittest
from pathlib import Path

from verilog_generator.checks.design import review


class DeliveryRules(unittest.TestCase):
    def test_source_location_and_architecture_selection(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work, "fold.v")
            path.write_text("module fold(input a,b,c,d,e,output y);assign y=a^b^c^d^e;endmodule")
            self.assertTrue(review([path], [], False)["passed"])
            self.assertFalse(review([path], [], True)["passed"])
            path.write_text("module fold(input clk,output wire y);always @(posedge clk)y<=0;endmodule")
            report = review([path], [], False)
            self.assertFalse(report["passed"])
            self.assertTrue(any(f["line"] == 1 and "AssignToNet" in f["rule"] for f in report["findings"]))

    def test_structural_errors(self):
        sources = [
            ("module dual(input c,d,output reg y);always @(posedge c)y<=d;always @(negedge c)y<=d;endmodule", "reg.multiple_drivers"),
            ("module looped(output a,b);assign a=~b;assign b=a;endmodule", "comb.feedback"),
            ("module vacant(output y);endmodule", "port.undriven"),
        ]
        with tempfile.TemporaryDirectory() as base:
            file = Path(base, "unit.v")
            for source, rule in sources:
                with self.subTest(rule=rule):
                    file.write_text(source)
                    report = review([file], [], False)
                    self.assertFalse(report["passed"])
                    self.assertIn(rule, [f["rule"] for f in report["findings"]])
