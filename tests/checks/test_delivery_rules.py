"""静态展开、位宽及已知错误的独立用例。"""
import tempfile
import unittest
from pathlib import Path

from verilog_generator.checks.design import review


class DeliveryRules(unittest.TestCase):
    def test_each_always_needs_its_own_attached_explanation(self):
        src = """module m(input clk,d,output reg a,b,c,e);
// Capture the incoming bit.
always @(posedge clk) a <= d; // tail comment on a
always @(posedge clk) b <= a;
//-----------Pipeline-----------//
always @(posedge clk) c <= b;
// Capture the final stage.
(* keep = 1 *) always @(posedge clk) e <= c;
endmodule"""
        with tempfile.TemporaryDirectory() as work:
            path = Path(work, "m.v")
            path.write_text(src)
            hits = [f for f in review([path], [])["findings"] if f["rule"] == "always.missing_comment"]
            self.assertEqual([f["line"] for f in hits], [4, 6])

    def test_real_and_cached_output_drivers(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work, "pair.v")
            rtl = """module leaf #(parameter W=1)(input d,output q,output floating);
assign q=d;
endmodule
module mid(input d,output q); wire z; leaf nested(d,q,); leaf twin(d,z,); endmodule
module top(input d,output a,b,c); mid left(d,a); mid right(d,b); leaf #(2) wide(d,c,); endmodule
"""
            path.write_text(rtl)
            errors = [f["message"].split()[1] for f in review([path], [])["findings"] if f["rule"] == "port.undriven"]
            self.assertEqual(set(errors), {"top.left.nested.floating", "top.right.nested.floating",
                                           "top.left.twin.floating", "top.right.twin.floating", "top.wide.floating"})
    def test_clocked_always_counts_distinct_written_registers(self):
        rtl = """module regs(input clk, rst, d, output reg [1:0] a, output reg b);
always @(posedge clk or posedge rst)
    if (rst) a <= 0; else begin a[0] <= d; a[1] <= a[0]; end
always @(posedge clk) b <= d;
endmodule"""
        with tempfile.TemporaryDirectory() as work:
            path = Path(work, "regs.v")
            for event, expected in (("posedge clk", 1), ("*", 0)):
                path.write_text(rtl[:rtl.index("always")] +
                                f"always @({event}) {{a,b}} <= {{3{{d}}}};\nendmodule")
                report = review([path], [])
                hits = [f for f in report["findings"] if f["rule"] == "always.multiple_registers"]
                self.assertEqual(len(hits), expected)
                if hits:
                    self.assertEqual(hits[0]["line"], 2)
                    self.assertTrue(report["passed"])
            path.write_text(rtl)
            self.assertNotIn("always.multiple_registers", [f["rule"] for f in review([path], [])["findings"]])

    def test_state_register_transition_and_output_are_independent(self):
        rtl = """module ctl(input clk, rst, go, output reg busy);
localparam ST_IDLE = 1'b0, ST_RUN = 1'b1;
reg state_current, state_next;
always @(posedge clk) if (rst) state_current <= ST_IDLE; else state_current <= state_next;
always @* begin
    state_next = state_current;
    case (state_current)
        ST_IDLE: if (go) state_next = ST_RUN;
        ST_RUN: state_next = ST_IDLE;
        default: state_next = ST_IDLE;
    endcase
end
always @(posedge clk) busy <= (state_current == ST_RUN);
endmodule"""
        with tempfile.TemporaryDirectory() as work:
            path = Path(work, "ctl.v")
            path.write_text(rtl)
            self.assertFalse(any(f["rule"].startswith("fsm.") or f["rule"] == "architecture.fsm"
                                 for f in review([path], [], True)["findings"]))
            path.write_text(rtl.replace("default: state_next = ST_IDLE;", "default: state_next <= state_current;"))
            findings = review([path], [])["findings"]
            self.assertTrue(any(f["rule"] == "fsm.next_assignment" and f["line"] == 10 for f in findings))
            self.assertTrue(any(f["rule"] == "fsm.default_recovery" for f in findings))
            path.write_text(rtl.replace("always @(posedge clk) busy <= (state_current == ST_RUN);", "")
                            .replace("state_next = state_current;", "busy = go; state_next = state_current;"))
            self.assertIn("architecture.fsm", [f["rule"] for f in review([path], [])["findings"]])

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
