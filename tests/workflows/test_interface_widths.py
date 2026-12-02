"""确认用的默认配置与 RTL 实际特化使用相同的位数表达式。"""
from pathlib import Path
import tempfile
import unittest

from verilog_generator.specs.specification import interface_summary, port_width
from verilog_generator.workflows.full import check_ports


class InterfaceWidths(unittest.TestCase):
    def test_default_and_derived_values(self):
        self.assertEqual(port_width("C_W/8", {"C_W": 64}, "strobes"), 8)
        self.assertEqual(port_width("$clog2(C_LANES)", {"C_LANES": "C_W/8", "C_W": 32}, "index"), 2)
        for width, params in [("按配置", {}), ("MISSING", {}), ("C_W", {"C_W":"C_W"}),
                              ("C_W / 8", {"C_W":4}), ("8/0", {}), (-1, {})]:
            with self.subTest(width=width), self.assertRaises(ValueError):
                port_width(width, params, "pin")
        proposed = interface_summary({"endpoint": ({"parameters":[]}, [{"name":"pin","width":"UNDECIDED"}])})
        self.assertIsNone(proposed[0]["ports"][0]["default_bits"])
        self.assertIn("UNDECIDED", proposed[0]["ports"][0]["width_issue"])

    def test_actual_override_and_default_mismatch(self):
        ports = [{"name":"data","direction":"input","width":"C_W"},
                 {"name":"mask","direction":"output","width":"C_W/8"}]
        modules = {"endpoint": ({"parameters":[{"name":"C_W","default":32}]}, ports)}
        self.assertEqual([p["default_bits"] for p in interface_summary(modules)[0]["ports"]], [32,4])
        with tempfile.TemporaryDirectory() as tmp:
            rtl = Path(tmp,"design.v")
            definition = ("module endpoint #(parameter C_W=32)(input [C_W-1:0] data, "
                          "output [C_W/8-1:0] mask); assign mask=0; endmodule\n")
            parent = "module top; endpoint #(.C_W(64)) u(); endmodule"
            rtl.write_text(definition + parent)
            check_ports(modules,[rtl],[])
            rtl.write_text(definition.replace("C_W/8-1", "3") + parent)
            with self.assertRaisesRegex(ValueError, "期望 8 位"):
                check_ports(modules,[rtl],[])
            rtl.write_text(definition.replace("C_W=32","C_W=64"))
            with self.assertRaisesRegex(ValueError, "默认值"):
                check_ports(modules,[rtl],[])
