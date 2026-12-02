"""真实仿真失配、跨实例控制链与日志位置歧义的独立回归。"""
from pathlib import Path
import tempfile
import unittest

from verilog_generator.debugging.locate import diagnose, first_event
from verilog_generator.verification.simulate import verify


class FaultLocation(unittest.TestCase):
    def test_runtime_failure_traces_the_selected_parent(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            leaf, parents, tb = [root / n for n in ("leaf.v", "parents.v", "bench.v")]
            leaf.write_text("module leaf(input clk,en,d,output reg held);\n"
                            "always @(posedge clk)\n if(en) held<=d;\nendmodule\n")
            parents.write_text("module wrap(input c,g,d,output q);\nleaf capture(c,g,d,q);\nendmodule\n"
                               "module device(input clk,enable,d,output q,other);\n"
                               "wire gate;\nassign gate=~enable;\n"
                               "wrap selected(.c(clk),.g(gate),.d(d),.q(q));\n"
                               "wrap another(clk,enable,d,other);\nendmodule\n")
            tb.write_text("module bench;reg clk,enable,d; wire q,other;\n"
                          "device dut(clk,enable,d,q,other);\ninitial begin clk=0; enable=1; d=1; #2; clk=1; #1;\n"
                          'if(q !== 1) $fatal(1,"bench.dut.selected.capture.held expected=1");\n'
                          "$finish; end endmodule\n")
            files = [leaf, parents, tb]
            simulation = verify(files, "bench", [], True, 10)
            self.assertFalse(simulation["passed"], simulation)
            stage = simulation["stages"][-1]
            result = diagnose(files, "simulation", stage["stdout"] + stage["stderr"], top="bench")
            self.assertEqual(result["signal"], "bench.dut.selected.capture.held")
            self.assertEqual(result["problem"]["location"]["line"], 4)
            self.assertEqual(result["direct"][0]["line"], 3)
            self.assertIn("bench.dut.selected.capture.en", result["direct"][0]["controls"])
            self.assertTrue(any(r["target"] == "bench.dut.gate" and r["line"] == 6 for r in result["parents"]))
            self.assertFalse(any("another" in r["target"] for r in result["parents"]))
            self.assertEqual(diagnose(files, "simulation", "", "held", "bench")["status"], "ambiguous")
            trace = diagnose(files, "simulation", "", "bench.q", "bench")
            self.assertTrue(any(r["target"] == result["signal"] for r in trace["direct"]))
            self.assertTrue(any(r["target"] == "bench.dut.gate" for r in trace["parents"]))
            capped = diagnose(files, "simulation", "", result["signal"], "bench", max_depth=0)
            self.assertTrue(capped["depth_limit"])
            self.assertFalse(capped["parents"])
            observational_log = (stage["stdout"] + stage["stderr"]).replace(result["signal"], "output")
            observed = diagnose(files, "simulation", observational_log, top="bench")
            self.assertEqual(observed["signal"], "bench.q")
            self.assertTrue(any(r["target"] == "bench.dut.gate" for r in observed["parents"]))

    def test_parameter_override_width_and_open_pin(self):
        with tempfile.TemporaryDirectory() as tmp:
            rtl = Path(tmp, "width.v")
            rtl.write_text("module pick #(parameter W=1)(input [W-1:0] d,input gate,output y);\n"
                           "assign y=gate & d[W-1];\nendmodule\nmodule top(input [7:0] bus,output y);\n"
                           "pick #(.W(3)) u(.d(bus),.gate(),.y(y));\nendmodule\n")
            result = diagnose([rtl], "synthesis", "", "top.u.y", "top")
            port = next(p for p in result["parents"] if p["target"] == "top.u.d")
            self.assertEqual((port["formal_width"], port["actual_width"]), (3, 8))
            self.assertTrue(any(p["kind"] == "parameter" and p["line"] == 5 for p in result["parents"]))
            self.assertTrue(any(p["kind"] == "open_port" for p in result["parents"]))

    def test_log_file_ambiguity_and_priority(self):
        with tempfile.TemporaryDirectory() as tmp:
            files = [Path(tmp, d, "logic.sv") for d in ("left", "right")]
            event = first_event("WARNING: left/logic.sv:5 note\nERROR: logic.sv(3): failure", files)
            self.assertEqual(event["log_line"], 2)
            self.assertIsNone(event["location"])
            self.assertEqual(len(event["ambiguous_files"]), 2)
            event = first_event('Error-[SE] Syntax error\n "right/logic.sv", 17', files)
            self.assertEqual(event["location"], {"file": str(files[1]), "line": 17})
