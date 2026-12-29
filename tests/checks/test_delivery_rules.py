"""静态展开、位宽及已知错误的独立用例。"""
import tempfile
import re
import unittest
from pathlib import Path

from verilog_generator.checks.design import review


class DeliveryRules(unittest.TestCase):
    def test_elaborated_net_coverage_and_feedback(self):
        cases = [
            ("assign y[0]=a;", "port.undriven"),
            ("assign y[1:0]={2{a}}; assign y[3:2]=0;", None),
            ("assign y=0; assign y[0]=a;", "net.multiple_drivers"),
            ("assign y=a?4'd1:4'bz; assign y=a?4'bz:4'd2;", None),
            ("wire [3:0] b=y; assign y=b;", "comb.feedback"),
            ("wire [3:0] b,c; generate if (1) begin : left assign b={4{a}}; assign c=b; end "
             "else begin : right assign c={4{a}}; assign b=c; end endgenerate assign y=c;", None),
            ("wire [3:0] b,c; generate if (0) begin : left assign b={4{a}}; assign c=b; end "
             "else begin : right assign c={4{a}}; assign b=c; end endgenerate assign y=b;", None),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp, "top.v")
            for body, rule in cases:
                with self.subTest(body=body):
                    p.write_text(f"module top(input a,output [3:0] y); {body} endmodule")
                    report = review([p], [], comment_files=[])
                    errors = {f["rule"] for f in report["findings"] if f["level"] == "error"}
                    self.assertEqual(errors, {rule} if rule else set())
                    self.assertEqual(report["structural_passed"], rule is None)

    def test_review_cli_checks_actual_module_documentation(self):
        from contextlib import redirect_stdout
        from io import StringIO
        import json
        from verilog_generator.__main__ import main
        from verilog_generator.formatting.render import format_file

        with tempfile.TemporaryDirectory() as work:
            rtl = Path(work, "toggle.v")
            body = ("module toggle(\ninput clk, // Sample clock.\ninput d, // Input bit.\n"
                    "output reg q // Registered output.\n);\n// Carry the input bit.\nwire x;\n"
                    "// Pass through the input.\nassign x=d;\n// Capture the bit each rising edge.\n"
                    "always @(posedge clk) q<=x;\nendmodule\n")
            header = Path(__file__).with_name("module_header.txt").read_text(encoding="utf8")
            header = header.replace("UNIT", "toggle").replace("PURPOSE_EN", "Register an input bit.")
            header = header.replace("PURPOSE_ZH", "在上升沿采样一位输入。")

            def check(code, *rules):
                out = StringIO()
                with redirect_stdout(out):
                    self.assertEqual(main(["review", str(rtl)]), code, out.getvalue())
                report = json.loads(out.getvalue())
                self.assertTrue(report["structural_passed"])
                self.assertEqual(report["comments_passed"], code == 0)
                self.assertEqual(report["passed"], code == 0)
                self.assertLessEqual(set(rules), {row["rule"] for row in report["findings"]})

            rtl.write_text(body, encoding="utf8")
            check(1, "header.missing", "region.missing", "port.missing_region")
            format_file(rtl, write=True)
            check(1, "header.incomplete")
            rtl.write_text(header + "\n" + body, encoding="utf8")
            format_file(rtl, write=True)
            good = rtl.read_text(encoding="utf8")
            check(0)
            for english, chinese in [
                ("Paper: A Mathematical Theory of Communication", "论文：A Mathematical Theory of Communication"),
                ("[1] SKILL.md\n// [2] Repository: https://github.com/Eriemon/verilog-generator",
                 "[1] SKILL.md\n// [2] 开源仓库：https://github.com/Eriemon/verilog-generator"),
            ]:
                rtl.write_text(good.replace("References: None", "Referrences: " + english)
                               .replace("参考资料: 无", "参考资料: " + chinese), encoding="utf8")
                check(0)
            for ref in ("GitHub", "IEEE", "TBD", "待确认", "Repository: project", "开源仓库：https://github.com/user",
                        "[1] local.md\n// [2] Paper: TODO"):
                rtl.write_text(good.replace("References: None", "References: " + ref)
                               .replace("参考资料: 无", "参考资料: " + ref), encoding="utf8")
                check(1, "header.references")
            rtl.write_text(good.replace("References: None", "References: local.md"), encoding="utf8")
            check(1, "header.references")
            skewed = re.sub(r"[ \t]+// Input bit", " // Input bit", good)
            self.assertNotEqual(skewed, good)
            rtl.write_text(skewed, encoding="utf8")
            with redirect_stdout(StringIO()):
                self.assertEqual(main(["review", "--check-only", str(rtl)]), 1)
            self.assertEqual(rtl.read_text(encoding="utf8"), skewed)
            check(0)
            self.assertEqual(rtl.read_text(encoding="utf8"), good)
            for source, rule in (
                (good.replace("模块名称: toggle", "模块名称: other"), "header.name"),
                (good.replace("当前版本: V1.0", "当前版本: V2.0"), "header.version"),
                (good.replace("// Carry the input bit.", "// TODO"), "declaration.missing_comment"),
                (good.replace("// Pass through the input.", "// TODO"), "assign.missing_comment"),
                (good.replace("// Capture the bit each rising edge.", "// TODO"), "always.missing_comment"),
                (good.replace("// Input bit.", "// TODO"), "port.missing_comment"),
                (good + "\nmodule second; endmodule\n", "header.missing"),
            ):
                rtl.write_text(source, encoding="utf8")
                check(1, rule)
            rtl.write_text(header + "\n`timescale 1ns/1ps\nmodule toggle; endmodule\n", encoding="utf8")
            check(0)
            vendor = Path(work, "vendor.v")
            vendor.write_text("module vendor; endmodule\n", encoding="utf8")
            self.assertFalse(review([rtl, vendor], [])["passed"])
            self.assertTrue(review([rtl, vendor], [], comment_files=[rtl])["passed"])

    def test_port_comments_belong_to_the_declaration_and_banner_column(self):
        from verilog_generator.formatting.regions import banner, display_width
        heading = "    " + banner("信号接口")
        col = display_width(heading[:-2])
        input_line = "    input a,".ljust(col) + "// Sample input."
        output_line = "    output q".ljust(col) + "// Output value."
        with tempfile.TemporaryDirectory() as work:
            p = Path(work, "unit.v")
            def port_rules(line):
                p.write_text(f"module m(\n{heading}\n{input_line}\n{line}\n); assign q=a;endmodule", encoding="utf8")
                return [f["rule"] for f in review([p], [])["findings"] if f["rule"].startswith("port.") and f["level"]=="review"]
            self.assertEqual(port_rules(output_line), [])
            self.assertEqual(port_rules("  output q // Value."), ["port.comment_alignment"])
            self.assertEqual(port_rules("    output q"), ["port.missing_comment"])

    def test_review_aligns_existing_comments_only(self):
        from verilog_generator.formatting.regions import banner, display_width
        with tempfile.TemporaryDirectory() as work:
            source, vendor = [Path(work, f"{name}.v") for name in ("unit", "vendor")]
            code = ("module unit;\r\n  //---信号---//\r\n"
                    "\t// Store the accepted word.\r\n\twire x; // data\r\n"
                    "\twire y; // unused\r\nendmodule\r\n")
            raw = code.encode("utf-8-sig")
            source.write_bytes(raw)
            external = raw.replace(b"module unit", b"module vendor")
            vendor.write_bytes(external)
            self.assertFalse(review([source], [])["aligned_files"])
            self.assertEqual(source.read_bytes(), raw)
            report = review([source, vendor], [], comment_files=[source], fix_alignment=True)
            heading = "\t" + banner("信号")
            column = display_width(heading[:-2])
            expected = code.replace("  //---信号---//", heading)
            for signal in ("x", "y"):
                line = f"\twire {signal};"
                expected = expected.replace(line + " //", line + " " * (column - display_width(line)) + "//")
            self.assertEqual(source.read_bytes(), expected.encode("utf-8-sig"))
            self.assertEqual(vendor.read_bytes(), external)
            self.assertEqual(set(report["aligned_files"]), {str(source)})
            self.assertIn("header.missing", {f["rule"] for f in report["findings"]})
            self.assertFalse(review([source], [], fix_alignment=True)["aligned_files"])

    def test_register_input_follows_continuous_drivers_but_stops_at_registers(self):
        header = "module m(input clk,input [7:0] a,b,c,d,e,output reg [7:0] q);\n"
        variants = [
            "always @(posedge clk) q<=(a*b+c)*d+e;",
            "wire [7:0] first=a*b+c;wire [7:0] last;assign last=first*d+e;always @(posedge clk) q<=last;",
            "reg [7:0] first;always @* first=a*b+c;wire [7:0] last=first*d+e;always @(posedge clk) q<=last;",
            "reg [7:0] first;always @(posedge clk)first<=a*b+c;wire [7:0] last=first*d+e;always @(posedge clk) q<=last;",
        ]
        with tempfile.TemporaryDirectory() as work:
            path = Path(work, "m.v")
            for i, body in enumerate(variants):
                path.write_text(header + body + "\nendmodule")
                r = review([path], [])
                hits = [f for f in r["findings"] if f["rule"] == "architecture.procedural_path"]
                self.assertEqual(bool(hits), i != 3, body)
                if hits:
                    self.assertIn("Multiply → Add → Multiply → Add → q",
                                  re.sub(r"\[[^\]]+\]", "", hits[-1]["message"]))
                    if i in (1, 2):
                        self.assertIn("[first]", hits[-1]["message"])
                        self.assertIn("[last]", hits[-1]["message"])

    def test_default_review_follows_procedural_data_paths(self):
        with tempfile.TemporaryDirectory() as work:
            p = Path(work, "unit.v")
            p.write_text("""module unit(input [7:0] a,b,c,d,e, output reg [7:0] y);
function [7:0] scale;
input [7:0] x,k;
reg [7:0] t;
begin t=x*k; scale=t+1'b1; end
endfunction
reg [7:0] tmp;
always @* begin
tmp=a+b;
y=scale(tmp,c)-d;
end
endmodule""")
            report = review([p], [])
            self.assertFalse(report["structural_passed"])
            hit, = [f for f in report["findings"] if f["rule"] == "architecture.procedural_path"]
            self.assertIn("Add → scale.Multiply → scale.Add → Subtract", hit["message"])
            self.assertEqual(p.read_text().splitlines()[hit["line"] - 1], "y=scale(tmp,c)-d;")
            self.assertTrue(review([p], [], hardware=False)["structural_passed"])

    def test_loop_dependence_parallel_lanes_and_register_boundaries(self):
        with tempfile.TemporaryDirectory() as work:
            p = Path(work, "lane.v")
            header = """module lane #(parameter C_N=8)(input clk,input [7:0] a,b, output reg [7:0] y);
integer i; reg [7:0] t,u,v;
"""
            def run(body):
                p.write_text(header + body + "\nendmodule")
                return review([p], [])
            reduction = "always @* begin y=0; for(i=0;i<C_N;i=i+1)y=y+a[i]; end"
            self.assertFalse(run(reduction)["structural_passed"])
            self.assertTrue(run(reduction.replace("i<C_N", "i<1"))["structural_passed"])
            self.assertTrue(run(reduction.replace("y=y+a[i]", "y[i]=a[i]"))["structural_passed"])
            lanes = run("always @* for(i=0;i<C_N;i=i+1)y[i]=a[i]*b[i];")
            self.assertTrue(lanes["structural_passed"])
            self.assertIn("architecture.loop_parallelism", [f["rule"] for f in lanes["findings"]])
            self.assertTrue(run("always @(posedge clk) begin t<=a*b;u<=t+b;v<=u-b;y<=v*b;end")["structural_passed"])
            self.assertTrue(run("always @* begin if(a[0]) t=a*b; else t=a+b; y=t; end")["structural_passed"])

    def test_assign_groups_share_one_attached_line_comment(self):
        src = """module m;
wire a,b,c,d,e;
// Constant controls.
assign a=0;
assign b=1; // A trailing description of b.

assign c=a;
//----Output connections----//
assign d=b;

// Forward the previous result.
assign e=d;
endmodule"""
        with tempfile.TemporaryDirectory() as work:
            p = Path(work, "groups.v")
            p.write_text(src)
            hits = [f["line"] for f in review([p], [])["findings"] if f["rule"] == "assign.missing_comment"]
            self.assertEqual(hits, [7, 9])

    def test_generate_function_and_task_need_purpose_comments(self):
        src = """module m;
function integer index_of;
input integer n; begin index_of=n;end
endfunction
task drive;input d;begin end endtask
genvar gi;
generate
for(gi=0;gi<2;gi=gi+1)begin:g_bit
wire x;
// Connect the index of this generated instance.
assign x=index_of(gi);
end
endgenerate
endmodule"""
        with tempfile.TemporaryDirectory() as work:
            path = Path(work, "m.v")
            path.write_text(src)
            rules = {f["rule"] for f in review([path], [])["findings"]}
            self.assertTrue({"generate.missing_comment", "function.missing_comment", "task.missing_comment"} <= rules)
            for keyword, explanation in (("function integer", "Return the index."), ("task drive", "Accept one input."),
                                         ("generate\nfor", "Create one copy per bit."), ("genvar gi", "Index each copy."),
                                         ("wire x", "Store this copy's index bit.")):
                src = src.replace(keyword, "// " + explanation + "\n" + keyword)
            path.write_text(src)
            self.assertFalse([f for f in review([path], [])["findings"] if f["rule"].endswith(".missing_comment")])

    def test_only_parameter_port_declarations_use_config_prefix(self):
        src = """module qft #(parameter C_N=3, WIDTH=2)();
localparam AMP_N=1<<C_N, C_DESC_W=WIDTH+1;
localparam [1:0] ST_IDLE=0;
endmodule
module legacy(a);
parameter C_BODY=1;
output a;
assign a=C_BODY;
endmodule"""
        with tempfile.TemporaryDirectory() as work:
            path = Path(work, "qft.v")
            path.write_text(src)
            hits = [f for f in review([path], [])["findings"] if f["rule"] == "parameter.prefix"]
            self.assertEqual([(f["line"], f["message"].split()[1]) for f in hits],
                             [(1, "WIDTH"), (2, "C_DESC_W"), (6, "C_BODY")])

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
                    self.assertTrue(report["structural_passed"])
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
            self.assertTrue(review([path], [], False)["structural_passed"])
            self.assertFalse(review([path], [], True)["structural_passed"])
            path.write_text("module fold(input clk,output wire y);always @(posedge clk)y<=0;endmodule")
            report = review([path], [], False)
            self.assertFalse(report["structural_passed"])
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
                    self.assertFalse(report["structural_passed"])
                    self.assertIn(rule, [f["rule"] for f in report["findings"]])
