"""Simulate the published pipeline against a flat Verilog priority reference."""
from pathlib import Path
import re
import tempfile
import unittest

from verilog_generator.verification.simulate import verify


class PriorityPipeline(unittest.TestCase):
    def test_grouped_priority_matches_the_previous_enabled_input(self):
        root = Path(__file__).resolve().parents[2]
        skill = root / "skills/readable-verilog-pipeline/SKILL.md"
        rtl, = re.findall(r"^```verilog\n(.*?)^```", skill.read_text(encoding="utf-8"), re.M | re.S)
        header = re.search(r"(?ms)^module\s+priority_pipe\s*\((.*?)\);", rtl)[1]
        for line in header.splitlines():
            if line.strip() and not line.lstrip().startswith("//"):
                self.assertRegex(line, r"^\s*(input wire|output reg)\s+(?:\[\d+:\d+\]\s+)?\w+,?\s+//\s*\S",
                                 "每个端口须独立声明方向、类型和位宽，并附用途说明")
        bench = """module witness;
reg clk, rst, ce, valid;
reg [3:0] req;
reg [7:0] a, b, c, d, pending, expected;
reg pending_valid, expected_valid;
wire out_valid;
wire [7:0] out_data;
integer n, j;
priority_pipe dut(clk,rst,ce,valid,req,a,b,c,d,out_valid,out_data);
task tick;
begin
    #1;
    if (rst) begin pending_valid=0; expected_valid=0; end
    else if (ce) begin
        expected_valid=pending_valid;
        expected=pending;
        pending_valid=valid;
        if (req[0]) pending=a;
        else if (req[1]) pending=b;
        else if (req[2]) pending=c;
        else if (req[3]) pending=d;
        else pending=0;
    end
    clk=1; #1;
    if (out_valid !== expected_valid || (expected_valid && out_data !== expected)) begin
        $display("FAIL n=%0d req=%b expected=%h got=%h",n,req,expected,out_data);
        $finish;
    end
    clk=0;
end
endtask
initial begin
    clk=0; rst=1; ce=0; valid=0; tick;
    rst=0;
    for(n=0;n<256;n=n+1)begin
        for(j=0;j<4;j=j+1)begin
            case((n >> (2*j)) & 3)
                0:req[j]=0; 1:req[j]=1; 2:req[j]=1'bx; 3:req[j]=1'bz;
            endcase
        end
        a=n+1; b=n+2; c=n+3; d=n+4;
        ce=1; valid=1; tick;
        if(n%3==0)begin ce=0; req=0; a=0; tick; end
        if(n%5==0)begin ce=1; valid=0; tick; end
    end
    ce=1; valid=0; tick;
    valid=1; tick; rst=1; ce=0; tick; rst=0; ce=1; valid=0; tick;
    $display("PASS"); $finish;
end
endmodule"""
        with tempfile.TemporaryDirectory() as work:
            source, tb = Path(work, "priority_pipe.v"), Path(work, "witness.v")
            source.write_text(rtl, encoding="utf-8")
            tb.write_text(bench, encoding="utf-8")
            result = verify([source, tb], "witness", [], True, 30, "PASS", "FAIL")
            self.assertTrue(result["passed"], result["stages"])
