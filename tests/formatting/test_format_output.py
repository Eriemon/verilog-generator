"""独立构造多目标时序与位置接口用例，检查排版的语义边界。"""
import unittest
from pathlib import Path

from verilog_generator.formatting.render import format_text, region_text
from verilog_generator.formatting.regions import banner, display_width


class FormatOutput(unittest.TestCase):
    def test_parenthesized_binary_operands(self):
        for op in ("+", "-", "*", "/", "%", "**", "<<", ">>", "<<<", ">>>", "&", "|", "^", "~^",
                   "&&", "||", "<", "<=", ">", ">=", "==", "!=", "===", "!=="):
            with self.subTest(op=op):
                rhs = "(stage < REMAINDER ? 1:0)"
                result = format_text(f"module m; localparam N = base {op}{rhs}; endmodule")
                self.assertIn(f"base {op} {rhs}", result)
                self.assertEqual(format_text(result), result)
        for expr in ("-(a + b)", "+(a + b)", "~(a | b)", "!(a == b)", "&(a | b)", "^(a & b)",
                     "$signed(a)", "f(a + (b * c))"):
            self.assertIn(expr, format_text(f"module m; assign q = {expr}; endmodule"))
        text = format_text("module m; always @(posedge clk) q <= (a + (b * c)); endmodule")
        self.assertIn("always@(posedge clk) q <=(a + (b * c))", text)

    def test_nested_banner_column_does_not_leak_to_the_next_function(self):
        src = """module m;
//--局部函数区域--//
function f;
//--输入形参分组 deliberately long enough to distinguish its right edge--//
input a; // first
begin f=a; end
endfunction
function g;
input b; // second
begin g=b; end
endfunction
endmodule"""
        out = format_text(src)
        for title, comment in (("输入形参分组", "// first"), ("局部函数区域", "// second")):
            heading = next(l for l in out.splitlines() if title in l)
            signal = next(l for l in out.splitlines() if comment in l)
            self.assertEqual(display_width(signal.partition(comment)[0]), display_width(heading[:-2]))
        self.assertEqual(format_text(out), out)

    def test_nested_generate_labels_and_subroutine_layout(self):
        src = """module grouped #(parameter C_N=2)(output wire [C_N-1:0] o_data);
function [0:0] bit_of;
input integer n;
begin bit_of=n[0];end
endfunction
genvar gi;
generate
// Each copy drives a distinct bit.
for(gi=0;gi<C_N;gi=gi+1)begin
:g_schedule assign o_data[gi*1+:1]=bit_of(gi);
if(gi==0)begin:g_inner
wire o_data;
assign o_data=1'b1;
end
end
endgenerate
task automatic measure;
output real elapsed;
integer i,j;
real sample;
begin:work
for(i=0;i<C_N;i=i+1)j=i;
elapsed=sample;
end
endtask
endmodule"""
        output = format_text(src)
        self.assertIn("function [0:0] bit_of;\n\t\tinput integer n;", output)
        self.assertIn(")begin:g_schedule\n\t\t\t" + banner("输出信号连线"), output)
        self.assertIn("\n\t\t\tassign o_data[gi * 1 +: 1] = bit_of(gi);", output)
        self.assertIn(")begin:g_inner\n\t\t\t\t" + banner("其他信号"), output)
        self.assertIn("\n\t\t\t\t" + banner("其他信号连线"), output)
        self.assertIn("task automatic measure;\n\t\toutput real elapsed;", output)
        self.assertIn("integer i;\n\t\tinteger j;", output)
        self.assertIn(banner("实数变量") + "\n\t\treal sample;", output)
        self.assertIn("begin:work\n\t\t\tfor(", output)
        self.assertEqual(region_text(output), (output, []))
        self.assertEqual(format_text(output), output)

    def test_port_regions_follow_interfaces_without_changing_positional_order(self):
        src = ("module qft #(parameter C_N=3)(input i_clk,input i_rst_n,\n"
               "//--基态装载--//\ninput i_basis_we,input [C_N-1:0] i_x,\n"
               "input i_load_we,input i_load_re,output o_busy,input i_axis_tready,output o_axis_tvalid);\n"
               "localparam AMP_N=1<<C_N; endmodule")
        result = format_text(src)
        for title, port in (("全局信号", "input i_clk"), ("基态装载", "input i_basis_we"),
                            ("LOAD", "input i_load_we"), ("用户接口", "output o_busy"),
                            ("AXIS接口", "input i_axis_tready")):
            self.assertIn(banner(title) + "\n\t" + port.replace(" ", " [0:0] "), result)
        self.assertIn("input [0:0] i_axis_tready,\n\toutput [0:0] o_axis_tvalid", result)
        self.assertIn("input [0:0] i_x", format_text("module m(i_x);input i_x;endmodule"))
        self.assertEqual(region_text(result), (result, []))
        self.assertEqual(format_text(result), result)

    def test_separates_processes_and_retains_functional_groups(self):
        src = """module m(input clk, data);
reg z_count;

reg a_sample;
wire z_enable;

wire a_event;
assign z_enable = data;

assign a_event = z_count;
// Advance the divider when enabled.
always @(posedge clk) if(z_enable) z_count <= ~z_count;
always @(posedge clk) a_sample <= a_event;
endmodule"""
        rendered = format_text(src)
        for before, after in (("reg [0:0] z_count;", "reg [0:0] a_sample;"), ("wire [0:0] z_enable;", "wire [0:0] a_event;"),
                              ("assign z_enable = data;", "assign a_event = z_count;"),
                              ("~z_count;", "always@")):
            self.assertIn(before + "\n\n\t" + after, rendered)
        self.assertEqual(format_text(rendered), rendered)

    def test_uart_named_maps_keep_order_and_support_column_alignment(self):
        src = """module top;
uart_baud_gen #(.C_CLK_FREQ(C_CLK_FREQ),.C_BAUD_RATE(C_BAUD_RATE)) u_baud_gen(.i_clk(i_clk),.i_rst(i_rst),.o_tick16(tick16));
endmodule"""
        expected = """	uart_baud_gen #(
		.C_CLK_FREQ(C_CLK_FREQ),
		.C_BAUD_RATE(C_BAUD_RATE)
	)u_baud_gen(
		.i_clk(i_clk),
		.i_rst(i_rst),
		.o_tick16(tick16)
	);"""
        plain = format_text(src)
        self.assertIn(expected, plain)
        self.assertEqual(format_text(plain), plain)
        aligned = format_text(src, align_instance_columns=True)
        rows = [s.expandtabs(4) for s in aligned.splitlines() if s.lstrip().startswith(".")]
        for group in (rows[:2], rows[2:]):
            self.assertEqual(len({s.index("(") for s in group}), 1)
            self.assertEqual(len({s.rindex(")") for s in group}), 1)
        self.assertEqual(format_text(aligned, align_instance_columns=True), aligned)

    def test_named_maps_inside_generate_and_nested_expression_commas(self):
        src = """module top;
generate if (1) begin : gen_u
leaf u(.z({a,b}), // data
       .a(f(x,y)),.unused()), v(.z(b),.a(x),.unused());
end endgenerate
leaf pos(a,b);
endmodule"""
        for align in (False, True):
            result = format_text(src, align_instance_columns=align)
            self.assertIn("// data", result)
            self.assertIn("{a, b}", result)
            self.assertIn("f(x, y)", result)
            self.assertLess(result.index(".z"), result.index(".a"))
            self.assertIn("pos(a, b);", result)
            self.assertEqual(format_text(result, align_instance_columns=align), result)

    def test_compact_task_calls_in_conditions_and_loops(self):
        src = """module m;
reg a,b;
integer i;
task drive; input d; a = d; endtask
initial begin
    if (a) drive(0); else if (b) drive(1); else drive(b);
    for (i=0;i<2;i=i+1) drive(i);
    repeat (2) drive(b);
    while (a) drive(0);
    case (a) 1'b0: drive(1); default: begin drive(0); drive(b); end endcase
end
endmodule"""
        result = format_text(src)
        for arm in ("if(a)drive(0);", "else if(b)drive(1);", "else drive(b);", ")drive(i);",
                    "repeat(2)drive(b);", "while(a)drive(0);", "1'b0:drive(1);", "default:begin"):
            self.assertIn(arm, result)
        self.assertEqual(format_text(result), result)

    def test_compact_single_assignment_keeps_outer_else_binding(self):
        source = """module div(input clk,rst_n,idle,valid,edge_pulse,cpol,output reg q);
always @(posedge clk) begin
    if (! rst_n) q <= 1'b0;
    else if (idle) begin
        if (valid) q <= cpol;
    end else if (edge_pulse) q <= ~ q;
end
endmodule"""
        result = format_text(source)
        self.assertIn("if(!rst_n)q <= 1'b0;", result)
        self.assertIn("else if(idle)begin\n", result)
        self.assertIn("if(valid)q <= cpol;", result)
        self.assertIn("end else if(edge_pulse)q <= ~q;", result)
        self.assertEqual(format_text(result), result)
        multiple = source.replace("if (valid) q <= cpol;", "if (valid) begin q <= cpol; q <= ~q; end")
        self.assertRegex(format_text(multiple), r"if\(valid\)begin\s+q <= cpol;\s+q <= ~q;\s+end\s+end else")

    def test_based_literals_keep_their_spelling(self):
        src = """module m(input [2:0] sel, output reg [31:0] y);
always @* case (sel)
3 'd 2: y = {1 'b 0, 1'b0, 1 'b 1, 1'b0};
default: y = 32 'h 0000_0000;
endcase
localparam signed [7:0] S = -8 'sH A_F;
localparam U = 'o 7, X = 4 'b xZ?1;
initial $display("32 'h 0000_0000"); // 1 'b 0
endmodule"""
        result = format_text(src)
        for literal in ("3'd2:", "{1'b0, 1'b0, 1'b1, 1'b0}", "32'h0000_0000",
                        "8'sHA_F", "'o7", "4'bxZ?1", '"32 \'h 0000_0000"', "// 1 'b 0"):
            self.assertIn(literal, result)
        self.assertEqual(format_text(result), result)

    def test_region_width_and_attachment(self):
        self.assertEqual(banner("寄存器信号"), "//" + "-" * 16 + "寄存器信号" + "-" * 16 + "//")
        self.assertEqual(banner("RGMII总线"), "//" + "-" * 17 + "RGMII总线" + "-" * 16 + "//")
        src = ("module m(input a, output y);\r\n\t// 输出位直接跟随输入\r\n"
               "  //-- 输出信号 --------//\r\n\tassign y=a; // 保留尾注释\r\nendmodule\r\n")
        fixed, issues = region_text(src)
        self.assertEqual({i["rule"] for i in issues}, {"region.banner", "region.indent", "region.position", "region.missing"})
        expected = src.replace("(input", "(\r\n\t" + banner("用户接口") + "\r\n\tinput")
        self.assertEqual(fixed, expected.replace("\t// 输出位直接跟随输入\r\n  //-- 输出信号 --------//",
                                            "\t" + banner("输出信号连线") + "\r\n\t// 输出位直接跟随输入"))
        self.assertEqual(region_text(fixed), (fixed, []))
        self.assertEqual(display_width(banner("RGMII总线")), 46)
        self.assertIn("长" * 24, banner("长" * 24))

    def test_region_placement_preserves_rtl_and_reports_mismatched_sections(self):
        src = ("module m(a,y);input a;output y;\nwire local;\nassign local=a;\nassign y=local;\n"
               "//---寄存器信号---//\nleaf u(a);\nendmodule\n").replace("local", "payload")
        fixed, issues = region_text(src)
        self.assertTrue(any(i["rule"] == "region.owner" and i["line"] == 6 for i in issues))
        self.assertIn(banner("其他信号连线") + "\nassign payload=a;", fixed)
        self.assertIn(banner("输出信号连线") + "\nassign y=payload;", fixed)
        self.assertLess(fixed.index("assign y="), fixed.index("leaf u(a)"))
        self.assertEqual(region_text(fixed)[0], fixed)

    def test_region_check_ignores_comment_examples_and_module_headers(self):
        src = ("// Module Name: x\n//-header-//\nmodule x;\n/*\n//-example-//\n*/\n"
               "reg r; // unchanged\nendmodule\n")
        fixed, issues = region_text(src)
        self.assertIn("//-header-//", fixed)
        self.assertIn("/*\n//-example-//\n*/", fixed)
        self.assertEqual([i["rule"] for i in issues], ["region.missing"])

    def test_section_order_is_diagnosed_without_moving_code(self):
        source = ("module m;\n//-参数检查区域-//\ninitial $display(1);\n"
                  "//--配置参数区域--//\nlocalparam X=1;\nendmodule\n")
        corrected, _ = region_text(source)
        again, findings = region_text(corrected)
        self.assertEqual(corrected, again)
        self.assertEqual([(f["line"], f["rule"]) for f in findings], [(5, "region.order")])
        self.assertLess(corrected.index("initial"), corrected.index("localparam"))

    def test_each_module_has_its_own_bilingual_header(self):
        source = "module latch_a(input d,output q);assign q=d;endmodule\nmodule latch_b;endmodule\n"
        result = format_text(source)
        for name in ("latch_a", "latch_b"):
            self.assertEqual(result.count("// Module Name: " + name + "\n"), 1)
            self.assertEqual(result.count("// 模块名称: " + name + "\n"), 1)
        second = result.partition("endmodule")[2]
        self.assertLess(second.index("// Module Name: latch_b"), second.index("module latch_b"))
        self.assertEqual(format_text(result), result)

    def test_region_precedes_its_group_and_preserves_later_header(self):
        history = "// Module Name: sink\n// 模块名称: sink\n// 修订历史: 保留  V1.7\n\n"
        source = ("module source;\n// 请求寄存器\nreg captured;\nendmodule // 发送端\n\n"
                  + history + "module sink; endmodule\n")
        result = format_text(source)
        self.assertRegex(result, r"//-+寄存器信号-+//\n\t// 请求寄存器\n\treg \[0:0\] captured;")
        self.assertIn(history + "module sink", result)
        self.assertEqual(result.count("// Module Name: sink"), 1)
        self.assertEqual(format_text(result), result)

    def test_published_layout_keeps_header_and_region_ownership(self):
        rtl = Path(__file__).resolve().parents[2] / "assets/examples/readme/axis_packet_meter.v"
        source = rtl.read_text(encoding="utf-8")
        self.assertEqual(region_text(source), (source, []))
        formatted = format_text(source)
        self.assertEqual(source.partition("module axis_packet_meter")[0],
                         formatted.partition("module axis_packet_meter")[0])
        self.assertIn("module axis_packet_meter\n(", formatted)
        self.assertIn("input [3:0] i_axis_tkeep", formatted)
        self.assertIn("always@(posedge i_axis_aclk or negedge i_axis_arstn)begin", formatted)
        self.assertIn("end else begin", formatted)
        self.assertIn("case(i_clear)", formatted)
        self.assertNotIn("// ---- RVG /", formatted)
        self.assertEqual(format_text(formatted), formatted)

    def test_comment_language_preserves_header_and_localizes_banners(self):
        from verilog_generator.formatting.regions import banner, region_labels
        from verilog_generator.formatting.render import format_text, region_text

        rtl = "module passthrough(input a, output z);\n// Drive the output.\nassign z=a;\nendmodule\n"
        for language, translations, expected in [("Chinese", {}, "输出信号连线"),
                                                  ("English", {}, "Output connections"),
                                                  ("日本語", {"用户接口": "利用者端子", "输出信号连线": "出力接続"}, "出力接続")]:
            with self.subTest(language=language):
                labels = region_labels(language, translations)
                result = format_text(rtl, labels=labels)
                self.assertIn(banner(expected), result)
                self.assertIn("// Drive the output.", result)
                self.assertLess(result.index("// Module Name:"), result.index("// 模块名称:"))
                self.assertEqual(region_text(result, labels=labels)[1], [])
                self.assertEqual(format_text(result, labels=labels), result)
        with self.assertRaisesRegex(ValueError, "输出信号连线"):
            format_text(rtl, labels=region_labels("日本語", {"用户接口": "利用者端子"}))

    def test_process_and_declarations(self):
        source = "module tap(input clk,input d,output reg y);reg a,b;always @(posedge clk)begin a<=d;b<=a;y<=b;end endmodule"
        output = format_text(source)
        self.assertEqual(output.count("always"), 1)
        self.assertIn("reg [0:0] a;", output)
        self.assertIn("reg [0:0] b;", output)
        self.assertNotIn("reg [0:0] a =", output)
        self.assertEqual(format_text(output), output)
        self.assertLess(output.index("a <= d"), output.index("b <= a"))
        self.assertLess(output.index("input [0:0] clk"), output.index("input [0:0] d"))

    def test_group_spacing_and_trailing_anchor(self):
        source = ("module regs;\n//--------命令寄存器--------//\n// 请求\nreg valid; // 请求待处理\n\n"
                  "// 应答\nreg done; // 应答已完成\nendmodule\n")
        text = format_text(source)
        self.assertIn("\n\n\t// 应答\n\treg [0:0] done;", text)
        banner = next(line for line in text.splitlines() if "命令寄存器" in line)
        # 当前中文题名中的五个汉字各占两个显示列，Tab 按四列展开。
        column = len(banner.expandtabs(4).rsplit("//", 1)[0]) + len("命令寄存器")
        for line in text.splitlines():
            if line.lstrip().startswith("reg "):
                self.assertEqual(line.expandtabs(4).index("//"), column)
        self.assertEqual(format_text(text), text)

    def test_short_assignments_ignore_neighbor_width_and_quoted_directives(self):
        expr = " + ".join(["source_word"] * 18)
        for statement in ("localparam integer SIZE =", "parameter WIDTH =", "wire ready =",
                          "assign result =", "always @(posedge clk) result <=", "initial result ="):
            for gap in (" ", "\n\t\t"):
                with self.subTest(statement=statement, gap=gap):
                    text = ("module m;\n// " + "长" * 70 + " `MODE`\n"
                            f"wire other = {expr};\n{statement}{gap}1;\n"
                            'initial $display("`FLAG // `ifdef");\nendmodule\n')
                    result = format_text(text)
                    self.assertIn("result <= 1;" if "posedge" in statement else statement.replace("wire ", "wire [0:0] ") + " 1;", result)
                    self.assertIn('"`FLAG // `ifdef"', result)
                    self.assertNotIn("region.skipped", {r["rule"] for r in region_text(text)[1]})
                    self.assertEqual(format_text(result), result)

    def test_wrap_uses_complete_display_width_and_binary_breaks(self):
        for lhs, indent, suffix in (("assign value = ", 1, ""), ("value <= ", 2, "end\n")):
            for size in (99, 100, 101):
                with self.subTest(lhs=lhs, size=size):
                    head = "module m;\n" + ("always @(posedge clk) begin\n" if suffix else "")
                    operand = "operand" + "x" * (size - 4 * indent - len(lhs + "a + operand;"))
                    statement = lhs + "a + " + operand + ";"
                    text = head + statement + "\n" + suffix + "endmodule\n"
                    result = format_text(text)
                    expected = statement if size <= 100 else statement.replace(" + ", "\n" + "\t"*indent + "+ ")
                    self.assertIn("\t"*indent + expected, result)
                    self.assertEqual(format_text(result), result)
        text = 'module m; assign a = b + "' + "中"*44 + '"; endmodule'
        self.assertIn('assign a = b\n\t+ "', format_text(text))
        long = "y" * 105
        self.assertIn("assign a = -" + " " + long + ";", format_text(f"module m; assign a = -{long}; endmodule"))

    def test_only_safe_assignment_gaps_change_around_directives(self):
        source = ("`define SET(a) a = \\\n\t1;\n"
                  '`include "defs.vh"\nmodule m;\n'
                  "/*\n`ifdef NOT_REAL\nx =\n  1;\n*/\n"
                  "\tparameter WIDTH =\n\t\t8;\n"
                  "\tlocalparam integer SIZE =\n\t\t1;\n"
                  "`ifdef OPTION\nwire k =\n  1;\n`else\nwire k =\n  0;\n`endif\n"
                  "\tassign out =\n\t\tk + 1;\n"
                  "\talways @(posedge clk) state <=\n\t\t1'b0;\n"
                  "\tassign untouched =\n\t\t`VALUE;\n"
                  "\tassign documented = // keep\n\t\t1;\n"
                  "\tassign too_long =\n\t\t" + "a"*88 + ";\n"
                  "\t`CALL(\n\t\tstate =\n\t\t0;\n\t)\nendmodule\n")
        expected = source
        for start in ("parameter WIDTH =", "localparam integer SIZE =", "assign out =", "state <="):
            expected = expected.replace(start + "\n\t\t", start + " ")
        for newline in ("\n", "\r\n"):
            raw = source.replace("\n", newline)
            result = format_text(raw)
            self.assertEqual(result, expected.replace("\n", newline))
            self.assertEqual(format_text(result), result)
            self.assertEqual(region_text(raw)[0], raw)

    def test_preserve_line_sensitive_macros_and_real_conditionals(self):
        source = "module m;\nwire x =\n  1;\n`ifdef TEST\nwire y = `VALUE;\n`endif\nendmodule\n"
        self.assertEqual(format_text(source), source.replace("x =\n  1;", "x = 1;"))
        numbered = source.replace("`VALUE", "`__LINE__")
        self.assertEqual(format_text(numbered), numbered)
        plain = "module m;\n/*\n`ifdef SAMPLE\n`endif\n*/\nwire x =\n  1;\nendmodule\n"
        self.assertIn("wire [0:0] x = 1;", format_text(plain))

    def test_named_ports_use_formal_ranges_and_keep_notes(self):
        source = """module top;
generate if (1) begin : g
    lane #(.WIDTH(SIZE)) u(.x(a), .y(b), // keep original
        .en(valid), .q(bus[i]), .pad(), .undocumented(c));
end endgenerate
lane other(a,b,en,y,pad,c);
endmodule
module lane #(parameter WIDTH=4)(
    input wire [WIDTH - 1:0] x, // 第一操作数
    y, // 第二操作数
    input en, // 使能
    output reg [0:WIDTH - 1] q, // 计算结果
    inout wire pad, // 双向端口
    input undocumented
);
endmodule"""
        for align in (False, True):
            result = format_text(source, align_instance_columns=align)
            mapping = [row.strip() for row in result.splitlines() if row.lstrip().startswith(".")]
            self.assertEqual([row.partition("//")[2].strip() for row in mapping],
                             ["", "input [WIDTH - 1:0]，第一操作数", "keep original",
                              "input [0:0]，使能", "output [0:WIDTH - 1]，计算结果", "inout [0:0]，双向端口", ""])
            columns = {display_width(row.split("//")[0]) for row in mapping if "//" in row}
            self.assertEqual(len(columns), 1)
            self.assertIn("lane other(a, b, en, y, pad, c);", result)
            self.assertEqual(format_text(result, align_instance_columns=align), result)

    def test_named_port_last_item_and_ambiguous_definitions(self):
        leaf = """module counter(clk, q);
input clk; // 工作时钟
output [7:0] q; // 采样计数
endmodule
"""
        top = """module top;
counter u(.clk(c),.q(out)), v(.clk(d),.q());
unknown u2(.clk(c),.q(out));
endmodule
"""
        result = format_text(leaf + top)
        self.assertEqual(result.count("// input [0:0]，工作时钟"), 2)
        self.assertEqual(result.count("// output [7:0]，采样计数"), 2)
        self.assertEqual(format_text(result), result)
        self.assertNotIn("// input [", format_text(leaf + leaf + top))
        self.assertNotIn("// output [", format_text(top))

    def test_mapping_comments_do_not_copy_tool_directives_or_duplicate_block_notes(self):
        source = """module leaf(input a, // operation
input b, // synthesis translate_off
output c // result
);
endmodule
module top;
leaf u(.a(x), /* existing */ .b(y), .c(z));
endmodule"""
        result = format_text(source)
        self.assertEqual(format_text(result), result)
        self.assertEqual(result.count("/* existing */"), 1)
        self.assertEqual(result.count("translate_off"), 1)
        self.assertNotIn("input [0:0]，operation", result)
        self.assertIn("output [0:0]，result", result)

    def test_cli_explicit_port_sources_are_read_only(self):
        import contextlib
        import io
        import tempfile
        from verilog_generator.__main__ import main

        with tempfile.TemporaryDirectory() as temp:
            parent = Path(temp)/"parent.v"
            child = Path(temp)/"child.v"
            text = "module parent; data_path u(.din(a), .dout(z)); endmodule\n"
            definition = ("module data_path(input [N-1:0] din, // 载荷\n"
                          "output dout // 就绪\n); endmodule\n")
            parent.write_text(text, encoding="utf8")
            child.write_text(definition, encoding="utf8")
            args = ["format", str(parent), "--source", str(child), "--source", str(parent)]
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(main(args), 0)
                self.assertEqual(parent.read_text(encoding="utf8"), text)
                self.assertIn("// input [N - 1:0]，载荷", output.getvalue())
                self.assertEqual(main([*args, "--write"]), 0)
            self.assertEqual(child.read_text(encoding="utf8"), definition)
            self.assertIn("// output [0:0]，就绪", parent.read_text(encoding="utf8"))
            compact = parent.read_bytes()
            with contextlib.redirect_stdout(io.StringIO()) as diff:
                self.assertEqual(main(args), 0)
                self.assertEqual(diff.getvalue(), "")
                self.assertEqual(main([*args, "--style", "relaxed", "--write"]), 0)
                self.assertIn("[N       - 1 : 0]，载荷", parent.read_text(encoding="utf8"))
                self.assertEqual(main([*args, "--style", "compact", "--write"]), 0)
                self.assertEqual(parent.read_bytes(), compact)
                self.assertEqual(child.read_text(encoding="utf8"), definition)

    def test_styles_round_trip_and_protect_logic(self):
        source = """module block #(parameter integer C_WIDTH=16, parameter [1:0] C_MODE=0)(
input wire i_clk, // 时钟
input wire [C_WIDTH-1:0] i_data, // 载荷
output reg [7:0] o_data // 输出
);
localparam integer COUNT = 2;
localparam integer DEPTH_LIMIT = 8;
reg signed [7:0] a;
reg b;
wire [0:7] forward;
wire [15:8] high;
reg [3:0] mem [0:31];
integer k;
genvar j;
assign high = i_data[15:8];
always @(posedge i_clk) begin
    if(b)o_data <= i_data[7:0];
end
endmodule"""
        compact = format_text(source)
        relaxed = format_text(source, style="relaxed")
        self.assertIn("input wire [0:0] i_clk,", compact)
        self.assertIn("reg [0:0] b;", compact)
        self.assertIn("input   wire    [1       - 1 : 0] i_clk,", relaxed)
        self.assertIn("input   wire    [C_WIDTH - 1 : 0] i_data,", relaxed)
        self.assertIn("reg     signed  [8       - 1 : 0] a;", relaxed)
        self.assertIn("[4       - 1 : 0] mem[0:31];", relaxed)
        self.assertEqual(len({line.index("=") for line in relaxed.splitlines() if "localparam " in line}), 1)
        self.assertIn("[0 : 7]", relaxed)
        self.assertIn("[15 : 8]", relaxed)
        for text in (compact, relaxed):
            for piece in ("integer k;", "genvar j;", "assign high = i_data[15:8];",
                          "always@(posedge i_clk)begin", "if(b)o_data <= i_data[7:0];"):
                self.assertIn(piece, text)
            self.assertEqual(format_text(text, style="compact"), compact)
            self.assertEqual(format_text(text, style="relaxed"), relaxed)

    def test_relaxed_mappings_and_comments_roundtrip(self):
        source = """module parent;
leaf #(.WIDTH(SIZE)) u(.val(a), .en(enable), .out(z));
endmodule
module leaf #(parameter WIDTH=4)(
input wire [WIDTH - 1:0] val, // 输入
input wire en, // 使能
output wire [3:0] out // 输出
);
endmodule"""
        compact = format_text(source)
        relaxed = format_text(compact, style="relaxed")
        self.assertIn(") u (", relaxed)
        self.assertIn("// input  [1       - 1 : 0]，使能", relaxed)
        self.assertIn("// output [4       - 1 : 0]，输出", relaxed)
        self.assertIn("// input [0:0]，使能", compact)
        rows = [s for s in relaxed.splitlines() if s.lstrip().startswith((".val", ".en", ".out"))]
        for delimiter in ("(", ")", "//", "[", "]"):
            self.assertEqual(len({s.index(delimiter) for s in rows}), 1)
        self.assertEqual(format_text(relaxed, style="compact"), compact)
        self.assertEqual(format_text(relaxed, style="relaxed"), relaxed)

    def test_wide_group_comment_anchor_survives_review(self):
        from verilog_generator.checks.structure import signal_comments
        from verilog_generator.rtl.parse import parse_text
        src = """module t(
input wire [C_VERY_LONG_WIDTH_PARAMETER-1:0] i_left_operation, // 左操作数
input wire i_run, // 开始
output reg o_result // 结果
);
wire #1 delayed;
endmodule"""
        text = format_text(src, style="relaxed")
        self.assertIn("wire [0:0] #1 delayed;", text)
        for value, expected in ((text, 0), (text.replace("// 开始", " // 开始"), 1)):
            tree = parse_text(value)
            issues = list(signal_comments(tree.root, tree.sourceManager, {}, {}))
            self.assertEqual(sum(rule == "port.comment_alignment" for _,rule,_,_ in issues), expected)

    def test_integer_port_comments_do_not_claim_a_single_bit(self):
        src = ("module measure(output integer count // 采样次数\n); endmodule\n"
               "module wrapper; measure u(.count(result)); endmodule\n")
        for style in ("compact", "relaxed"):
            result = format_text(src, style=style)
            self.assertIn("// output integer，采样次数", result)
            self.assertEqual(format_text(result, style=style), result)

    def test_style_does_not_rewrite_macro_or_non_signal_types(self):
        raw = "`define FLAG x\\\n + 1\nmodule m;\n`ifdef USE\nwire a;\n`else\nreg b;\n`endif\nendmodule\n"
        for style in ("compact", "relaxed"):
            self.assertEqual(format_text(raw, style=style), raw)
            text = format_text("module m; localparam P=1; time t; real v; integer k; wire signed s; endmodule", style=style)
            self.assertNotIn("localparam [", text)
            self.assertIn("time t;", text)
            self.assertIn("real v;", text)
            self.assertIn("integer k;", text)
        with self.assertRaises(ValueError):
            format_text("module m;endmodule", style="other")

    def test_conditional_source(self):
        source = "`ifdef FEATURE\nmodule tap; reg a,b; endmodule\n`endif\n"
        output = format_text(source)
        self.assertIn("`ifdef FEATURE", output)
        self.assertNotIn(" = 0", output)
        self.assertEqual(format_text(output), output)
